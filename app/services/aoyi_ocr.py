import os
import json
import re
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# 奥义截图解析分两部分：
# 1. OCR 文字解析名称、天赋点、百分比；2. 图标识别解析技能名称。


AOYI_NAMES = [
    "兵法二十四篇", "便宜十六策", "孙子兵法", "孙膑兵法", "墨子",
    "五禽戏", "孟德新书", "六韬", "山海经", "淮南子",
    "易经", "尚书", "青囊书", "神农本草经", "遁甲天书",
    "太平要术", "太玄经", "鬼谷遗文", "后羿射法", "射艺",
]

AOYI_SKILL_ALIASES = {
    "灼伤": "灼伤",
    "狂羽星箭阵": "狂羽星箭阵",
    "流风碎玉箭": "流风碎玉箭",
}

AOYI_ALLOWED_SKILL_ROWS = {"剑侍", "游侠", "通用"}
AOYI_IGNORED_SKILL_ROWS = {"豪杰", "阴阳", "仙术"}
AOYI_ICON_MATCH_THRESHOLD = 0.58
AOYI_CNN_MODEL_PATH = Path(__file__).resolve().parents[2] / "experiments" / "aoyi_cnn" / "out" / "aoyi_skill_cnn.onnx"
AOYI_CNN_THRESHOLD = 0.0
_AOYI_CNN_CLASSIFIER: Any = None


def _compact_text(value: str) -> str:
    return re.sub(r"\s+", "", value or "")


def _canonical_aoyi_skill_name(name: str) -> str:
    return AOYI_SKILL_ALIASES.get(name, name)


def _match_name(text: str) -> Optional[str]:
    compact = _compact_text(text)
    matches = [name for name in AOYI_NAMES if _compact_text(name) in compact]
    if not matches:
        return None
    return sorted(matches, key=len, reverse=True)[0]


def _extract_label_segment(text: str, label: str) -> str:
    start = text.find(label)
    if start < 0:
        return ""
    end_candidates = [
        text.find(next_label, start + len(label))
        for next_label in ["物伤", "法伤", "物防", "法防"]
        if next_label != label and text.find(next_label, start + len(label)) >= 0
    ]
    end = min(end_candidates) if end_candidates else len(text)
    return text[start:end]


def _parse_percent_value(text: str, label: str) -> Optional[float]:
    segment = _extract_label_segment(text, label)
    if "%" not in segment:
        return None
    prefix = segment.rsplit("%", 1)[0]
    compact_prefix = _compact_text(prefix)
    concatenated_match = re.search(r"\d+\.\d{2}(\d{1,2}\.\d+)$", compact_prefix)
    if concatenated_match:
        value = float(concatenated_match.group(1))
        if 0 <= value <= 40:
            return round(value, 2)
    for index in range(len(prefix)):
        suffix = prefix[index:].strip()
        if not re.fullmatch(r"\d{1,2}(?:\.\d+)?", suffix):
            continue
        value = float(suffix)
        if 0 <= value <= 40:
            return round(value, 2)
    return None


def parse_aoyi_ocr(raw_text: str) -> Dict[str, Any]:
    """从 OCR 原文提取奥义文本属性，并返回需要人工复核的提示。"""
    text = raw_text or ""
    compact = _compact_text(text)
    fields: Dict[str, Any] = {}
    warnings: List[str] = []

    name = _match_name(text)
    if name:
        fields["name"] = name
    else:
        warnings.append("未能识别奥义名称，请手动核对")

    talent_match = re.search(r"剩余天赋点[:：]?(\d+)(?:/\d+)?", compact)
    if talent_match:
        fields["talent_points"] = int(talent_match.group(1))
    else:
        warnings.append("未能识别剩余天赋点，请手动核对")

    percent_fields = [
        ("physical_damage", "物伤"),
        ("magic_damage", "法伤"),
        ("physical_defense", "物防"),
        ("magic_defense", "法防"),
    ]
    for field, label in percent_fields:
        value = _parse_percent_value(text, label)
        if value is not None:
            fields[field] = value

    if not any(field in fields for field, _label in percent_fields):
        warnings.append("未能识别奥义属性百分比，请检查截图清晰度")

    fields["ocr_note"] = "已识别奥义名称、天赋点、属性百分比；技能图标按奥义技能模板匹配，请核对后填入"
    return {"fields": fields, "warnings": warnings}


def _parse_ocr_items_with_boxes(result: Any) -> List[Dict[str, Any]]:
    if isinstance(result, tuple) and result:
        result = result[0]
    items: List[Dict[str, Any]] = []
    for item in result or []:
        text = ""
        score = None
        box = None
        if isinstance(item, dict):
            text = str(item.get("text") or item.get("rec_text") or "")
            score = item.get("score") or item.get("rec_score")
            box = item.get("box") or item.get("dt_box") or item.get("points")
        elif isinstance(item, (list, tuple)):
            if len(item) >= 3 and isinstance(item[1], str):
                box, text, score = item[0], str(item[1]), item[2]
            elif len(item) >= 2:
                text = str(item[1])
        if not text.strip() or box is None:
            continue
        points = []
        for point in box:
            if isinstance(point, (list, tuple)) and len(point) >= 2:
                points.append((float(point[0]), float(point[1])))
        if not points:
            continue
        xs = [point[0] for point in points]
        ys = [point[1] for point in points]
        items.append({
            "text": text.strip(),
            "score": score,
            "box": (min(xs), min(ys), max(xs), max(ys)),
        })
    return items


def _run_ocr_items_with_boxes(image_bytes: bytes) -> List[Dict[str, Any]]:
    try:
        from rapidocr_onnxruntime import RapidOCR
    except Exception:
        return []

    engine = RapidOCR()
    try:
        result = engine(image_bytes)
    except Exception:
        with tempfile.NamedTemporaryFile(suffix=".png") as temp_file:
            temp_file.write(image_bytes)
            temp_file.flush()
            result = engine(temp_file.name)
    return _parse_ocr_items_with_boxes(result)


def _load_aoyi_skill_templates() -> List[Tuple[str, Any]]:
    try:
        import cv2
    except Exception as exc:
        raise RuntimeError("服务器缺少图标识别依赖 cv2，请安装 opencv-python-headless 后重启应用") from exc

    root = Path(__file__).resolve().parents[2] / "picture" / "奥义技能"
    templates: List[Tuple[str, Any]] = []
    if not root.exists():
        return templates
    for path in sorted(root.rglob("*.png")):
        image = cv2.imread(os.fspath(path), cv2.IMREAD_COLOR)
        if image is not None:
            templates.append((_canonical_aoyi_skill_name(path.stem), image))
    return templates


def _prepare_icon_for_match(image: Any, size: int) -> Any:
    import cv2

    if image.size == 0:
        return image
    return cv2.resize(image, (size, size), interpolation=cv2.INTER_AREA)


def _aoyi_template_score(crop: Any, template: Any) -> float:
    import cv2

    if crop.size == 0 or template.size == 0:
        return 0.0
    crop_gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    crop_gray = cv2.equalizeHist(crop_gray)
    template_gray = cv2.equalizeHist(template_gray)
    score = float(cv2.matchTemplate(crop_gray, template_gray, cv2.TM_CCOEFF_NORMED)[0][0])
    return max(0.0, min(1.0, (score + 1.0) / 2.0))


class _AoyiOnnxSkillClassifier:
    """加载奥义技能 ONNX 模型，对单个图标裁剪进行分类。"""
    def __init__(self, model_path: Path) -> None:
        try:
            import numpy as np
            import onnxruntime as ort
        except Exception as exc:
            raise RuntimeError("服务器缺少奥义 CNN 依赖 onnxruntime/numpy，请安装 onnxruntime") from exc

        metadata_path = model_path.with_suffix(model_path.suffix + ".labels.json")
        if not model_path.exists() or not metadata_path.exists():
            raise FileNotFoundError(f"未找到奥义 CNN 模型或标签文件: {model_path}")
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        self.labels = metadata["labels"]
        self.image_size = int(metadata.get("image_size", 64))
        self.mean = np.array(metadata["normalization"]["mean"], dtype=np.float32)
        self.std = np.array(metadata["normalization"]["std"], dtype=np.float32)
        self.session = ort.InferenceSession(os.fspath(model_path), providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name

    def predict(self, crop: Any) -> Tuple[str, float]:
        import cv2
        import numpy as np

        resized = cv2.resize(crop, (self.image_size, self.image_size), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        rgb = (rgb - self.mean) / self.std
        batch = rgb.transpose(2, 0, 1)[None, :, :, :].astype(np.float32)
        logits = self.session.run(None, {self.input_name: batch})[0]
        shifted = logits - logits.max(axis=1, keepdims=True)
        exp = np.exp(shifted)
        probabilities = exp / exp.sum(axis=1, keepdims=True)
        index = int(probabilities[0].argmax())
        return self.labels[index], float(probabilities[0, index])


def _load_aoyi_cnn_classifier() -> Optional[_AoyiOnnxSkillClassifier]:
    global _AOYI_CNN_CLASSIFIER
    if _AOYI_CNN_CLASSIFIER is not None:
        return _AOYI_CNN_CLASSIFIER
    if not AOYI_CNN_MODEL_PATH.exists():
        return None
    _AOYI_CNN_CLASSIFIER = _AoyiOnnxSkillClassifier(AOYI_CNN_MODEL_PATH)
    return _AOYI_CNN_CLASSIFIER


def _find_aoyi_icon_boxes(image: Any, row: Dict[str, Any]) -> List[Tuple[int, int, int, int]]:
    import cv2
    import numpy as np

    height, width = image.shape[:2]
    label_x1, label_y1, label_x2, label_y2 = row["box"]
    label_height = max(16, label_y2 - label_y1)
    icon_size = max(24, min(72, int(round(label_height * 1.75))))
    label_center_y = (label_y1 + label_y2) / 2
    box_size = min(78, max(26, int(round(icon_size * 1.08))))
    start_x = max(0, int(round(label_x2 + width * 0.015)))
    end_x = min(width, int(round(width * 0.96)))
    base_y = max(0, int(round(label_center_y - box_size * 0.54)))
    step = max(1, int(round(icon_size * 1.18)))
    y_positions = [base_y]
    if row["name"] == "通用":
        second_y = base_y + step
        if second_y + box_size <= height:
            y_positions.append(second_y)

    def occupied(crop: Any) -> bool:
        if crop.size == 0:
            return False
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
        edges = cv2.Canny(gray, 35, 105)
        edge_ratio = float((edges > 0).mean())
        colored_ratio = float(((hsv[:, :, 1] > 35) & (hsv[:, :, 2] > 35)).mean())
        bright_ratio = float((gray > 82).mean())
        contrast = float(gray.std())
        return edge_ratio > 0.055 or colored_ratio > 0.16 or bright_ratio > 0.18 or contrast > 18

    boxes: List[Tuple[int, int, int, int]] = []
    for top in y_positions:
        if top + box_size > height:
            continue
        empty_run = 0
        x = start_x
        while x + box_size <= end_x:
            crop = image[top:top + box_size, x:x + box_size]
            if occupied(crop):
                boxes.append((x, top, box_size, box_size))
                empty_run = 0
            else:
                empty_run += 1
                if empty_run >= 3:
                    break
            x += step

    return sorted(boxes, key=lambda box: (box[1], box[0]))


def _classify_aoyi_icon(crop: Any, templates: List[Tuple[str, Any]]) -> Optional[Tuple[str, float]]:
    import cv2
    import numpy as np

    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    edges = cv2.Canny(gray, 35, 105)
    mask = (((hsv[:, :, 1] > 35) & (hsv[:, :, 2] > 35)) | (gray > 72) | (edges > 0)).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    contours, _hierarchy = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        x, y, width, height = cv2.boundingRect(np.vstack(contours))
        pad = max(2, int(round(max(width, height) * 0.08)))
        x1 = max(0, x - pad)
        y1 = max(0, y - pad)
        x2 = min(crop.shape[1], x + width + pad)
        y2 = min(crop.shape[0], y + height + pad)
        if x2 > x1 and y2 > y1:
            crop = crop[y1:y2, x1:x2]

    classifier = _load_aoyi_cnn_classifier()
    if classifier is not None:
        name, score = classifier.predict(crop)
        if score >= AOYI_CNN_THRESHOLD:
            return name, score

    height, width = crop.shape[:2]
    best: Optional[Tuple[str, float]] = None
    for name, template in templates:
        prepared = cv2.resize(template, (width, height), interpolation=cv2.INTER_AREA)
        score = _aoyi_template_score(crop, prepared)
        if best is None or score > best[1]:
            best = (name, score)
    if best is None or best[1] < AOYI_ICON_MATCH_THRESHOLD:
        return None
    return best


def _match_aoyi_row_icons(image: Any, row: Dict[str, Any], templates: List[Tuple[str, Any]]) -> List[Dict[str, Any]]:
    matches: List[Dict[str, Any]] = []
    for x, y, width, height in _find_aoyi_icon_boxes(image, row):
        crop = image[y:y + height, x:x + width]
        classified = _classify_aoyi_icon(crop, templates)
        if not classified:
            continue
        name, score = classified
        matches.append({
            "name": name,
            "score": score,
            "x": x,
            "y": y,
            "w": width,
            "h": height,
            "row": row["name"],
        })
    return matches


def _match_aoyi_row_icons_by_grid(image: Any, row: Dict[str, Any], templates: List[Tuple[str, Any]]) -> List[Dict[str, Any]]:
    raw_matches = _match_aoyi_row_icons(image, row, templates)
    if row["name"] != "通用" or len(raw_matches) <= 1:
        return raw_matches
    first_y = min(match["y"] for match in raw_matches)
    split_gap = max(18, int(round(raw_matches[0]["h"] * 0.65)))
    first_row = [match for match in raw_matches if abs(match["y"] - first_y) <= split_gap]
    second_row = [match for match in raw_matches if abs(match["y"] - first_y) > split_gap]
    if second_row and len(second_row) < 2:
        return first_row
    return raw_matches


def _dedupe_aoyi_icon_matches(matches: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    kept: List[Dict[str, Any]] = []
    for match in sorted(matches, key=lambda item: item["score"], reverse=True):
        center_x = match["x"] + match["w"] / 2
        center_y = match["y"] + match["h"] / 2
        duplicate = False
        for kept_match in kept:
            kept_center_x = kept_match["x"] + kept_match["w"] / 2
            kept_center_y = kept_match["y"] + kept_match["h"] / 2
            if (
                abs(center_x - kept_center_x) < max(match["w"], kept_match["w"]) * 0.60
                and abs(center_y - kept_center_y) < max(match["h"], kept_match["h"]) * 0.60
            ):
                duplicate = True
                break
        if not duplicate:
            kept.append(match)
    return sorted(kept, key=lambda item: (item["y"], item["x"]))


def _detect_aoyi_skill_rows(image_bytes: bytes, image: Any) -> Tuple[List[Dict[str, Any]], List[str]]:
    height, width = image.shape[:2]
    items = _run_ocr_items_with_boxes(image_bytes)
    rows: List[Dict[str, Any]] = []
    ignored: List[str] = []
    for item in items:
        compact = _compact_text(item["text"])
        matched_name = None
        for name in sorted(AOYI_ALLOWED_SKILL_ROWS | AOYI_IGNORED_SKILL_ROWS, key=len, reverse=True):
            if name in compact:
                matched_name = name
                break
        if not matched_name:
            continue
        x1, y1, x2, y2 = item["box"]
        if y1 < height * 0.55:
            continue
        if matched_name in AOYI_IGNORED_SKILL_ROWS:
            ignored.append(matched_name)
            continue
        rows.append({"name": matched_name, "box": (x1, y1, x2, y2)})
    rows.sort(key=lambda row: (row["box"][1], row["box"][0]))
    return rows, ignored


def parse_aoyi_icon_matches(image_bytes: bytes) -> Dict[str, Any]:
    """识别奥义截图中的技能图标，并按页面顺序返回匹配结果。"""
    try:
        import cv2
        import numpy as np
    except Exception as exc:
        raise RuntimeError("服务器缺少图标识别依赖 cv2/numpy，请安装 opencv-python-headless 后重启应用") from exc

    image_array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
    if image is None:
        return {"skills": [], "warnings": ["未能读取截图图片"]}

    warnings: List[str] = []
    templates = _load_aoyi_skill_templates()
    if not templates:
        return {"skills": [], "warnings": ["未找到 picture/奥义技能 图标模板"]}
    classifier = _load_aoyi_cnn_classifier()
    warnings.append("奥义技能分类使用 CNN/ONNX" if classifier is not None else "奥义技能分类使用模板匹配（未找到 CNN 模型）")

    rows, ignored = _detect_aoyi_skill_rows(image_bytes, image)
    if ignored:
        warnings.append(f"已跳过不关注职业行: {'、'.join(sorted(set(ignored)))}")
    if not rows:
        return {"skills": [], "warnings": warnings + ["未定位到剑侍/游侠/通用技能行，奥义技能图标未识别"]}

    matches: List[Dict[str, Any]] = []
    for row in rows:
        matches.extend(_match_aoyi_row_icons_by_grid(image, row, templates))

    deduped_matches = _dedupe_aoyi_icon_matches(matches)
    output_matches: List[Dict[str, Any]] = []
    for match in deduped_matches:
        output_matches.append({
            "name": match["name"],
            "score": round(match["score"], 4),
            "row": match["row"],
        })

    if not output_matches:
        warnings.append("已定位技能行，但未匹配到奥义技能图标，请检查模板或截图清晰度")
    warnings.insert(0, "奥义技能图标使用行定位模板匹配，仅识别剑侍/游侠/通用")
    return {"skills": output_matches[:15], "warnings": warnings}

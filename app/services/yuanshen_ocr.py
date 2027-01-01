import re
import os
import json
from decimal import Decimal
from pathlib import Path
from itertools import product
from typing import Any, Dict, List, Optional, Tuple

# 元神截图包含两类信息：
# 1. 名称和成长值等文字，用正则解析；2. 技能和特技图标，用模板或 CNN 识别。


def _compact_text(value: str) -> str:
    """移除空白，方便从 OCR 原文中提取连续字段。"""
    return re.sub(r"\s+", "", value or "")


GROWTH_RANGES = [
    ("白平庸", Decimal("0.000"), Decimal("1.124")),
    ("绿平庸", Decimal("1.125"), Decimal("1.249")),
    ("蓝平庸", Decimal("1.250"), Decimal("1.374")),
    ("紫平庸", Decimal("1.375"), Decimal("1.499")),
    ("白尚可", Decimal("1.500"), Decimal("1.624")),
    ("绿尚可", Decimal("1.625"), Decimal("1.749")),
    ("蓝尚可", Decimal("1.750"), Decimal("1.874")),
    ("紫尚可", Decimal("1.875"), Decimal("1.999")),
    ("白良好", Decimal("2.000"), Decimal("2.124")),
    ("绿良好", Decimal("2.125"), Decimal("2.249")),
    ("蓝良好", Decimal("2.250"), Decimal("2.374")),
    ("紫良好", Decimal("2.375"), Decimal("2.499")),
    ("白优秀", Decimal("2.500"), Decimal("2.624")),
    ("绿优秀", Decimal("2.625"), Decimal("2.749")),
    ("蓝优秀", Decimal("2.750"), Decimal("2.874")),
    ("紫优秀", Decimal("2.875"), Decimal("2.999")),
    ("白卓越", Decimal("3.000"), Decimal("3.124")),
    ("绿卓越", Decimal("3.125"), Decimal("3.249")),
    ("蓝卓越", Decimal("3.250"), Decimal("3.374")),
    ("紫卓越", Decimal("3.375"), Decimal("3.499")),
    ("白至尊", Decimal("3.500"), Decimal("3.624")),
    ("绿至尊", Decimal("3.625"), Decimal("3.749")),
    ("蓝至尊", Decimal("3.750"), Decimal("3.874")),
    ("紫至尊", Decimal("3.875"), Decimal("3.999")),
    ("白天人", Decimal("4.000"), Decimal("4.124")),
    ("绿天人", Decimal("4.125"), Decimal("4.249")),
    ("蓝天人", Decimal("4.250"), Decimal("4.374")),
    ("紫天人", Decimal("4.375"), Decimal("4.499")),
    ("白无双", Decimal("4.500"), Decimal("4.624")),
    ("绿无双", Decimal("4.625"), Decimal("4.749")),
    ("蓝无双", Decimal("4.750"), Decimal("4.874")),
    ("紫无双", Decimal("4.875"), Decimal("5.000")),
    ("白修罗", Decimal("5.001"), Decimal("5.188")),
    ("绿修罗", Decimal("5.188"), Decimal("5.312")),
    ("蓝修罗", Decimal("5.313"), Decimal("5.438")),
    ("紫修罗", Decimal("5.438"), Decimal("5.562")),
]


GROWTH_FIELDS = [
    ("physical_attack_growth", ["物理攻击成长", "物攻成长"]),
    ("magic_attack_growth", ["法术攻击成长", "法攻成长"]),
    ("physical_defense_growth", ["物理防御成长", "物防成长"]),
    ("magic_defense_growth", ["法术防御成长", "法防成长"]),
    ("attack_match_growth", ["攻击配合成长", "攻配成长"]),
    ("defense_match_growth", ["防御配合成长", "防配成长"]),
]


SKILL_SLOTS: List[Tuple[float, float, float, float]] = [
    (0.028, 0.686, 0.064, 0.074),
    (0.100, 0.686, 0.064, 0.074),
    (0.172, 0.686, 0.064, 0.074),
    (0.244, 0.686, 0.064, 0.074),
    (0.028, 0.774, 0.064, 0.074),
]


SPECIAL_SLOTS: List[Tuple[float, float, float, float]] = [
    (0.389, 0.747, 0.074, 0.082),
    (0.491, 0.747, 0.074, 0.082),
    (0.593, 0.747, 0.074, 0.082),
]


YUANSHEN_REFERENCE_IMAGE_SIZE = (1414, 1210)
ICON_MATCH_THRESHOLD = 0.50
ICON_MATCH_MARGIN = 0.035
CNN_ICON_MATCH_THRESHOLD = 0.65
CNN_MODEL_ROOT = Path(__file__).resolve().parents[2] / "experiments" / "yuanshen_cnn" / "out"
CNN_SKILL_MODEL_PATH = CNN_MODEL_ROOT / "yuanshen_skill_cnn.onnx"
_CNN_CLASSIFIERS: Dict[str, Any] = {}


def _growth_label(value: str) -> Optional[str]:
    normalized = value.strip()
    if not normalized:
        return None
    try:
        decimal_value = Decimal(normalized)
    except Exception:
        return None
    for label, minimum, maximum in GROWTH_RANGES:
        if minimum <= decimal_value <= maximum:
            return label
    return None


def _extract_name(compact: str) -> Optional[str]:
    match = re.search(r"名称[:：]?(.+?)(?:所属阶层|所属|LV|评价|幸运|忠诚)", compact)
    if not match:
        return None
    name = match.group(1).strip(":：")
    return name or None


def _extract_growth_value(compact: str, labels: List[str]) -> Optional[str]:
    for label in labels:
        match = re.search(rf"{label}(\d+(?:\.\d+)?)(?:\+(\d+(?:\.\d+)?))?", compact)
        if match:
            base = Decimal(match.group(1))
            bonus = Decimal(match.group(2) or "0")
            return f"{base + bonus:.3f}"
    return None


def _load_icon_templates(kind: str) -> List[Tuple[str, Any]]:
    try:
        import cv2
    except Exception as exc:
        raise RuntimeError("服务器缺少图标识别依赖 cv2，请安装 opencv-python-headless 后重启应用") from exc

    root = Path(__file__).resolve().parents[2] / "picture" / kind
    templates: List[Tuple[str, Any]] = []
    if not root.exists():
        return templates
    for path in sorted(root.rglob("*.png")):
        image = cv2.imread(os.fspath(path), cv2.IMREAD_COLOR)
        if image is not None:
            name = path.parent.name if path.parent != root else path.stem
            templates.append((name, image))
    return templates


def _crop_ratio(image: Any, slot: Tuple[float, float, float, float]) -> Any:
    height, width = image.shape[:2]
    x_ratio, y_ratio, w_ratio, h_ratio = slot
    x = max(0, int(round(width * x_ratio)))
    y = max(0, int(round(height * y_ratio)))
    crop_width = max(1, int(round(width * w_ratio)))
    crop_height = max(1, int(round(height * h_ratio)))
    return image[y:min(height, y + crop_height), x:min(width, x + crop_width)]


def _normalize_yuanshen_image(image: Any) -> Any:
    try:
        import cv2
    except Exception:
        return image
    if image.size == 0:
        return image
    target_width, target_height = YUANSHEN_REFERENCE_IMAGE_SIZE
    height, width = image.shape[:2]
    if width == target_width and height == target_height:
        return image
    return cv2.resize(image, (target_width, target_height), interpolation=cv2.INTER_AREA)


def _is_empty_icon_slot(crop: Any) -> bool:
    try:
        import cv2
    except Exception:
        return True
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    saturation = hsv[:, :, 1]
    value = hsv[:, :, 2]
    bright_colored = ((saturation > 45) & (value > 65)).mean()
    return bright_colored < 0.08


def _prepare_icon_image(image: Any) -> Any:
    try:
        import cv2
    except Exception:
        return image
    if image.size == 0:
        return image
    inner = image[5:-5, 5:-5] if image.shape[0] > 16 and image.shape[1] > 16 else image
    return cv2.resize(inner, (96, 96), interpolation=cv2.INTER_AREA)


def _prepare_cnn_icon_image(image: Any, image_size: int, mean: Any, std: Any) -> Any:
    try:
        import cv2
        import numpy as np
    except Exception as exc:
        raise RuntimeError("服务器缺少 CNN 图标识别依赖 cv2/numpy，请安装 opencv-python-headless") from exc
    if image.size == 0:
        raise ValueError("empty icon crop")
    inner = image[5:-5, 5:-5] if image.shape[0] > 16 and image.shape[1] > 16 else image
    resized = cv2.resize(inner, (image_size, image_size), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    rgb = (rgb - mean) / std
    return rgb.transpose(2, 0, 1)[None, :, :, :].astype(np.float32)


def _softmax(logits: Any) -> Any:
    import numpy as np

    shifted = logits - logits.max(axis=1, keepdims=True)
    exp = np.exp(shifted)
    return exp / exp.sum(axis=1, keepdims=True)


class _OnnxIconClassifier:
    """加载 ONNX 模型，并把裁剪后的单个图标分类为一个技能名称。"""
    def __init__(self, model_path: Path) -> None:
        try:
            import numpy as np
            import onnxruntime as ort
        except Exception as exc:
            raise RuntimeError("服务器缺少 CNN 图标识别依赖 onnxruntime/numpy，请安装 onnxruntime") from exc

        metadata_path = model_path.with_suffix(model_path.suffix + ".labels.json")
        if not model_path.exists() or not metadata_path.exists():
            raise FileNotFoundError(f"未找到 CNN 模型或标签文件: {model_path}")

        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        self.labels = metadata["labels"]
        self.image_size = int(metadata.get("image_size", 64))
        self.mean = np.array(metadata["normalization"]["mean"], dtype=np.float32)
        self.std = np.array(metadata["normalization"]["std"], dtype=np.float32)
        self.session = ort.InferenceSession(os.fspath(model_path), providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name

    def predict(self, image: Any) -> Dict[str, Any]:
        batch = _prepare_cnn_icon_image(image, self.image_size, self.mean, self.std)
        logits = self.session.run(None, {self.input_name: batch})[0]
        probabilities = _softmax(logits)
        index = int(probabilities[0].argmax())
        return {
            "name": self.labels[index],
            "score": round(float(probabilities[0, index]), 4),
        }


def _load_cnn_classifier(kind: str) -> Optional[_OnnxIconClassifier]:
    if kind in _CNN_CLASSIFIERS:
        return _CNN_CLASSIFIERS[kind]
    if kind != "技能":
        return None
    model_path = CNN_SKILL_MODEL_PATH
    if not model_path.exists():
        return None
    classifier = _OnnxIconClassifier(model_path)
    _CNN_CLASSIFIERS[kind] = classifier
    return classifier


def _orb_similarity(crop: Any, template: Any) -> float:
    try:
        import cv2
    except Exception:
        return 0.0
    if crop.size == 0 or template.size == 0:
        return 0.0

    crop_gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    crop_gray = cv2.equalizeHist(crop_gray)
    template_gray = cv2.equalizeHist(template_gray)

    orb = cv2.ORB_create(nfeatures=320, edgeThreshold=8, patchSize=24, fastThreshold=8)
    crop_points, crop_desc = orb.detectAndCompute(crop_gray, None)
    template_points, template_desc = orb.detectAndCompute(template_gray, None)
    if crop_desc is None or template_desc is None or not crop_points or not template_points:
        return 0.0

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    raw_matches = matcher.knnMatch(crop_desc, template_desc, k=2)
    good_matches = []
    distances = []
    for pair in raw_matches:
        if len(pair) < 2:
            continue
        first, second = pair
        if first.distance < 0.78 * second.distance:
            good_matches.append(first)
            distances.append(first.distance)

    if not good_matches:
        return 0.0

    count_score = min(1.0, len(good_matches) / 12)
    distance_score = max(0.0, 1.0 - (sum(distances) / len(distances)) / 80)
    coverage_score = min(1.0, len(good_matches) / max(1, min(len(crop_points), len(template_points)) * 0.35))
    return (0.55 * count_score) + (0.25 * distance_score) + (0.20 * coverage_score)


def _template_similarity(crop: Any, template: Any) -> float:
    try:
        import cv2
    except Exception:
        return 0.0
    if crop.size == 0 or template.size == 0:
        return 0.0
    crop_gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    score = float(cv2.matchTemplate(crop_gray, template_gray, cv2.TM_CCOEFF_NORMED)[0][0])
    return max(0.0, min(1.0, (score + 1.0) / 2.0))


def _hsv_similarity(crop: Any, template: Any) -> float:
    try:
        import cv2
    except Exception:
        return 0.0
    crop_hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    template_hsv = cv2.cvtColor(template, cv2.COLOR_BGR2HSV)
    crop_hist = cv2.calcHist([crop_hsv], [0, 1], None, [18, 16], [0, 180, 0, 256])
    template_hist = cv2.calcHist([template_hsv], [0, 1], None, [18, 16], [0, 180, 0, 256])
    cv2.normalize(crop_hist, crop_hist)
    cv2.normalize(template_hist, template_hist)
    hist_score = float(cv2.compareHist(crop_hist, template_hist, cv2.HISTCMP_CORREL))
    return max(0.0, min(1.0, (hist_score + 1.0) / 2.0))


def _structure_similarity(crop: Any, template: Any) -> float:
    try:
        import cv2
        import numpy as np
    except Exception:
        return 0.0
    crop_edges = cv2.Canny(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), 50, 150)
    template_edges = cv2.Canny(cv2.cvtColor(template, cv2.COLOR_BGR2GRAY), 50, 150)
    edge_score = 1 - float(np.mean(np.abs(crop_edges.astype(float) - template_edges.astype(float))) / 255)
    return max(0.0, min(1.0, edge_score))


def _icon_similarity(crop: Any, template: Any) -> float:
    if crop.size == 0 or template.size == 0:
        return 0.0
    prepared_crop = _prepare_icon_image(crop)
    prepared_template = _prepare_icon_image(template)
    orb_score = _orb_similarity(prepared_crop, prepared_template)
    template_score = _template_similarity(prepared_crop, prepared_template)
    hsv_score = _hsv_similarity(prepared_crop, prepared_template)
    return (0.78 * orb_score) + (0.12 * template_score) + (0.10 * hsv_score)


def _match_icon_slots(image: Any, slots: List[Tuple[float, float, float, float]], templates: List[Tuple[str, Any]]) -> List[Dict[str, Any]]:
    """逐个裁剪固定图标槽位，并使用传统图像相似度匹配模板。"""
    slot_candidates: List[List[Optional[Tuple[str, float]]]] = []
    for index, slot in enumerate(slots):
        crop = _crop_ratio(image, slot)
        if _is_empty_icon_slot(crop):
            slot_candidates.append([None])
            continue
        candidate_scores: Dict[str, float] = {}
        for name, template in templates:
            score = _icon_similarity(crop, template)
            candidate_scores[name] = max(candidate_scores.get(name, 0.0), score)
        candidates = list(candidate_scores.items())
        ranked_candidates = sorted(candidates, key=lambda item: item[1], reverse=True)
        best_candidates = ranked_candidates[:1]
        if best_candidates:
            best_score = best_candidates[0][1]
            second_score = ranked_candidates[1][1] if len(ranked_candidates) > 1 else 0.0
            if best_score < ICON_MATCH_THRESHOLD or best_score - second_score < ICON_MATCH_MARGIN:
                best_candidates = []
        slot_candidates.append([None] + best_candidates)

    best_combo: Tuple[Optional[Tuple[str, float]], ...] = tuple()
    best_total = -1.0
    best_count = -1
    for combo in product(*slot_candidates):
        names = [candidate[0] for candidate in combo if candidate is not None]
        if len(names) != len(set(names)):
            continue
        total = sum(candidate[1] for candidate in combo if candidate is not None)
        count = len(names)
        if count > best_count or (count == best_count and total > best_total):
            best_combo = combo
            best_total = total
            best_count = count

    matches: List[Dict[str, Any]] = []
    for index, candidate in enumerate(best_combo):
        if candidate is None:
            continue
        name, score = candidate
        matches.append({
            "slot": index + 1,
            "name": name,
            "score": round(score, 4),
        })
    return matches


def _match_icon_slots_with_cnn(
    image: Any,
    slots: List[Tuple[float, float, float, float]],
    classifier: Any,
    threshold: float,
) -> List[Dict[str, Any]]:
    matches: List[Dict[str, Any]] = []
    used_names = set()
    for index, slot in enumerate(slots):
        crop = _crop_ratio(image, slot)
        testing = threshold <= 0
        if not testing and _is_empty_icon_slot(crop):
            continue
        match = classifier.predict(crop)
        if match["score"] < threshold or (not testing and match["name"] in used_names):
            if testing:
                used_names.add(match["name"])
                matches.append({
                    "slot": index + 1,
                    "name": match["name"],
                    "score": match["score"],
                    "engine": "cnn",
                    "low_confidence": True,
                })
            continue
        used_names.add(match["name"])
        matches.append({
            "slot": index + 1,
            "name": match["name"],
            "score": match["score"],
            "engine": "cnn",
        })
    return matches


def parse_yuanshen_icon_matches(image_bytes: bytes, icon_engine: str = "template") -> Dict[str, Any]:
    """从元神截图识别技能和特技图标，返回名称、分数和警告。"""
    try:
        import cv2
        import numpy as np
    except Exception as exc:
        raise RuntimeError("服务器缺少图标识别依赖 cv2/numpy，请安装 opencv-python-headless 后重启应用") from exc

    image_array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
    if image is None:
        return {"skills": [], "specials": [], "warnings": ["未能读取截图图片"]}
    image = _normalize_yuanshen_image(image)

    engine = (icon_engine or "template").strip().lower()
    if engine not in {"cnn", "template"}:
        engine = "template"

    skill_templates = _load_icon_templates("技能")
    special_templates = _load_icon_templates("特技")
    warnings: List[str] = []
    if not skill_templates:
        warnings.append("未找到 picture/技能 图标模板")
    if not special_templates:
        warnings.append("未找到 picture/特技 图标模板")

    special_matches = _match_icon_slots(image, SPECIAL_SLOTS, special_templates)[:3]
    if engine == "cnn":
        try:
            skill_classifier = _load_cnn_classifier("技能")
            if skill_classifier:
                warnings.insert(0, "图标识别使用 CNN/ONNX 测试通道（技能 CNN，特技模板）")
                warnings.append("CNN测试模式会显示每个非空技能槽位的最佳预测，请按分数人工核对")
                return {
                    "skills": _match_icon_slots_with_cnn(image, SKILL_SLOTS, skill_classifier, 0.0)[:5],
                    "specials": special_matches,
                    "warnings": warnings,
                    "engine": "cnn",
                }
            warnings.insert(0, "未找到技能 CNN/ONNX 模型，技能和特技均使用模板匹配")
        except Exception as exc:
            raise RuntimeError(f"CNN 技能图标识别失败: {exc}") from exc

    warnings.insert(0, "图标识别使用模板匹配通道")
    return {
        "skills": _match_icon_slots(image, SKILL_SLOTS, skill_templates)[:5],
        "specials": special_matches,
        "warnings": warnings,
        "engine": "template",
    }


def parse_yuanshen_ocr(raw_text: str) -> Dict[str, Any]:
    """从元神 OCR 原文中提取名称、成长档位和融合数值。"""
    text = raw_text or ""
    compact = _compact_text(text)
    fields: Dict[str, Any] = {}
    warnings: List[str] = []

    name = _extract_name(compact)
    if name:
        fields["name"] = name
    else:
        warnings.append("未能识别元神名称，请手动核对")

    for field, labels in GROWTH_FIELDS:
        value = _extract_growth_value(compact, labels)
        if value is None:
            continue
        growth = _growth_label(value)
        if growth:
            fields[field] = growth
            fields[f"{field}_value"] = value
        else:
            warnings.append(f"{labels[0]} {value} 超出已知区间，请手动核对")

    if not any(field in fields for field, _labels in GROWTH_FIELDS):
        warnings.append("未能识别成长数值，请检查截图清晰度")

    fields["ocr_note"] = "成长档位按截图数值和当前区间表换算；技能/特技图标按本地模板相似度匹配，请核对后填入"
    return {"fields": fields, "warnings": warnings}

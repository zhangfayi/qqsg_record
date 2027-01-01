import re
import tempfile
from typing import Any, Dict, Iterable, List, Optional, Tuple

# Service 层放不适合塞进路由的复杂逻辑。
# 这里先把截图交给 OCR 引擎得到文字，再用规则从文字中提取装备字段。


def _compact_text(value: str) -> str:
    """移除空白，降低 OCR 换行和多余空格对正则匹配的影响。"""
    return re.sub(r"\s+", "", value or "")


def _first_int(pattern: str, text: str) -> Optional[int]:
    match = re.search(pattern, text)
    if not match:
        return None
    return int(match.group(1))


def _last_allowed_int(pattern: str, text: str, allowed: Optional[Iterable[int]] = None) -> Optional[int]:
    values = [int(value) for value in re.findall(pattern, text)]
    if not values:
        return None
    if allowed is None:
        return values[-1]
    allowed_set = set(allowed)
    allowed_values = [value for value in values if value in allowed_set]
    return allowed_values[-1] if allowed_values else None


def _parse_ocr_result(result: Any) -> Tuple[List[str], List[float]]:
    lines: List[str] = []
    scores: List[float] = []

    if isinstance(result, tuple) and result:
        result = result[0]

    for item in result or []:
        text = ""
        score = None
        if isinstance(item, dict):
            text = str(item.get("text") or item.get("rec_text") or "")
            score = item.get("score") or item.get("rec_score")
        elif isinstance(item, (list, tuple)):
            if len(item) >= 2:
                text = str(item[1])
            if len(item) >= 3:
                score = item[2]
        if text.strip():
            lines.append(text.strip())
            if isinstance(score, (int, float)):
                scores.append(float(score))

    return lines, scores


def run_ocr(image_bytes: bytes) -> Dict[str, Any]:
    """执行通用 OCR，返回文本行、合并后的原文和平均置信度。"""
    try:
        from rapidocr_onnxruntime import RapidOCR
    except Exception as exc:
        raise RuntimeError("服务器缺少 OCR 依赖，请安装 rapidocr-onnxruntime 后重启应用") from exc

    engine = RapidOCR()
    try:
        result = engine(image_bytes)
    except Exception:
        with tempfile.NamedTemporaryFile(suffix=".png") as temp_file:
            temp_file.write(image_bytes)
            temp_file.flush()
            result = engine(temp_file.name)

    lines, scores = _parse_ocr_result(result)
    confidence = round(sum(scores) / len(scores), 4) if scores else None
    return {"lines": lines, "raw_text": "\n".join(lines), "confidence": confidence}


def _match_catalog(text: str, catalog: Iterable[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """用 OCR 原文匹配装备目录，优先选择名称更长、更精确的项目。"""
    compact = _compact_text(text)
    matches = []
    for item in catalog:
        name = str(item.get("name") or "")
        if name and _compact_text(name) in compact:
            matches.append(item)
    if not matches:
        return None
    return sorted(matches, key=lambda item: len(str(item.get("name") or "")), reverse=True)[0]


def _detect_quality(text: str) -> Optional[str]:
    if "红色" in text or "红装" in text:
        return "红色"
    if "黄色" in text or "黄装" in text:
        return "黄色"
    if "绿色" in text or "绿装" in text:
        return "绿色"
    if "橙色" in text or "橙装" in text:
        return "橙色"
    return None


def _detect_remodel_type(text: str, compact: str) -> Optional[str]:
    if "精致" in text:
        return "精致"
    if "浑然天成" in text or "浑然" in text:
        return "浑然"
    if "鬼神" in text:
        prestige = _first_int(r"装备声望限制[:：]?(\d+)", compact)
        if prestige is not None:
            if prestige >= 400000:
                return "大鬼"
            if 160000 <= prestige <= 200000:
                return "小鬼"
        return None
    return None


def _detect_remodel_attr(text: str) -> Optional[str]:
    aliases = {
        "致命一击": "致命",
        "致命": "致命",
        "月蚀": "月蚀",
        "月蚀如箭": "月蚀",
        "纳术": "纳术",
        "窒息": "窒息",
        "室息": "窒息",
        "刮骨": "刮骨",
    }
    for keyword, normalized in aliases.items():
        if keyword in text:
            return normalized
    return None


def _detect_remodel_attr_level(text: str, compact: str, attr: Optional[str]) -> Optional[int]:
    if not attr:
        return None
    attr_patterns = {
        "致命": r"致命(?:一击)?\+?(\d+)",
        "月蚀": r"月蚀(?:如箭)?\+?(\d+)",
        "纳术": r"纳术\+?(\d+)",
        "窒息": r"窒息\+?(\d+)",
        "窒息": r"室息\+?(\d+)",
        "刮骨": r"刮骨\+?(\d+)",
    }
    level = _last_allowed_int(attr_patterns.get(attr, ""), compact, range(3, 10))
    if level is not None:
        return level
    return _last_allowed_int(r"\+(\d+)", compact, range(3, 10)) if attr in text else None


def _detect_resist_attr(text: str) -> Optional[str]:
    if "眩晕抵抗" in text or "眩晕" in text:
        return "眩晕"
    if "恐惧抵抗" in text or "恐惧" in text:
        return "恐惧"
    return None


def _parse_helmet_fields(fields: Dict[str, Any], text: str, compact: str) -> None:
    if fields.get("part") != "头部":
        return

    physical_defense = _last_allowed_int(r"物防\+?(\d+)", compact, range(1, 100))
    if physical_defense is not None:
        fields["helmet_physical_defense"] = physical_defense

    magic_defense = _last_allowed_int(r"魔防\+?(\d+)", compact, range(1, 100))
    if magic_defense is not None:
        fields["helmet_magic_defense"] = magic_defense

    constitution = _last_allowed_int(r"体质\+?(\d+)", compact, range(2, 15))
    if constitution is not None:
        fields["helmet_constitution"] = constitution

    physical_defense_bonus = _last_allowed_int(r"物防强化\+?(\d+)", compact)
    if physical_defense_bonus is not None:
        fields["helmet_physical_defense_bonus"] = physical_defense_bonus

    magic_defense_bonus = _last_allowed_int(r"魔防强化\+?(\d+)", compact)
    if magic_defense_bonus is not None:
        fields["helmet_magic_defense_bonus"] = magic_defense_bonus

    remodel_attr = _detect_resist_attr(text)
    if remodel_attr:
        fields["helmet_remodel_attr"] = remodel_attr
        level = _last_allowed_int(r"(?:眩晕|恐惧)抵抗\+?(\d+)", compact, range(3, 10))
        if level is not None:
            fields["helmet_remodel_attr_level"] = level

    four_symbol = _last_allowed_int(r"(?:青龙|白虎|朱雀|玄武)之(?:盾|力)\+?(\d+)", compact, range(3, 9))
    if four_symbol is not None:
        fields["helmet_four_symbol"] = four_symbol


def _parse_top_fields(fields: Dict[str, Any], compact: str) -> None:
    if fields.get("part") != "上装":
        return

    physical_defense = _last_allowed_int(r"物防\+?(\d+)", compact, range(1, 100))
    if physical_defense is not None:
        fields["top_physical_defense"] = physical_defense

    magic_defense = _last_allowed_int(r"魔防\+?(\d+)", compact, range(1, 100))
    if magic_defense is not None:
        fields["top_magic_defense"] = magic_defense

    guard_resist_level = _last_allowed_int(r"禁卫抗性等级\+?(\d+)", compact, range(2, 7))
    if guard_resist_level is not None:
        fields["top_guard_resist_level"] = guard_resist_level

    physical_defense_bonus = _last_allowed_int(r"物防强化\+?(\d+)", compact)
    if physical_defense_bonus is not None:
        fields["top_physical_defense_bonus"] = physical_defense_bonus

    magic_defense_bonus = _last_allowed_int(r"魔防强化\+?(\d+)", compact)
    if magic_defense_bonus is not None:
        fields["top_magic_defense_bonus"] = magic_defense_bonus

    remodel_attr_level = _last_allowed_int(r"禁卫\+?(\d+)", compact, range(3, 10))
    if remodel_attr_level is not None:
        fields["top_remodel_attr_level"] = remodel_attr_level

    four_symbol = _last_allowed_int(r"(?:青龙|白虎|朱雀|玄武)之(?:盾|力)\+?(\d+)", compact, range(3, 9))
    if four_symbol is not None:
        fields["top_four_symbol"] = four_symbol


def _parse_glove_fields(fields: Dict[str, Any], compact: str) -> None:
    if fields.get("part") != "手套":
        return

    strength = _last_allowed_int(r"武力\+?(\d+)", compact, range(2, 15))
    if strength is not None:
        fields["glove_strength"] = strength

    speed_resist_level = _last_allowed_int(r"奋迅抗性等级\+?(\d+)", compact, range(2, 7))
    if speed_resist_level is not None:
        fields["glove_speed_resist_level"] = speed_resist_level

    damage_bonus = _last_allowed_int(r"伤害强化\+?(\d+)", compact, range(8, 16))
    if damage_bonus is not None:
        fields["glove_damage_bonus"] = damage_bonus

    crit_damage_level = _last_allowed_int(r"必伤\+?(\d+)", compact, range(3, 10))
    if crit_damage_level is not None:
        fields["glove_crit_damage_level"] = crit_damage_level

    four_symbol = _last_allowed_int(r"(?:青龙|白虎|朱雀|玄武)之(?:盾|力)\+?(\d+)", compact, range(3, 9))
    if four_symbol is not None:
        fields["glove_four_symbol"] = four_symbol


def _parse_bottom_fields(fields: Dict[str, Any], compact: str) -> None:
    if fields.get("part") != "下装":
        return

    physical_defense = _last_allowed_int(r"物防\+?(\d+)", compact, range(1, 100))
    if physical_defense is not None:
        fields["bottom_physical_defense"] = physical_defense

    magic_defense = _last_allowed_int(r"魔防\+?(\d+)", compact, range(1, 100))
    if magic_defense is not None:
        fields["bottom_magic_defense"] = magic_defense

    constitution = _last_allowed_int(r"体质\+?(\d+)", compact, range(2, 15))
    if constitution is not None:
        fields["bottom_constitution"] = constitution

    physical_defense_bonus = _last_allowed_int(r"物防强化\+?(\d+)", compact)
    if physical_defense_bonus is not None:
        fields["bottom_physical_defense_bonus"] = physical_defense_bonus

    magic_defense_bonus = _last_allowed_int(r"魔防强化\+?(\d+)", compact)
    if magic_defense_bonus is not None:
        fields["bottom_magic_defense_bonus"] = magic_defense_bonus

    fairy_spell_level = _last_allowed_int(r"仙法\+?(\d+)", compact, range(3, 10))
    if fairy_spell_level is not None:
        fields["bottom_fairy_spell_level"] = fairy_spell_level

    four_symbol = _last_allowed_int(r"(?:青龙|白虎|朱雀|玄武)之(?:盾|力)\+?(\d+)", compact, range(3, 9))
    if four_symbol is not None:
        fields["bottom_four_symbol"] = four_symbol


def _parse_shoe_fields(fields: Dict[str, Any], text: str, compact: str) -> None:
    if fields.get("part") != "鞋子":
        return

    speed = _last_allowed_int(r"速度\+?(\d+)", compact)
    if speed is not None:
        fields["shoe_speed"] = speed

    jump = _last_allowed_int(r"跳跃\+?(\d+)", compact)
    if jump is not None:
        fields["shoe_jump"] = jump

    evasion = _last_allowed_int(r"回避\+?(\d+)", compact, range(8, 22))
    if evasion is not None:
        fields["shoe_evasion"] = evasion

    if "僵直抵抗" in text or "僵直" in text:
        fields["shoe_remodel_attr"] = "僵直"
        level = _last_allowed_int(r"僵直抵抗\+?(\d+)", compact, range(3, 10))
        if level is not None:
            fields["shoe_bind_level"] = level
    elif "缚足抵抗" in text or "缚足" in text:
        fields["shoe_remodel_attr"] = "缚足"
        level = _last_allowed_int(r"缚足抵抗\+?(\d+)", compact, range(3, 10))
        if level is not None:
            fields["shoe_bind_level"] = level

    four_symbol = _last_allowed_int(r"(?:青龙|白虎|朱雀|玄武)之(?:盾|力)\+?(\d+)", compact, range(3, 9))
    if four_symbol is not None:
        fields["shoe_four_symbol"] = four_symbol


def parse_equipment_ocr(raw_text: str, catalog: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    """把 OCR 原文解析成装备表单字段，并附带需要人工检查的提示。"""
    text = raw_text or ""
    compact = _compact_text(text)
    catalog_match = _match_catalog(text, catalog)
    fields: Dict[str, Any] = {}
    warnings: List[str] = []

    if catalog_match:
        fields["name"] = catalog_match.get("name")
        fields["level"] = catalog_match.get("level")
        fields["job"] = catalog_match.get("job")
        fields["part"] = catalog_match.get("part")
    else:
        warnings.append("未能从装备目录匹配装备名称，请手动核对名称、等级、职业和部位")

    if "适用职业" in text:
        for job in ["剑侍", "游侠", "仙术"]:
            if job in text:
                fields["job"] = job
                break

    level = _first_int(r"等级限制[:：]?\s*(\d+)", compact)
    if level is not None:
        fields["level"] = level

    if "射击武器" in text or "单手武器" in text or "双手武器" in text or "弓" in text:
        fields["part"] = "武器"
    elif "手套" in text:
        fields["part"] = "手套"
    elif "下装" in text or "裤" in text:
        fields["part"] = "下装"
    elif "鞋" in text or "战靴" in text:
        fields["part"] = "鞋子"

    quality = _detect_quality(text)
    if quality:
        fields["quality"] = quality

    remodel_type = _detect_remodel_type(text, compact)
    if remodel_type:
        fields["remodel_type"] = remodel_type

    if fields.get("part") == "武器":
        attack = _last_allowed_int(r"物攻\+?(\d+)", compact, range(18, 85, 6))
        if attack is not None:
            fields["attack"] = attack

        strength = _last_allowed_int(r"武力\+?(\d+)", compact, range(3, 14))
        if strength is not None:
            fields["strength"] = strength

        crit = _last_allowed_int(r"必伤\+?(\d+)", compact, range(1, 5))
        if crit is not None:
            fields["crit"] = crit

        speed = _last_allowed_int(r"奋迅(?:抗性等级)?\+?(\d+)", compact, range(2, 7))
        if speed is not None:
            fields["speed"] = speed

        damage_bonus = _last_allowed_int(r"伤害强化\+?(\d+)", compact, range(20, 41))
        if damage_bonus is not None:
            fields["damage_bonus"] = damage_bonus

        remodel_attr = _detect_remodel_attr(text)
        if remodel_attr:
            fields["remodel_attr"] = remodel_attr

        remodel_attr_level = _detect_remodel_attr_level(text, compact, remodel_attr)
        if remodel_attr_level is not None:
            fields["remodel_attr_level"] = remodel_attr_level

        four_damage = _last_allowed_int(r"(?:青龙|白虎|朱雀|玄武)之力\+?(\d+)", compact, range(3, 9))
        if four_damage is not None:
            fields["four_damage"] = four_damage

    _parse_top_fields(fields, compact)
    _parse_helmet_fields(fields, text, compact)
    _parse_glove_fields(fields, compact)
    _parse_bottom_fields(fields, compact)
    _parse_shoe_fields(fields, text, compact)

    if any(symbol in text for symbol in ["青龙", "白虎", "朱雀", "玄武"]):
        fields["ocr_note"] = "已识别四象相关文字，请核对四象伤害；品质仍需按截图颜色手动确认"

    return {"fields": fields, "warnings": warnings}

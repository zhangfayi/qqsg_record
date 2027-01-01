#!/usr/bin/env python3
"""Predict yuanshen skill/special slots with exported ONNX models.

Standalone experiment script; it does not call the production OCR route.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
import onnxruntime as ort


YUANSHEN_REFERENCE_IMAGE_SIZE = (1414, 1210)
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--skill-model")
    parser.add_argument("--special-model")
    parser.add_argument("--threshold", type=float, default=0.65)
    return parser.parse_args()


def normalize_yuanshen_image(image: np.ndarray) -> np.ndarray:
    target_width, target_height = YUANSHEN_REFERENCE_IMAGE_SIZE
    height, width = image.shape[:2]
    if width == target_width and height == target_height:
        return image
    return cv2.resize(image, (target_width, target_height), interpolation=cv2.INTER_AREA)


def crop_ratio(image: np.ndarray, slot: Tuple[float, float, float, float]) -> np.ndarray:
    height, width = image.shape[:2]
    x_ratio, y_ratio, w_ratio, h_ratio = slot
    x = max(0, int(round(width * x_ratio)))
    y = max(0, int(round(height * y_ratio)))
    crop_width = max(1, int(round(width * w_ratio)))
    crop_height = max(1, int(round(height * h_ratio)))
    return image[y:min(height, y + crop_height), x:min(width, x + crop_width)]


def is_empty_icon_slot(crop: np.ndarray) -> bool:
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    saturation = hsv[:, :, 1]
    value = hsv[:, :, 2]
    bright_colored = ((saturation > 45) & (value > 65)).mean()
    return bool(bright_colored < 0.08)


def softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - logits.max(axis=1, keepdims=True)
    exp = np.exp(shifted)
    return exp / exp.sum(axis=1, keepdims=True)


class OnnxIconClassifier:
    def __init__(self, model_path: str) -> None:
        self.model_path = Path(model_path)
        metadata_path = self.model_path.with_suffix(self.model_path.suffix + ".labels.json")
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        self.labels = metadata["labels"]
        self.image_size = int(metadata.get("image_size", 64))
        self.mean = np.array(metadata["normalization"]["mean"], dtype=np.float32)
        self.std = np.array(metadata["normalization"]["std"], dtype=np.float32)
        self.session = ort.InferenceSession(os.fspath(self.model_path), providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name

    def preprocess(self, image: np.ndarray) -> np.ndarray:
        inner = image[5:-5, 5:-5] if image.shape[0] > 16 and image.shape[1] > 16 else image
        resized = cv2.resize(inner, (self.image_size, self.image_size), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        rgb = (rgb - self.mean) / self.std
        return rgb.transpose(2, 0, 1)[None, :, :, :].astype(np.float32)

    def predict(self, image: np.ndarray) -> Dict[str, Any]:
        batch = self.preprocess(image)
        logits = self.session.run(None, {self.input_name: batch})[0]
        probs = softmax(logits)
        index = int(probs[0].argmax())
        return {"name": self.labels[index], "score": round(float(probs[0, index]), 4)}


def predict_slots(
    image: np.ndarray,
    classifier: Optional[OnnxIconClassifier],
    slots: List[Tuple[float, float, float, float]],
    threshold: float,
) -> List[Dict[str, Any]]:
    if classifier is None:
        return []
    matches: List[Dict[str, Any]] = []
    seen = set()
    for index, slot in enumerate(slots, start=1):
        crop = crop_ratio(image, slot)
        if is_empty_icon_slot(crop):
            continue
        match = classifier.predict(crop)
        if match["score"] < threshold or match["name"] in seen:
            continue
        seen.add(match["name"])
        matches.append({"slot": index, **match})
    return matches


def main() -> None:
    args = parse_args()
    image = cv2.imread(args.image, cv2.IMREAD_COLOR)
    if image is None:
        raise SystemExit(f"Cannot read image: {args.image}")
    image = normalize_yuanshen_image(image)

    skill_classifier = OnnxIconClassifier(args.skill_model) if args.skill_model else None
    special_classifier = OnnxIconClassifier(args.special_model) if args.special_model else None
    result = {
        "skills": predict_slots(image, skill_classifier, SKILL_SLOTS, args.threshold),
        "specials": predict_slots(image, special_classifier, SPECIAL_SLOTS, args.threshold),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

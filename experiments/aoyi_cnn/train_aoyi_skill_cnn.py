#!/usr/bin/env python3
"""Train a grayscale-friendly CNN for 奥义 skill icon classification."""

from __future__ import annotations

import argparse
import json
import math
import os
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import cv2
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset


IMAGE_SIZE = 64
MEAN = np.array([0.5, 0.5, 0.5], dtype=np.float32)
STD = np.array([0.25, 0.25, 0.25], dtype=np.float32)
LABEL_ALIASES = {
    "灼烧": "灼伤",
    "狂雨星箭阵": "狂羽星箭阵",
    "流风碎玉剑": "流风碎玉箭",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--templates", required=True, help="Directory like picture/奥义技能")
    parser.add_argument("--output", required=True, help="Output ONNX path")
    parser.add_argument("--epochs", type=int, default=80)
    parser.add_argument("--steps-per-epoch", type=int, default=360)
    parser.add_argument("--batch-size", type=int, default=48)
    parser.add_argument("--learning-rate", type=float, default=0.001)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def canonical_label(value: str) -> str:
    return LABEL_ALIASES.get(value, value)


def load_templates(root: Path) -> Tuple[List[str], List[np.ndarray]]:
    labels: List[str] = []
    images: List[np.ndarray] = []
    seen = set()
    for path in sorted(root.rglob("*.png")):
        image = cv2.imread(os.fspath(path), cv2.IMREAD_COLOR)
        if image is None:
            continue
        label = canonical_label(path.parent.name if path.parent != root else path.stem)
        if label in seen:
            raise SystemExit(f"Duplicate label after normalization: {label}")
        seen.add(label)
        labels.append(label)
        images.append(image)
    if len(labels) < 2:
        raise SystemExit(f"Need at least two template classes under {root}")
    return labels, images


def crop_inner(image: np.ndarray) -> np.ndarray:
    if image.shape[0] > 18 and image.shape[1] > 18:
        return image[4:-4, 4:-4]
    return image


def resize_pad(image: np.ndarray, size: int = IMAGE_SIZE) -> np.ndarray:
    height, width = image.shape[:2]
    scale = min(size / max(1, width), size / max(1, height))
    new_width = max(1, int(round(width * scale)))
    new_height = max(1, int(round(height * scale)))
    resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
    canvas = np.zeros((size, size, 3), dtype=np.uint8)
    x = (size - new_width) // 2
    y = (size - new_height) // 2
    canvas[y:y + new_height, x:x + new_width] = resized
    return canvas


def random_perspective(image: np.ndarray) -> np.ndarray:
    height, width = image.shape[:2]
    jitter = random.uniform(0.0, 4.0)
    src = np.float32([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]])
    dst = src + np.float32([
        [random.uniform(-jitter, jitter), random.uniform(-jitter, jitter)],
        [random.uniform(-jitter, jitter), random.uniform(-jitter, jitter)],
        [random.uniform(-jitter, jitter), random.uniform(-jitter, jitter)],
        [random.uniform(-jitter, jitter), random.uniform(-jitter, jitter)],
    ])
    matrix = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(image, matrix, (width, height), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def augment_icon(image: np.ndarray) -> np.ndarray:
    image = resize_pad(crop_inner(image))
    height, width = image.shape[:2]

    if random.random() < 0.85:
        max_crop = random.randint(0, 8)
        left = random.randint(0, max_crop)
        top = random.randint(0, max_crop)
        right = random.randint(0, max_crop)
        bottom = random.randint(0, max_crop)
        image = image[top:height - bottom if bottom else height, left:width - right if right else width]
        image = resize_pad(image)

    if random.random() < 0.45:
        image = cv2.flip(image, 1)

    angle = random.uniform(-12.0, 12.0)
    scale = random.uniform(0.78, 1.18)
    tx = random.uniform(-6.0, 6.0)
    ty = random.uniform(-6.0, 6.0)
    matrix = cv2.getRotationMatrix2D((IMAGE_SIZE / 2, IMAGE_SIZE / 2), angle, scale)
    matrix[:, 2] += (tx, ty)
    image = cv2.warpAffine(image, matrix, (IMAGE_SIZE, IMAGE_SIZE), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

    if random.random() < 0.35:
        image = random_perspective(image)

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
    if random.random() < 0.72:
        hsv[:, :, 1] *= random.uniform(0.0, 0.45)
    else:
        hsv[:, :, 1] *= random.uniform(0.55, 1.35)
    hsv[:, :, 2] *= random.uniform(0.55, 1.45)
    hsv[:, :, 1:] = np.clip(hsv[:, :, 1:], 0, 255)
    image = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    if random.random() < 0.55:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        image = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    alpha = random.uniform(0.75, 1.30)
    beta = random.uniform(-22, 22)
    image = np.clip(image.astype(np.float32) * alpha + beta, 0, 255).astype(np.uint8)

    if random.random() < 0.45:
        image = cv2.GaussianBlur(image, (3, 3), random.uniform(0.1, 0.9))

    if random.random() < 0.70:
        noise = np.random.normal(0, random.uniform(2.0, 10.0), image.shape).astype(np.float32)
        image = np.clip(image.astype(np.float32) + noise, 0, 255).astype(np.uint8)

    if random.random() < 0.30:
        cut = random.randint(5, 14)
        x = random.randint(0, IMAGE_SIZE - cut)
        y = random.randint(0, IMAGE_SIZE - cut)
        fill = int(np.median(image))
        image[y:y + cut, x:x + cut] = fill

    if random.random() < 0.55:
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), random.randint(38, 92)]
        ok, encoded = cv2.imencode(".jpg", image, encode_param)
        if ok:
            image = cv2.imdecode(encoded, cv2.IMREAD_COLOR)

    return image


def to_tensor(image: np.ndarray) -> torch.Tensor:
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    rgb = (rgb - MEAN) / STD
    return torch.from_numpy(rgb.transpose(2, 0, 1))


class AugmentedIconDataset(Dataset):
    def __init__(self, images: Sequence[np.ndarray], samples: int) -> None:
        self.images = list(images)
        self.samples = samples

    def __len__(self) -> int:
        return self.samples

    def __getitem__(self, index: int) -> Tuple[torch.Tensor, int]:
        label_index = random.randrange(len(self.images))
        return to_tensor(augment_icon(self.images[label_index])), label_index


class TinyAoyiCNN(nn.Module):
    def __init__(self, classes: int) -> None:
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 24, 3, padding=1),
            nn.BatchNorm2d(24),
            nn.SiLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(24, 48, 3, padding=1),
            nn.BatchNorm2d(48),
            nn.SiLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(48, 96, 3, padding=1),
            nn.BatchNorm2d(96),
            nn.SiLU(inplace=True),
            nn.Conv2d(96, 96, 3, padding=1, groups=3),
            nn.BatchNorm2d(96),
            nn.SiLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(0.20),
            nn.Linear(96, classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.classifier(self.features(x))


@dataclass
class Metrics:
    loss: float
    accuracy: float


def run_epoch(model: nn.Module, loader: DataLoader, criterion: nn.Module, optimizer: torch.optim.Optimizer | None) -> Metrics:
    training = optimizer is not None
    model.train(training)
    total_loss = 0.0
    total_correct = 0
    total = 0
    for x, y in loader:
        if training:
            optimizer.zero_grad(set_to_none=True)
        logits = model(x)
        loss = criterion(logits, y)
        if training:
            loss.backward()
            optimizer.step()
        total_loss += float(loss.item()) * y.numel()
        total_correct += int((logits.argmax(dim=1) == y).sum().item())
        total += int(y.numel())
    return Metrics(total_loss / max(1, total), total_correct / max(1, total))


def export_onnx(model: nn.Module, output: Path, labels: Sequence[str]) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    model.eval()
    dummy = torch.randn(1, 3, IMAGE_SIZE, IMAGE_SIZE)
    torch.onnx.export(
        model,
        dummy,
        os.fspath(output),
        input_names=["image"],
        output_names=["logits"],
        dynamic_axes={"image": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=17,
    )
    metadata = {
        "kind": "aoyi-skill",
        "image_size": IMAGE_SIZE,
        "labels": list(labels),
        "normalization": {
            "mean": MEAN.tolist(),
            "std": STD.tolist(),
            "color": "RGB",
        },
    }
    output.with_suffix(output.suffix + ".labels.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    args = parse_args()
    seed_everything(args.seed)
    labels, images = load_templates(Path(args.templates))

    model = TinyAoyiCNN(classes=len(labels))
    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate, weight_decay=0.001)

    train_samples = max(args.batch_size * args.steps_per_epoch, len(labels) * 80)
    val_samples = max(len(labels) * 24, 512)
    train_loader = DataLoader(AugmentedIconDataset(images, train_samples), batch_size=args.batch_size, shuffle=False)
    val_loader = DataLoader(AugmentedIconDataset(images, val_samples), batch_size=args.batch_size, shuffle=False)

    best_state: Dict[str, torch.Tensor] | None = None
    best_accuracy = -1.0
    for epoch in range(1, args.epochs + 1):
        train = run_epoch(model, train_loader, criterion, optimizer)
        with torch.no_grad():
            val = run_epoch(model, val_loader, criterion, None)
        if val.accuracy >= best_accuracy:
            best_accuracy = val.accuracy
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}
        print(
            f"epoch={epoch:03d} train_loss={train.loss:.4f} train_acc={train.accuracy:.3f} "
            f"val_loss={val.loss:.4f} val_acc={val.accuracy:.3f}"
        )

    if best_state is not None:
        model.load_state_dict(best_state)
    export_onnx(model, Path(args.output), labels)
    print(f"saved {args.output}")
    print("note: validation is augmentation-only; verify with real 奥义 screenshots.")


if __name__ == "__main__":
    main()

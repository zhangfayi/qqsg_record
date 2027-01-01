#!/usr/bin/env python3
"""Train a tiny CNN for yuanshen icon classification and export ONNX.

This is an experiment-only script. It does not import or modify the app runtime.
"""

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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--templates", required=True, help="Directory like picture/技能")
    parser.add_argument("--kind", default="icon", help="Human label used in metadata")
    parser.add_argument("--output", required=True, help="Output ONNX path")
    parser.add_argument("--epochs", type=int, default=25)
    parser.add_argument("--steps-per-epoch", type=int, default=200)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--learning-rate", type=float, default=0.001)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def load_templates(root: Path) -> Tuple[List[str], List[np.ndarray]]:
    labels: List[str] = []
    images: List[np.ndarray] = []
    for path in sorted(root.rglob("*.png")):
        image = cv2.imread(os.fspath(path), cv2.IMREAD_COLOR)
        if image is None:
            continue
        label = path.parent.name if path.parent != root else path.stem
        labels.append(label)
        images.append(image)
    if len(labels) < 2:
        raise SystemExit(f"Need at least two template classes under {root}")
    return labels, images


def center_crop_inner(image: np.ndarray) -> np.ndarray:
    if image.shape[0] > 16 and image.shape[1] > 16:
        return image[5:-5, 5:-5]
    return image


def resize_icon(image: np.ndarray, size: int = IMAGE_SIZE) -> np.ndarray:
    return cv2.resize(center_crop_inner(image), (size, size), interpolation=cv2.INTER_AREA)


def random_background(size: int) -> np.ndarray:
    """Generate a random background that mimics game UI."""
    bg_type = random.choice(["solid", "gradient", "noise", "dark", "light"])

    if bg_type == "solid":
        color = np.array([random.randint(20, 200) for _ in range(3)], dtype=np.uint8)
        bg = np.full((size, size, 3), color, dtype=np.uint8)

    elif bg_type == "gradient":
        bg = np.zeros((size, size, 3), dtype=np.uint8)
        c1 = np.array([random.randint(20, 180) for _ in range(3)])
        c2 = np.array([random.randint(20, 180) for _ in range(3)])
        direction = random.choice(["h", "v", "d"])
        for i in range(size):
            for j in range(size):
                if direction == "h":
                    t = j / size
                elif direction == "v":
                    t = i / size
                else:
                    t = (i + j) / (2 * size)
                bg[i, j] = (c1 * (1 - t) + c2 * t).astype(np.uint8)

    elif bg_type == "noise":
        bg = np.random.randint(30, 180, (size, size, 3), dtype=np.uint8)
        bg = cv2.GaussianBlur(bg, (5, 5), 0)

    elif bg_type == "dark":
        bg = np.random.randint(10, 60, (size, size, 3), dtype=np.uint8)

    else:  # light
        bg = np.random.randint(180, 240, (size, size, 3), dtype=np.uint8)

    return bg


def paste_icon_on_background(icon: np.ndarray, bg: np.ndarray) -> np.ndarray:
    """Paste icon onto background with alpha blending simulation."""
    h, w = icon.shape[:2]
    bh, bw = bg.shape[:2]

    # Random position
    y0 = random.randint(0, max(0, bh - h))
    x0 = random.randint(0, max(0, bw - w))

    # Create a mask from the icon (non-black pixels)
    gray = cv2.cvtColor(icon, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 10, 255, cv2.THRESH_BINARY)
    mask = mask.astype(np.float32) / 255.0

    # Slightly erode mask to avoid sharp edges
    kernel = np.ones((2, 2), np.uint8)
    mask = cv2.erode(mask, kernel, iterations=1)

    # Blend
    result = bg.copy()
    for c in range(3):
        result[y0:y0+h, x0:x0+w, c] = (
            icon[:, :, c] * mask + bg[y0:y0+h, x0:x0+w, c] * (1 - mask)
        ).astype(np.uint8)

    return result


def augment_icon(image: np.ndarray) -> np.ndarray:
    icon = resize_icon(image, 48)  # Smaller to leave room for background

    # === Spatial transforms ===

    # Scale: 0.7 ~ 1.3
    scale = random.uniform(0.7, 1.3)
    h, w = icon.shape[:2]
    new_h, new_w = int(h * scale), int(w * scale)
    icon = cv2.resize(icon, (new_w, new_h), interpolation=cv2.INTER_AREA)
    # Crop or pad back to 48x48
    if new_h > 48 or new_w > 48:
        y0 = max(0, (new_h - 48) // 2)
        x0 = max(0, (new_w - 48) // 2)
        icon = icon[y0:y0+48, x0:x0+48]
    else:
        pad_h = (48 - new_h) // 2
        pad_w = (48 - new_w) // 2
        icon = cv2.copyMakeBorder(icon, pad_h, 48-new_h-pad_h, pad_w, 48-new_w-pad_w,
                                   cv2.BORDER_REFLECT_101)

    # Rotation: ±15°
    angle = random.uniform(-15, 15)
    matrix = cv2.getRotationMatrix2D((24, 24), angle, 1.0)
    icon = cv2.warpAffine(icon, matrix, (48, 48), flags=cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_REFLECT_101)

    # Translation: ±8px
    tx = random.uniform(-8, 8)
    ty = random.uniform(-8, 8)
    matrix = np.float32([[1, 0, tx], [0, 1, ty]])
    icon = cv2.warpAffine(icon, matrix, (48, 48), flags=cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_REFLECT_101)

    # Perspective transform (small)
    if random.random() < 0.3:
        pts1 = np.float32([[0, 0], [48, 0], [0, 48], [48, 48]])
        pts2 = pts1 + np.random.uniform(-3, 3, pts1.shape).astype(np.float32)
        matrix = cv2.getPerspectiveTransform(pts1, pts2)
        icon = cv2.warpPerspective(icon, matrix, (48, 48), borderMode=cv2.BORDER_REFLECT_101)

    # === Color transforms ===

    # Brightness: 0.6 ~ 1.4
    hsv = cv2.cvtColor(icon, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 2] *= random.uniform(0.6, 1.4)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)

    # Saturation: 0.5 ~ 1.5
    hsv[:, :, 1] *= random.uniform(0.5, 1.5)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)

    # Hue shift: ±10
    hsv[:, :, 0] = (hsv[:, :, 0] + random.uniform(-10, 10)) % 180
    icon = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    # Contrast: 0.7 ~ 1.3
    icon = icon.astype(np.float32)
    icon = icon * random.uniform(0.7, 1.3) + (128 - 128 * random.uniform(0.7, 1.3))
    icon = np.clip(icon, 0, 255).astype(np.uint8)

    # === Degradation ===

    # Blur: 40% probability
    if random.random() < 0.40:
        ksize = random.choice([3, 5])
        icon = cv2.GaussianBlur(icon, (ksize, ksize), random.uniform(0.3, 1.2))

    # Noise: 50% probability
    if random.random() < 0.50:
        noise = np.random.normal(0, random.uniform(3, 10), icon.shape).astype(np.float32)
        icon = np.clip(icon.astype(np.float32) + noise, 0, 255).astype(np.uint8)

    # JPEG compression: 30% probability
    if random.random() < 0.30:
        quality = random.randint(40, 85)
        ok, encoded = cv2.imencode(".jpg", icon, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
        if ok:
            icon = cv2.imdecode(encoded, cv2.IMREAD_COLOR)

    # Random erasing/cutout: 20% probability
    if random.random() < 0.20:
        erase_h = random.randint(4, 12)
        erase_w = random.randint(4, 12)
        erase_y = random.randint(0, 48 - erase_h)
        erase_x = random.randint(0, 48 - erase_w)
        icon[erase_y:erase_y+erase_h, erase_x:erase_x+erase_w] = \
            np.random.randint(0, 255, (erase_h, erase_w, 3), dtype=np.uint8)

    # === Compose onto background ===
    bg = random_background(IMAGE_SIZE)
    result = paste_icon_on_background(icon, bg)

    return result


def to_tensor(image: np.ndarray) -> torch.Tensor:
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    rgb = (rgb - np.array([0.485, 0.456, 0.406], dtype=np.float32)) / np.array([0.229, 0.224, 0.225], dtype=np.float32)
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


class FixedIconDataset(Dataset):
    def __init__(self, images: Sequence[np.ndarray], repeats: int) -> None:
        self.items: List[Tuple[np.ndarray, int]] = []
        for label_index, image in enumerate(images):
            for _ in range(repeats):
                self.items.append((augment_icon(image), label_index))

    def __len__(self) -> int:
        return len(self.items)

    def __getitem__(self, index: int) -> Tuple[torch.Tensor, int]:
        image, label = self.items[index]
        return to_tensor(image), label


class TinyIconCNN(nn.Module):
    def __init__(self, classes: int) -> None:
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.Conv2d(32, 32, 3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Dropout2d(0.15),

            nn.Conv2d(32, 64, 3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.Conv2d(64, 64, 3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Dropout2d(0.20),

            nn.Conv2d(64, 128, 3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.Conv2d(128, 128, 3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(0.30),
            nn.Linear(128, classes),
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
    return Metrics(loss=total_loss / max(1, total), accuracy=total_correct / max(1, total))


def export_onnx(model: nn.Module, output: Path, labels: Sequence[str], kind: str) -> None:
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
        "kind": kind,
        "image_size": IMAGE_SIZE,
        "labels": list(labels),
        "normalization": {
            "mean": [0.485, 0.456, 0.406],
            "std": [0.229, 0.224, 0.225],
            "color": "RGB",
        },
    }
    output.with_suffix(output.suffix + ".labels.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    args = parse_args()
    seed_everything(args.seed)

    labels, images = load_templates(Path(args.templates))
    model = TinyIconCNN(classes=len(labels))
    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate, weight_decay=0.001)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs, eta_min=1e-5)

    train_samples = max(args.batch_size * args.steps_per_epoch, len(labels) * 80)
    val_repeats = max(10, math.ceil(200 / len(labels)))
    train_loader = DataLoader(AugmentedIconDataset(images, train_samples), batch_size=args.batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(FixedIconDataset(images, val_repeats), batch_size=args.batch_size, shuffle=False, num_workers=0)

    best_state: Dict[str, torch.Tensor] | None = None
    best_accuracy = -1.0

    for epoch in range(1, args.epochs + 1):
        train = run_epoch(model, train_loader, criterion, optimizer)
        with torch.no_grad():
            val = run_epoch(model, val_loader, criterion, None)
        scheduler.step()

        if val.accuracy >= best_accuracy:
            best_accuracy = val.accuracy
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}

        lr = optimizer.param_groups[0]['lr']
        print(
            f"epoch={epoch:03d} "
            f"train_loss={train.loss:.4f} train_acc={train.accuracy:.3f} "
            f"val_loss={val.loss:.4f} val_acc={val.accuracy:.3f} "
            f"best_acc={best_accuracy:.3f} lr={lr:.6f}"
        )

    if best_state is not None:
        model.load_state_dict(best_state)
    export_onnx(model, Path(args.output), labels, args.kind)
    print(f"saved {args.output} (best_acc={best_accuracy:.3f})")


if __name__ == "__main__":
    main()

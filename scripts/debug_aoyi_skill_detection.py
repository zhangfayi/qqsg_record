#!/usr/bin/env python3
"""Render debug overlays for 奥义 skill row/icon detection."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import cv2
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if os.fspath(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, os.fspath(PROJECT_ROOT))

from app.services.aoyi_ocr import (
    render_aoyi_skill_debug_image,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("image", help="奥义截图路径")
    parser.add_argument("--output", default="debug/aoyi_skill_detection.png", help="输出标注图路径")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    image_path = Path(args.image)
    image_bytes = image_path.read_bytes()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(render_aoyi_skill_debug_image(image_bytes))
    print(output.resolve())


if __name__ == "__main__":
    main()

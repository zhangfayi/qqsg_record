# 奥义技能 CNN 实验

目标：保留现有“职业行 + 格子定位”，只把每个格子的技能分类从模板匹配换成 CNN。这样灰度图、暗色图、轻微裁剪和压缩时更稳。

## 安装训练依赖

```bash
python3 -m venv .venv-aoyi-cnn
source .venv-aoyi-cnn/bin/activate
pip install -r experiments/aoyi_cnn/requirements-train.txt
```

## 训练并导出

```bash
python experiments/aoyi_cnn/train_aoyi_skill_cnn.py \
  --templates picture/奥义技能 \
  --output experiments/aoyi_cnn/out/aoyi_skill_cnn.onnx
```

主项目会自动优先加载：

```text
experiments/aoyi_cnn/out/aoyi_skill_cnn.onnx
experiments/aoyi_cnn/out/aoyi_skill_cnn.onnx.labels.json
```

如果模型不存在，会回退到旧的模板分类。

## 增强策略

训练时会大量模拟实际截图情况：随机裁剪、平移、缩放、轻微旋转、透视扰动、水平翻转、灰度化、降饱和、亮度/对比度变化、模糊、噪声、JPEG 压缩、随机遮挡。水平翻转会改变某些图标方向，但你明确希望多做翻转增强，所以这里默认开启。

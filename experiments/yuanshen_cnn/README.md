# 元神图标 CNN 旁路实验

这个目录用于训练元神技能图标 CNN。当前主项目只让“技能”使用 CNN；“特技”仍使用模板匹配。

## 是否值得试

可以试。当前线上逻辑是 ORB/模板/HSV 相似度，优点是不需要训练，缺点是截图缩放、压缩、局部边框差异会让分数波动。小 CNN 对这类固定图标分类通常更稳，尤其类别数量不多、部署只做推理时，模型可以很小。

但要注意：如果每个技能只有 1 张模板图，增强数据并不等于真实新样本。它能帮助模型适应亮度、缩放、偏移、模糊、压缩和轻微裁剪，不能保证适应完全不同来源的截图。最好后续把实际截图裁出来的 slot 图标也放进数据目录。

## 安装训练依赖

训练依赖没有写入项目根 `requirements.txt`，避免影响原项目。

```bash
python3 -m venv .venv-yuanshen-cnn
source .venv-yuanshen-cnn/bin/activate
pip install -r experiments/yuanshen_cnn/requirements-train.txt
```

## 训练并导出技能 ONNX

```bash
python experiments/yuanshen_cnn/train_icon_cnn.py \
  --templates picture/技能 \
  --kind skill \
  --output experiments/yuanshen_cnn/out/yuanshen_skill_cnn.onnx
```

默认会为每张模板动态增强，训练一个 64x64 输入的小模型。导出的旁边会生成 `.labels.json`，预测时需要一起使用。

主项目只加载技能模型 `experiments/yuanshen_cnn/out/yuanshen_skill_cnn.onnx`。前端选择 CNN 时，技能槽用 CNN，特技槽仍用模板匹配。

## 独立预测整张截图

```bash
python experiments/yuanshen_cnn/predict_slots_onnx.py \
  --image picture/yuanshen_screenshot.png \
  --skill-model experiments/yuanshen_cnn/out/yuanshen_skill_cnn.onnx
```

这个脚本复用了当前项目里的元神 slot 坐标，但不会改动或调用线上接口。

## 2GB CPU 部署建议

- 只部署 ONNX，不部署 PyTorch。
- batch size 用 1。
- 模型输入保持 64x64。
- 如果只在服务端预测元神截图，先裁 slot 再推理，每张截图最多 8 次小模型推理，内存占用很低。
- 真实接入前，要用实际截图建立一组人工核对集，否则增强验证集会偏乐观。

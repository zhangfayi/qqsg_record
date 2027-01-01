**简体中文** · [English](README.en.md)

# QQ 三国价格记录系统

用浏览器记录 QQ 三国的物品价格，按属性查找同类物品，比较报价并单独管理已购买记录。数据保存在本机 SQLite 中。首次启动为空库，程序不会自动拉取行情。

- **价格查询**　装备、元神、灵魄、奥义、灵兽和灵珠各有专用表单。其他物品可按名称和描述模糊搜索，结果按价格从低到高排列。
- **截图录入**　装备、元神和奥义支持本地 OCR。识别后先核对字段，再填入表单并保存。
- **记录管理**　在「子女」页记录培养信息和成本，在「已购买」页查询购买记录，在「后台」维护下拉选项。

## 示例：从截图录入元神

在「元神」页粘贴游戏截图，点击「识别截图」。左侧保留原图，右侧列出识别出的成长值、技能和特技，方便逐项对照。

![元神识别预览，左侧为游戏原图，右侧显示成长值、技能相似度和异常提示](docs/images/yuanshen-ocr.png)

图中「防御配合成长」被识别为 **809.000**，超出了已知范围。对照原图可见该项为 **3.08**。点击「确认填入表单」后，记得修正再保存。图中的「CNN测试」模式使用仓库自带的[元神技能模型](experiments/yuanshen_cnn/out/)。

## 在本机运行

准备 Git 和 64 位 Python 3.10，首次安装需要联网。FastAPI 同时提供接口和原生 HTML、CSS、JavaScript 页面，无需 Node.js 或独立数据库服务。

### 1. 获取源码

```bash
git clone https://github.com/zhangfayi/qqsg_record.git
cd qqsg_record
```

也可以从 [GitHub 仓库](https://github.com/zhangfayi/qqsg_record) 下载 ZIP，解压后进入含有 `requirements.txt` 的目录。

### 2. 创建并激活虚拟环境

**macOS / Linux**

```bash
python3.10 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. 安装依赖并启动

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

打开 [首页](http://127.0.0.1:8000/) 或 [API 交互文档](http://127.0.0.1:8000/docs)。在「物品」页填写名称、描述和价格，提交后用名称查询，确认记录已保存。

按 Ctrl+C 停止。下次从项目根目录激活已有环境，重复最后一条启动命令即可。端口占用时将命令和访问地址中的 8000 一起改为 8001。

## 本地数据和演示模式

- 首次启动会在**当前工作目录**创建 `qqsg_equipment.db` 和数据表。若记录突然为空，先检查启动目录。备份或恢复时先停止服务，再复制或替换该文件。旧库启动时可能自动补列，升级前请备份。
- 只读演示可在启动前执行 `export DEMO_MODE=1`（PowerShell 用 `$env:DEMO_MODE="1"`）。重启后查看 [演示状态](http://127.0.0.1:8000/demo-status)。设为 `0` 并重启恢复写入。
- 演示模式拦截业务写入，仍允许查询和三个根路径 OCR 接口。它不会隐藏已有数据。服务没有登录验证，`debug/` 里的调试图片可通过 HTTP 访问，请仅在可信本机使用。

## 可选资源与导入

仓库已包含[元神技能模型](experiments/yuanshen_cnn/out/)（32 类）和[奥义技能模型](experiments/aoyi_cnn/out/)（39 类），无需重新训练。请将每组的 `.onnx`、`.onnx.data` 和 `.onnx.labels.json` 文件保留在同一目录下。

仓库不附带个人记录、抓取结果、装备目录、训练截图或图标模板。手动记录和查询无需额外资源。

| 功能 | 本地准备 |
| --- | --- |
| 装备名称和属性匹配 | 根目录下的 `./ equipment.json` 文件名开头有一个空格。内容为 JSON 数组，每项含 `name`、`level`、`job`、`part`。缺省时目录接口仍会读取已录入的装备。 |
| 元神 | 选择「CNN测试」即可使用内置技能模型。模板模式需要 `picture/技能/`，两种模式下识别特技都需要 `picture/特技/`。 |
| 奥义 | 请在 `picture/奥义技能/` 下提供 PNG 图标模板。程序找到可用模板后才会调用内置模型，否则跳过技能识别。 |
| 可选 CNN 训练 | 参见 [元神实验](experiments/yuanshen_cnn/README.md) 和 [奥义实验](experiments/aoyi_cnn/README.md)。模型及配套标签保存在各实验的 `out/` 下。 |

[导入脚本](scripts/) 只处理已有的解码结果。首次先启动一次应用建表，停服并备份，再将格式匹配的文件放到 `decoded_results/`。以元神为例，先预览导入统计。

```bash
python scripts/import_decoded_yuanshen.py --help
python scripts/import_decoded_yuanshen.py --decoded-dir ./decoded_results --dry-run
```

检查结果后移除 `--dry-run` 才会写入。装备导入还需要目录文件，可通过 `--catalog` 指定路径。

## 代码导航

[应用入口](app/main.py) 负责建表、注册路由和提供静态文件。[路由](app/routers/) 处理请求，[数据模型](app/models/) 定义表，[请求和响应结构](app/schemas/) 校验字段，[识别服务](app/services/) 解析截图。[前端](static/) 可直接修改，刷新页面即可查看变化。

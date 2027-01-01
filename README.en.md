[简体中文](README.md) · **English**

# QQ Sanguo Price Tracker

Record QQ Sanguo listings, compare prices by item attributes and keep a separate purchase history. The Chinese-language web interface stores records locally in SQLite. A fresh installation starts empty and does not fetch market listings.

- **Prices** — Use dedicated forms for equipment, Yuanshen, Lingpo, Aoyi, Lingshou and Lingzhu. Search miscellaneous items by partial name or description to see the lowest prices first.
- **Screenshots** — Run local OCR on equipment, Yuanshen and Aoyi screenshots. Review the extracted fields before filling and saving the form.
- **Management** — Track child development costs under 子女, review purchases under 已购买 and maintain dropdown values under 后台.

## Example · Import a Yuanshen screenshot

Paste a game screenshot into the 元神 tab and click 识别截图. Compare the original on the left with the growth values, skills and special abilities on the right.

![Yuanshen screenshot alongside extracted stats, skill similarity scores and a warning about an out-of-range value](docs/images/yuanshen-ocr.png)

The app flags **809.000** for 防御配合成长 because it falls outside the known range. The original shows **3.08**. Click 确认填入表单 to fill the form, then correct the value before saving. The CNN test mode shown here uses the bundled [Yuanshen skill model](experiments/yuanshen_cnn/out/).

## Run locally

Install Git and 64-bit Python 3.10. Internet access is required for the initial installation. FastAPI serves both the API and the plain HTML, CSS and JavaScript interface. No Node.js build or separate database server is required.

### 1. Get the source

```bash
git clone https://github.com/zhangfayi/qqsg_record.git
cd qqsg_record
```

Alternatively, download a ZIP from the [GitHub repository](https://github.com/zhangfayi/qqsg_record), extract it and open a terminal in the directory containing `requirements.txt`.

### 2. Create and activate a virtual environment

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

### 3. Install dependencies and start the server

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open the [app](http://127.0.0.1:8000/) or [interactive API docs](http://127.0.0.1:8000/docs). To try it out, select 物品, submit a name, description and price, then search by name to verify the saved record.

Press Ctrl+C to stop. Next time, activate the existing environment from the project root and repeat the last command. If port 8000 is busy, change it to 8001 in the command and URLs.

## Storage and demo mode

- Startup creates `qqsg_equipment.db` in the **working directory**. If records appear to be missing, check where you launched the server. Stop the server before copying or replacing the file. Back up before upgrading because startup can add columns to older databases.
- For a read-only demo, run `export DEMO_MODE=1` or `$env:DEMO_MODE="1"` in PowerShell before starting the server. Check [demo status](http://127.0.0.1:8000/demo-status). Set the value to `0` and restart to enable writes.
- Demo mode blocks record changes while allowing reads and the three root-level OCR endpoints. Existing data remains visible. There is no login, and files in `debug/` are served over HTTP. Keep the service on a trusted local machine.

## Optional assets and imports

The repository includes pretrained skill classifiers for [Yuanshen](experiments/yuanshen_cnn/out/) (32 classes) and [Aoyi](experiments/aoyi_cnn/out/) (39 classes). Keep each model’s `.onnx`, `.onnx.data` and `.onnx.labels.json` files together. No retraining is required.

The repository excludes personal records, downloaded listings, catalogs, training screenshots and icon templates. Manual entry and search work without them.

| Feature | Local setup |
| --- | --- |
| Equipment matching | The filename in `./ equipment.json` starts with a space. Supply a JSON array of objects with `name`, `level`, `job` and `part`. The catalog endpoint also reads equipment already in the database. |
| Yuanshen | Select CNN测试 to use the bundled skill model. Template mode requires `picture/技能/`. Both modes require `picture/特技/` for special abilities. |
| Aoyi | Add PNG icon templates under `picture/奥义技能/`. The app skips skill recognition unless it finds a readable template before loading the bundled model. |
| Optional CNN training | See the [Yuanshen](experiments/yuanshen_cnn/README.md) and [Aoyi](experiments/aoyi_cnn/README.md) guides in Chinese. Keep models and labels together in each experiment’s `out/` directory. |

The [import scripts](scripts/) process existing decoded files. Start the app once to initialize tables, stop it and back up the database. Put compatible files in `decoded_results/`. Preview a Yuanshen import with the following commands.

```bash
python scripts/import_decoded_yuanshen.py --help
python scripts/import_decoded_yuanshen.py --decoded-dir ./decoded_results --dry-run
```

Review the summary before removing `--dry-run` to write records. Equipment imports also require a catalog file, configurable with `--catalog`.

## Code guide

The [entry point](app/main.py) initializes tables, registers routes and serves [frontend files](static/). [Routers](app/routers/) handle requests, [models](app/models/) define database tables, [schemas](app/schemas/) validate API data and [OCR services](app/services/) parse screenshots.

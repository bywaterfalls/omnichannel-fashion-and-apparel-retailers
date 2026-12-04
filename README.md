# Omnichannel Fashion & Apparel: Revenue Leakage Audit & Power BI Developer Architecture

![Python](https://img.shields.io/badge/Python-3.11-1F4E78?style=flat-square&logo=python&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%7C%20PBIR%204.0%20%7C%20TMDL-F2C811?style=flat-square&logo=powerbi&logoColor=black)
![DuckDB](https://img.shields.io/badge/DuckDB-Out--of--Core%20SQL-FFF000?style=flat-square&logo=duckdb&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-Zero%20Local%20Dependencies-2496ED?style=flat-square&logo=docker&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/ML%20Audit-Scikit--Learn-F7931E?style=flat-square&logo=scikit-learn&logoColor=white)

> **Enterprise Proof-of-Capability Repository:** Automated end-to-end financial data audit, multi-currency normalization, leakage-free ML readiness gating, dimensional star-schema engineering, and programmatic **Power BI Project (`.pbip` + `PBIR 4.0` + `TMDL`)** deployment built for multi-region omnichannel fashion and apparel retailers.

---

## Data Privacy Disclaimer

All data within this repository has been fully anonymized and synthesized to protect client confidentiality.

---

## The Enterprise Business Case

### Client Problem
A multi-region omnichannel fashion and apparel retailer (`7` countries, `4` currencies, `35` stores, `8,078,693` raw ERP/POS/CRM records) faced severe **margin compression**, **trapped working capital**, and **omnichannel logistics friction**—while raw reporting was distorted by un-normalized local currencies (`CNY`, `EUR`, `GBP`, `USD`) compared against USD manufacturing costs, `19,644` colliding `(Invoice ID, Line)` return keys (`21,514` overlapping lines), `98,295` returns silently zeroing `Discount` to `0%`, and a raw data health score of **Grade F (`40.4 / 100`)**.

### Architectural Solution
1. **Zero-Dependency Containerized Audit Engine:** Provisioned a reproducible Docker environment (`JupyterLab` + `DuckDB` + `PyArrow` + `Scikit-Learn`) to deduplicate `6,416,029` cleaned transactions, normalize `4` currencies via contemporaneous monthly empirical FX parity, isolate business-critical columns, and expose `5` fatal ML data leakage traps (`RET-` invoice prefix, `00:00:00` midnight return timestamp artifact, zeroed return `Discount`, `Invoice Total`, and `Line Total`).
2. **Programmatic Star Schema & BI-as-Code (`.pbip` + `PBIR 4.0` + `TMDL`):** Automatically normalized the `106,817`-row monthly store-category mart into a `6`-table star schema (`1` fact + `5` conformed dimensions with surrogate keys), programmatically compiled a tab-indented `TMDL` semantic model with `5` verified DAX measures, and generated `14` schema-validated `PBIR 4.0` Z-Pattern visuals alongside a one-click Windows Power BI Desktop launcher (`launch_windows_dashboard.bat`) and an interactive Dockerized web dashboard (`docker_dashboard_server.py`).

### Delivered ROI & Quantified Cost of Inaction
* **`$646,865.09 / month` (`$7,762,381.03 / year`)** in direct realized cash bleed identified across return refunds (`$636,786.76 / month`) and direct below-cost promotional sales (`$10,078.32 / month` across `115,585` lines sold under manufacturing cost; `11` of `26` sub-categories drive `82.6%` of below-cost losses).
* **`$1,667,495.84 / month`** in gross promotional discount compression headroom (`$44,265,680.21` total markdowns; `10%` promo guardrail tightening recovers `$166,749.58 / month`).
* **`$17,318,449.44`** in trapped working capital quantified across returned inventory COGS (`$6,470,282.39`) and `17,386` ultra-slow tail SKUs (`$10,848,167.05` floor stock exposure).
* **ML Governance Cost Avoidance:** Stripping the `5` leakage vectors proved non-leaky Return prediction achieves only **ROC-AUC = `0.5273`** (preventing deployment of a flawed model and defining the exact missing inventory, freight, and return-reason telemetry), while confirming **R² = `0.9980`** viability for promotional margin guardrails.

---

## Architecture & Visuals

### End-to-End Solution Architecture
![Enterprise Retail Data Audit & Power BI Architecture](docs/images/architecture_diagram.png)

### Power BI Python Visual — 80/20 Sub-Category Below-Cost Bleed (`pbi_python_visual.py`)
![Power BI Python Pareto Visual](docs/images/pbi_pareto_visual.png)

### Phase 1 Executive Data Audit Visuals
* **Margin Compression & 80/20 Below-Cost Bleed**
![Margin Compression & 80/20 Below-Cost Financial Bleed](docs/images/01_margin_compression_pareto.png)

* **Temporal Financial Bleed & Compounding Promotional Risk (2023–2025)**
![Temporal Financial Bleed Timeline](docs/images/02_temporal_financial_bleed.png)

* **Store Staffing Bottleneck & Pre-ML Feature Leakage Audit**
![Store Operational Bottlenecks & Data Leakage Matrix](docs/images/03_logistics_and_leakage_audit.png)

> **Design System:** Strict 3-color Z-Pattern layout (`#1F4E78` Executive Blue for positive performance, `#C0392B` Alert Red for financial bleed & 80/20 Pareto drivers, `#7F8C8D` Neutral Grey for baseline/markdown context) documented in [`dashboard_blueprint.md`](dashboard_blueprint.md) and [`pbi_python_visual.py`](pbi_python_visual.py). *(To embed a live Windows Power BI Desktop canvas capture, save a screenshot as `docs/images/powerbi_executive_dashboard.png` and link it above.)*

---

## Technical Quickstart

### 1. Clone the Repository & Inspect Developer Mode Files
```bash
git clone https://github.com/<your-org>/<your-repo-name>.git
cd <your-repo-name>
```
Inspect the source-controlled BI-as-Code artifacts directly in VS Code or any text editor:
* **Project Entrypoint:** `Executive_Dashboard.pbip`
* **Semantic Model (TMDL):** `Executive_Dashboard.SemanticModel/definition/` (`model.tmdl`, `relationships.tmdl`, `expressions.tmdl`, `tables/*.tmdl`)
* **Report Layer (PBIR 4.0):** `Executive_Dashboard.Report/definition/` (`report.json`, `pages/executive_overview/visuals/*/visual.json`)

### 2. Launch in Power BI Desktop (Windows)
Large production CSVs (`star_schema/`) are excluded via `.gitignore`. To preview the model with the bundled anonymized demonstration data:
```powershell
# Copy demonstration dataset into the local star_schema folder (or point DataFolderPath to sample_data)
New-Item -ItemType Directory -Force -Path .\star_schema | Out-Null
Copy-Item .\sample_data\*.csv .\star_schema\

# Dynamically configure DataFolderPath (UTF-8 without BOM) and open in Power BI Desktop
.\launch_windows_dashboard.bat
```
*(When Power BI Desktop opens, click **Refresh** if prompted for local file permissions.)*

### 3. Run the Interactive Web Dashboard (Docker / Python)
```bash
python docker_dashboard_server.py
# Open http://127.0.0.1:8501 in your browser
```

---

## Work With Us

Our firm specializes in solving data bottlenecks and scaling BI infrastructure. To explore how we can implement this architecture for your organization, reach out at [Insert Company Email/Website].

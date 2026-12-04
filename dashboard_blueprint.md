# Executive Power BI Dashboard Blueprint (Z-Pattern Architecture)

**Project:** Omnichannel Fashion & Apparel Retail Audit (`Executive_Dashboard.pbip`)  
**Canvas:** 16:9 (`1280 × 720`) | **Grain:** `fact_store_category_monthly` (`106,817` rows)

---

## 1. Strict 3-Color Executive Palette
| Role | Hex Code | Usage Rule |
| :--- | :--- | :--- |
| **Neutral Grey (Baseline)** | `#7F8C8D` / `#E5E7EB` | Structural text, non-80% Pareto bars, gridlines, slicer backgrounds, baseline comparisons |
| **Alert Red (Financial Bleed)** | `#C0392B` | `Direct Financial Bleed USD`, `below_cost_loss_usd`, `Return Rate Pct` spikes, 80% Pareto driver bars |
| **Executive Blue (Positive Performance)** | `#1F4E78` | `Net Sales USD`, `Gross Margin Pct`, cumulative Pareto curve, positive YoY trajectory |

---

## 2. Z-Pattern Visual Placement Map (`1280 × 720`)

### **Zone 1 — Top & Left Navigation Slicers (Eye Entry Anchor)**
* **Top Horizontal Filter Bar (`y: 0–75`):**
  * `dim_date[year_month]` (Dropdown / Date Range; sorted by `year_month_sort`)
  * `dim_store[store_country]` (Horizontal Tile Slicer)
  * `dim_fulfillment[fulfillment_scope]` (`Local` / `Cross-City` / `Cross-Border`)
* **Left Vertical Rail (`x: 0–220, y: 85–720`):**
  * `dim_product_category[category]` & `dim_product_category[sub_category]` (Hierarchy Slicer)
  * `dim_store[store_name]` (Searchable List Slicer)
  * **Conditional Data Telemetry Roadmap Callout Box** (Bottom-Left Rail — see Section 3)

### **Zone 2 — Top-Left to Top-Right KPI Strip (`x: 235–1265, y: 85–195`)**
5 Borderless Executive KPI Cards displaying the verified DAX measures embedded on `fact_store_category_monthly`:
1. **`Net Sales USD`** — Baseline: **$302,355,872.25** (*Executive Blue `#1F4E78`*)
2. **`Gross Margin Pct`** — Baseline: **61.67%** (*Executive Blue `#1F4E78`*)
3. **`Direct Financial Bleed USD`** — Baseline: **$17,171,810.75** (*Alert Red `#C0392B`*)
4. **`Discount Giveaway USD`** — Baseline: **$44,265,680.21** (*Neutral Grey `#7F8C8D`*)
5. **`Return Rate Pct`** — Baseline: **5.28%** (*Alert Red `#C0392B`*)

### **Zone 3 — Center Analytical Core (`x: 235–1265, y: 210–475`)**
* **Center-Left (`x: 235–780`): Python Visual (`pbi_python_visual.py`)**  
  * 80/20 Pareto Chart of `below_cost_loss_usd` by `dim_product_category[sub_category]`.  
  * Drag exact `Values` columns: `fact_row_key`, `category`, `sub_category`, `transaction_type`, `net_line_total_usd`, `below_cost_loss_usd`, `discount_giveaway_usd`.
* **Center-Right (`x: 795–1265`): Clustered Bar / Matrix — Regional & Store Operational Bleed**  
  * Axis: `dim_store[store_name]` | Values: `Direct Financial Bleed USD`, `Net Sales USD`, `Return Rate Pct`.  
  * Sort descending by `Direct Financial Bleed USD` to spotlight `Store New York`, `Store Los Angeles`, and `Store Shanghai` workload hubs.

### **Zone 4 — Bottom Temporal Trend Sweep (`x: 235–1265, y: 490–710`)**
* **Line & Stacked Column Chart (`dim_date[year_month]` sorted by `year_month_sort`):**  
  * Column Values: `Net Sales USD` (*Blue `#1F4E78`*) vs. `Discount Giveaway USD` (*Grey `#7F8C8D`*)  
  * Line Overlay (Secondary Axis): `Direct Financial Bleed USD` (*Red `#C0392B`*)  
  * *Tooltip Note:* Flag `2025-03` as partial trailing month (18 active days through `2025-03-18`).

---

## 3. Data Telemetry Roadmap (Phase 1 ML Readiness = NO)
> **[!WARNING] DATA TELEMETRY ROADMAP — REQUIRED BEFORE FULL LOGISTICS & RETURN ML**  
> Phase 1 empirical modeling proved that stripping 5 synthetic/post-event leakage vectors (`RET-` prefix, `00:00:00` timestamp, zeroed return `Discount`, `Invoice Total`, `Line Total`) leaves Return Prediction at **ROC-AUC ≈ 0.53**. Do **not** deploy automated return-blocking or freight-routing models until ERP/WMS captures:
> 1. **Inventory Snapshot & Reorder Telemetry:** Daily stock-on-hand per `store_id` × `sku`, safety-stock thresholds, and vendor lead times (replaces proxy tail-SKU floor capital estimates with true Days Inventory Outstanding).
> 2. **Logistics & Fulfillment Telemetry:** Order channel flag (`In-Store` vs. `BOPIS` vs. `Ship-from-Store` vs. `E-Com`), carrier freight cost USD, parcel distance, and delivery SLA timestamps.
> 3. **Return Reason Codes & Original-Sale Foreign Key:** Structured `return_reason` (`Size/Fit`, `Defective`, `Changed Mind`) and explicit `original_invoice_id` foreign key linking `RET-` lines back to `INV-` sales.

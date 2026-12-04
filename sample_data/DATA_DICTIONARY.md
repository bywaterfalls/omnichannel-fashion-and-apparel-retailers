# Star Schema Data Dictionary (`sample_data/`)

All column names are locked to lowercase `snake_case` across CSVs, Power Query M, TMDL, DAX, and Python visuals.
To run `Executive_Dashboard.pbip` using only the bundled GitHub demo sample, copy `sample_data/*.csv` into `star_schema/` or point `DataFolderPath` in `Executive_Dashboard.SemanticModel/definition/expressions.tmdl` to `sample_data`.

## Tables & Verified Schema

### 1. `fact_store_category_monthly.csv` (Monthly Store x Category x Fulfillment x Transaction Type Grain)
| Column | Type | Description |
| :--- | :--- | :--- |
| `fact_row_key` | `int64` | Surrogate primary key & Power BI Python visual granularity key |
| `date_key` | `int64` | Foreign key (`YYYYMM01` monthly anchor) -> `dim_date[date_key]` |
| `store_key` | `int64` | Foreign key -> `dim_store[store_key]` |
| `category_key` | `int64` | Foreign key -> `dim_product_category[category_key]` |
| `fulfillment_key` | `int64` | Foreign key -> `dim_fulfillment[fulfillment_key]` |
| `tx_type_key` | `int64` | Foreign key -> `dim_transaction_type[tx_type_key]` |
| `tx_lines` | `int64` | Transaction line count |
| `total_units` | `int64` | Total units sold or returned |
| `net_line_total_usd` | `float64` | Contemporaneous monthly FX-normalized USD revenue (`>0` Sale, `<0` Return refund) |
| `total_cogs_usd` | `float64` | USD manufacturing cost (`Production Cost * Quantity`) |
| `gross_margin_usd` | `float64` | Realized Sale gross margin in USD (`0.00` on Returns) |
| `discount_giveaway_usd` | `float64` | Gross promotional markdowns given away in USD |
| `below_cost_lines` | `int64` | Count of sale lines sold below manufacturing cost |
| `below_cost_loss_usd` | `float64` | Direct out-of-pocket loss (`COGS - Net Revenue`) on below-cost sales |

### 2. Dimension Tables (`dim_*.csv`)
* **`dim_date.csv`:** `date_key` (`YYYYMMDD`), `date`, `year`, `quarter`, `month_num`, `month_name` (`sortByColumn: month_num`), `year_month`, `year_month_sort` (`YYYYMM`).
* **`dim_store.csv`:** `store_key`, `store_id`, `store_name`, `store_country`, `store_city`, `store_employees`.
* **`dim_product_category.csv`:** `category_key`, `category`, `sub_category`, `category_label`.
* **`dim_fulfillment.csv`:** `fulfillment_key`, `fulfillment_scope` (`Local`, `Cross-City`, `Cross-Border`), `is_nonlocal`.
* **`dim_transaction_type.csv`:** `tx_type_key`, `transaction_type` (`Sale`, `Return`).

## Verified Executive DAX Measures (`fact_store_category_monthly`)
1. **`Net Sales USD`** — Realized Sale revenue in USD.
2. **`Gross Margin Pct`** — `DIVIDE(Sale Gross Margin USD, Net Sales USD, 0)`.
3. **`Direct Financial Bleed USD`** — `ABS(Return Cash Refunds USD) + Below-Cost Sale Loss USD`.
4. **`Discount Giveaway USD`** — Total promotional markdown giveaway across Sales.
5. **`Return Rate Pct`** — `DIVIDE(Return Lines, Total Lines, 0)`.

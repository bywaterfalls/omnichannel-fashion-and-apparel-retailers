#!/usr/bin/env python3
"""
Dockerized Interactive Executive Dashboard (Z-Pattern Architecture)
Reads directly from /workspace/powerbi_project/star_schema/*.csv and serves
an interactive 3-color Z-Pattern BI dashboard on http://0.0.0.0:8501.
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pandas as pd

BASE_DIR = Path("/workspace/powerbi_project") if Path("/workspace/powerbi_project").exists() else Path("powerbi_project")
STAR_DIR = BASE_DIR / "star_schema"


def build_dashboard_html() -> str:
    fact = pd.read_csv(STAR_DIR / "fact_store_category_monthly.csv")
    dim_date = pd.read_csv(STAR_DIR / "dim_date.csv")[["date_key", "year_month", "year_month_sort", "year"]].drop_duplicates()
    dim_store = pd.read_csv(STAR_DIR / "dim_store.csv")[["store_key", "store_name", "store_country", "store_employees"]]
    dim_cat = pd.read_csv(STAR_DIR / "dim_product_category.csv")[["category_key", "category", "sub_category", "category_label"]]
    dim_ful = pd.read_csv(STAR_DIR / "dim_fulfillment.csv")[["fulfillment_key", "fulfillment_scope"]]
    dim_tx = pd.read_csv(STAR_DIR / "dim_transaction_type.csv")[["tx_type_key", "transaction_type"]]

    df = (
        fact.merge(dim_date, on="date_key", how="left")
        .merge(dim_store, on="store_key", how="left")
        .merge(dim_cat, on="category_key", how="left")
        .merge(dim_ful, on="fulfillment_key", how="left")
        .merge(dim_tx, on="tx_type_key", how="left")
    )

    # Compact aggregation by (year_month, store_name, store_country, category_label, category, fulfillment_scope)
    # Pivot Sale vs Return metrics per slice so client-side cross-filtering is instantaneous (~18k compact records)
    sales = df[df["transaction_type"] == "Sale"].groupby(
        ["year_month", "year_month_sort", "store_name", "store_country", "category", "sub_category", "category_label", "fulfillment_scope"],
        as_index=False,
    ).agg(
        sale_lines=("tx_lines", "sum"),
        net_sales=("net_line_total_usd", "sum"),
        gross_margin=("gross_margin_usd", "sum"),
        disc_giveaway=("discount_giveaway_usd", "sum"),
        below_cost_loss=("below_cost_loss_usd", "sum"),
    )
    rets = df[df["transaction_type"] == "Return"].groupby(
        ["year_month", "year_month_sort", "store_name", "store_country", "category", "sub_category", "category_label", "fulfillment_scope"],
        as_index=False,
    ).agg(
        ret_lines=("tx_lines", "sum"),
        ret_refund=("net_line_total_usd", lambda s: s.abs().sum()),
    )

    merged = sales.merge(
        rets,
        on=["year_month", "year_month_sort", "store_name", "store_country", "category", "sub_category", "category_label", "fulfillment_scope"],
        how="outer",
    ).fillna(0.0)

    # Round floats to 2 decimals to keep payload lightweight
    for col in ["net_sales", "gross_margin", "disc_giveaway", "below_cost_loss", "ret_refund"]:
        merged[col] = merged[col].round(2)
    for col in ["sale_lines", "ret_lines", "year_month_sort"]:
        merged[col] = merged[col].astype(int)

    records_json = merged.to_json(orient="records")
    countries = sorted(dim_store["store_country"].unique().tolist())
    categories = sorted(dim_cat["category"].unique().tolist())
    fulfillments = sorted(dim_ful["fulfillment_scope"].unique().tolist())
    months = merged[["year_month", "year_month_sort"]].drop_duplicates().sort_values("year_month_sort")["year_month"].tolist()

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Omnichannel Fashion & Apparel Executive Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  :root {{
    --grey: #7F8C8D;
    --grey-light: #E5E7EB;
    --bg: #F8FAFC;
    --card: #FFFFFF;
    --red: #C0392B;
    --blue: #1F4E78;
    --text: #1A252F;
  }}
  * {{ box-sizing: border-box; font-family: "Segoe UI", system-ui, -apple-system, sans-serif; }}
  body {{ margin: 0; background: var(--bg); color: var(--text); }}
  .page {{ display: grid; grid-template-columns: 240px 1fr; grid-template-rows: auto 1fr; min-height: 100vh; gap: 14px; padding: 14px; }}
  .topbar {{
    grid-column: 1 / -1; background: var(--card); border-radius: 10px; padding: 14px 18px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
  }}
  .title-block h1 {{ margin: 0; font-size: 18px; color: var(--blue); font-weight: 700; }}
  .title-block p {{ margin: 2px 0 0; font-size: 12px; color: var(--grey); }}
  .top-slicers {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
  .slicer-group label {{ display: block; font-size: 10.5px; font-weight: 700; text-transform: uppercase; color: var(--grey); margin-bottom: 3px; }}
  select, button {{
    border: 1px solid var(--grey-light); border-radius: 6px; padding: 6px 10px; font-size: 12.5px;
    background: #FFF; color: var(--text); cursor: pointer;
  }}
  button.reset-btn {{ background: var(--blue); color: #FFF; border: none; font-weight: 600; padding: 7px 14px; margin-top: 14px; }}
  .left-rail {{
    display: flex; flex-direction: column; gap: 12px;
  }}
  .panel {{ background: var(--card); border-radius: 10px; padding: 14px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }}
  .panel h3 {{ margin: 0 0 10px; font-size: 12.5px; text-transform: uppercase; letter-spacing: 0.4px; color: var(--grey); }}
  .pill-list {{ display: flex; flex-direction: column; gap: 6px; }}
  .pill-btn {{
    text-align: left; border: 1px solid var(--grey-light); background: #FFF; border-radius: 6px;
    padding: 7px 10px; font-size: 12.5px; transition: all 0.15s;
  }}
  .pill-btn.active {{ background: var(--blue); color: #FFF; border-color: var(--blue); font-weight: 600; }}
  .roadmap-box {{
    background: #FFF5F5; border-left: 4px solid var(--red); border-radius: 8px; padding: 12px;
    font-size: 11.5px; line-height: 1.45;
  }}
  .roadmap-box strong {{ color: var(--red); display: block; margin-bottom: 5px; font-size: 12px; }}
  .roadmap-box ul {{ margin: 6px 0 0 16px; padding: 0; }}
  .main-content {{ display: flex; flex-direction: column; gap: 14px; }}
  .kpi-strip {{ display: grid; grid-template-columns: repeat(5, minmax(150px, 1fr)); gap: 12px; }}
  .kpi-card {{ background: var(--card); border-radius: 10px; padding: 14px 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); border-top: 3px solid var(--grey); }}
  .kpi-card.blue {{ border-top-color: var(--blue); }}
  .kpi-card.red {{ border-top-color: var(--red); }}
  .kpi-label {{ font-size: 11px; font-weight: 700; text-transform: uppercase; color: var(--grey); }}
  .kpi-value {{ font-size: 22px; font-weight: 700; margin-top: 6px; }}
  .kpi-card.blue .kpi-value {{ color: var(--blue); }}
  .kpi-card.red .kpi-value {{ color: var(--red); }}
  .kpi-card.grey .kpi-value {{ color: #4A5568; }}
  .kpi-sub {{ font-size: 11px; color: var(--grey); margin-top: 3px; }}
  .center-row {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 14px; }}
  .chart-card {{ background: var(--card); border-radius: 10px; padding: 12px 14px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }}
  .chart-title {{ font-size: 13.5px; font-weight: 700; color: var(--text); margin-bottom: 4px; }}
  @media (max-width: 1100px) {{
    .page {{ grid-template-columns: 1fr; }}
    .kpi-strip {{ grid-template-columns: repeat(2, 1fr); }}
    .center-row {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<div class="page">
  <div class="topbar">
    <div class="title-block">
      <h1>Omnichannel Fashion &amp; Apparel — Executive BI Dashboard</h1>
      <p>Star Schema Grain: fact_store_category_monthly (106,817 rows) | Strict 3-Color Z-Pattern Blueprint</p>
    </div>
    <div class="top-slicers">
      <div class="slicer-group">
        <label>Start Month</label>
        <select id="startMonth"></select>
      </div>
      <div class="slicer-group">
        <label>End Month</label>
        <select id="endMonth"></select>
      </div>
      <div class="slicer-group">
        <label>Country</label>
        <select id="countryFilter"><option value="ALL">All Countries</option></select>
      </div>
      <div class="slicer-group">
        <label>Fulfillment</label>
        <select id="fulfillmentFilter"><option value="ALL">All Scopes</option></select>
      </div>
      <button class="reset-btn" onclick="resetFilters()">Reset Slicers</button>
    </div>
  </div>

  <div class="left-rail">
    <div class="panel">
      <h3>Product Category</h3>
      <div class="pill-list" id="categoryPills"></div>
    </div>
    <div class="roadmap-box">
      <strong>Data Telemetry Roadmap (Phase 1 ML = NO)</strong>
      Stripping 5 leakage vectors leaves non-leaky Return ROC-AUC at <b>0.53</b>. Next ERP/WMS feeds required:
      <ul>
        <li><b>Inventory On-Hand</b> per store &times; SKU + vendor lead times</li>
        <li><b>Logistics Telemetry</b>: channel flag, freight cost, delivery SLA</li>
        <li><b>Return Reasons</b> &amp; original sale <code>invoice_id</code> FK</li>
      </ul>
    </div>
  </div>

  <div class="main-content">
    <div class="kpi-strip">
      <div class="kpi-card blue">
        <div class="kpi-label">Net Sales USD</div>
        <div class="kpi-value" id="kpiNetSales">-</div>
        <div class="kpi-sub">Sale transactions only</div>
      </div>
      <div class="kpi-card blue">
        <div class="kpi-label">Gross Margin Pct</div>
        <div class="kpi-value" id="kpiGM">-</div>
        <div class="kpi-sub">Realized sale margin</div>
      </div>
      <div class="kpi-card red">
        <div class="kpi-label">Direct Financial Bleed</div>
        <div class="kpi-value" id="kpiBleed">-</div>
        <div class="kpi-sub" id="kpiBleedSub">Returns + Below-Cost</div>
      </div>
      <div class="kpi-card grey">
        <div class="kpi-label">Discount Giveaway</div>
        <div class="kpi-value" id="kpiDisc">-</div>
        <div class="kpi-sub">Promotional markdowns</div>
      </div>
      <div class="kpi-card red">
        <div class="kpi-label">Return Rate Pct</div>
        <div class="kpi-value" id="kpiRetRate">-</div>
        <div class="kpi-sub">Share of lines returned</div>
      </div>
    </div>

    <div class="center-row">
      <div class="chart-card">
        <div class="chart-title">Pareto (80/20): Sub-Categories Driving Below-Cost Margin Bleed</div>
        <div id="paretoChart" style="height: 310px;"></div>
      </div>
      <div class="chart-card">
        <div class="chart-title">Top 12 Stores by Direct Financial Bleed (USD)</div>
        <div id="storeChart" style="height: 310px;"></div>
      </div>
    </div>

    <div class="chart-card">
      <div class="chart-title">Monthly Revenue, Discount Compression &amp; Direct Financial Bleed Trend (2025-03 = Partial 18 Days)</div>
      <div id="trendChart" style="height: 280px;"></div>
    </div>
  </div>
</div>

<script>
const RAW_DATA = {records_json};
const MONTHS = {json.dumps(months)};
const COUNTRIES = {json.dumps(countries)};
const CATEGORIES = {json.dumps(categories)};
const FULFILLMENTS = {json.dumps(fulfillments)};

let selectedCategory = "ALL";

function fmtUSD(v) {{
  if (Math.abs(v) >= 1e6) return "$" + (v / 1e6).toFixed(2) + "M";
  if (Math.abs(v) >= 1e3) return "$" + (v / 1e3).toFixed(1) + "K";
  return "$" + v.toFixed(0);
}}

function initControls() {{
  const sm = document.getElementById("startMonth");
  const em = document.getElementById("endMonth");
  MONTHS.forEach((m, i) => {{
    sm.add(new Option(m, m, false, i === 0));
    em.add(new Option(m, m, false, i === MONTHS.length - 1));
  }});
  const cf = document.getElementById("countryFilter");
  COUNTRIES.forEach(c => cf.add(new Option(c, c)));
  const ff = document.getElementById("fulfillmentFilter");
  FULFILLMENTS.forEach(f => ff.add(new Option(f, f)));

  const pills = document.getElementById("categoryPills");
  ["ALL", ...CATEGORIES].forEach(cat => {{
    const btn = document.createElement("button");
    btn.className = "pill-btn" + (cat === "ALL" ? " active" : "");
    btn.textContent = cat === "ALL" ? "All Categories" : cat;
    btn.onclick = () => {{
      selectedCategory = cat;
      document.querySelectorAll(".pill-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      renderDashboard();
    }};
    pills.appendChild(btn);
  }});

  [sm, em, cf, ff].forEach(el => el.addEventListener("change", renderDashboard));
}}

function resetFilters() {{
  document.getElementById("startMonth").value = MONTHS[0];
  document.getElementById("endMonth").value = MONTHS[MONTHS.length - 1];
  document.getElementById("countryFilter").value = "ALL";
  document.getElementById("fulfillmentFilter").value = "ALL";
  selectedCategory = "ALL";
  document.querySelectorAll(".pill-btn").forEach((b, idx) => b.classList.toggle("active", idx === 0));
  renderDashboard();
}}

function renderDashboard() {{
  const sMon = document.getElementById("startMonth").value;
  const eMon = document.getElementById("endMonth").value;
  const cty = document.getElementById("countryFilter").value;
  const ful = document.getElementById("fulfillmentFilter").value;

  const rows = RAW_DATA.filter(r =>
    r.year_month >= sMon &&
    r.year_month <= eMon &&
    (cty === "ALL" || r.store_country === cty) &&
    (ful === "ALL" || r.fulfillment_scope === ful) &&
    (selectedCategory === "ALL" || r.category === selectedCategory)
  );

  let netSales = 0, grossMargin = 0, discGive = 0, belowCost = 0, retRefund = 0, saleLines = 0, retLines = 0;
  const byCat = {{}}, byStore = {{}}, byMonth = {{}};

  for (const r of rows) {{
    netSales += r.net_sales;
    grossMargin += r.gross_margin;
    discGive += r.disc_giveaway;
    belowCost += r.below_cost_loss;
    retRefund += r.ret_refund;
    saleLines += r.sale_lines;
    retLines += r.ret_lines;

    if (!byCat[r.category_label]) byCat[r.category_label] = 0;
    byCat[r.category_label] += r.below_cost_loss;

    if (!byStore[r.store_name]) byStore[r.store_name] = {{ bleed: 0, sales: 0 }};
    byStore[r.store_name].bleed += r.below_cost_loss + r.ret_refund;
    byStore[r.store_name].sales += r.net_sales;

    if (!byMonth[r.year_month]) byMonth[r.year_month] = {{ sales: 0, disc: 0, bleed: 0, sort: r.year_month_sort }};
    byMonth[r.year_month].sales += r.net_sales;
    byMonth[r.year_month].disc += r.disc_giveaway;
    byMonth[r.year_month].bleed += r.below_cost_loss + r.ret_refund;
  }}

  const totalBleed = retRefund + belowCost;
  const gmPct = netSales > 0 ? (grossMargin / netSales * 100) : 0;
  const retPct = (saleLines + retLines) > 0 ? (retLines / (saleLines + retLines) * 100) : 0;

  document.getElementById("kpiNetSales").textContent = fmtUSD(netSales);
  document.getElementById("kpiGM").textContent = gmPct.toFixed(2) + "%";
  document.getElementById("kpiBleed").textContent = fmtUSD(totalBleed);
  document.getElementById("kpiBleedSub").textContent = `Returns ${{fmtUSD(retRefund)}} + Below-Cost ${{fmtUSD(belowCost)}}`;
  document.getElementById("kpiDisc").textContent = fmtUSD(discGive);
  document.getElementById("kpiRetRate").textContent = retPct.toFixed(2) + "%";

  // 1. Pareto Chart
  const paretoArr = Object.entries(byCat).map(([k, v]) => ({{ label: k, loss: v }})).sort((a, b) => b.loss - a.loss);
  const totalLossAll = Math.max(paretoArr.reduce((acc, x) => acc + x.loss, 0), 1e-9);
  let cum = 0;
  const top12 = paretoArr.slice(0, 12).map(x => {{
    cum += x.loss;
    return {{ ...x, cumPct: cum / totalLossAll * 100 }};
  }});

  Plotly.newPlot("paretoChart", [
    {{
      x: top12.map(d => d.label.replace(" | ", "<br>")),
      y: top12.map(d => d.loss),
      type: "bar",
      name: "Below-Cost Loss",
      marker: {{ color: top12.map(d => d.cumPct <= 83 ? "#C0392B" : "#7F8C8D") }},
      hovertemplate: "%{{x}}<br>Below-Cost Loss: $%{{y:,.0f}}<extra></extra>"
    }},
    {{
      x: top12.map(d => d.label.replace(" | ", "<br>")),
      y: top12.map(d => d.cumPct),
      type: "scatter",
      mode: "lines+markers",
      yaxis: "y2",
      name: "Cumulative %",
      line: {{ color: "#1F4E78", width: 2.5 }},
      marker: {{ size: 6, color: "#1F4E78" }},
      hovertemplate: "Cumulative: %{{y:.1f}}%<extra></extra>"
    }}
  ], {{
    margin: {{ t: 16, r: 46, l: 52, b: 78 }},
    paper_bgcolor: "white", plot_bgcolor: "white", showlegend: false,
    xaxis: {{ tickfont: {{ size: 9.5 }}, tickangle: -25 }},
    yaxis: {{ title: "Below-Cost Loss ($)", gridcolor: "#E5E7EB", tickprefix: "$" }},
    yaxis2: {{ title: "Cum %", overlaying: "y", side: "right", range: [0, 108], ticksuffix: "%" }},
    shapes: [{{ type: "line", x0: -0.5, x1: 11.5, y0: 80, y1: 80, yref: "y2", line: {{ color: "#C0392B", dash: "dash", width: 1.4 }} }}]
  }}, {{ responsive: true, displayModeBar: false }});

  // 2. Store Bleed Chart
  const topStores = Object.entries(byStore).map(([k, v]) => ({{ store: k.replace("Store ", ""), ...v }}))
    .sort((a, b) => b.bleed - a.bleed).slice(0, 12).reverse();
  Plotly.newPlot("storeChart", [
    {{
      y: topStores.map(d => d.store),
      x: topStores.map(d => d.bleed),
      type: "bar",
      orientation: "h",
      marker: {{ color: "#C0392B" }},
      hovertemplate: "%{{y}}<br>Direct Bleed: $%{{x:,.0f}}<extra></extra>"
    }}
  ], {{
    margin: {{ t: 16, r: 20, l: 105, b: 40 }},
    paper_bgcolor: "white", plot_bgcolor: "white",
    xaxis: {{ title: "Direct Financial Bleed ($)", gridcolor: "#E5E7EB", tickprefix: "$" }},
    yaxis: {{ tickfont: {{ size: 10.5 }} }}
  }}, {{ responsive: true, displayModeBar: false }});

  // 3. Monthly Trend Chart
  const monArr = Object.entries(byMonth).map(([k, v]) => ({{ ym: k, ...v }})).sort((a, b) => a.sort - b.sort);
  Plotly.newPlot("trendChart", [
    {{
      x: monArr.map(d => d.ym), y: monArr.map(d => d.sales),
      type: "bar", name: "Net Sales ($)", marker: {{ color: "#1F4E78" }}
    }},
    {{
      x: monArr.map(d => d.ym), y: monArr.map(d => d.disc),
      type: "bar", name: "Discount Giveaway ($)", marker: {{ color: "#7F8C8D" }}
    }},
    {{
      x: monArr.map(d => d.ym), y: monArr.map(d => d.bleed),
      type: "scatter", mode: "lines+markers", yaxis: "y2", name: "Direct Financial Bleed ($)",
      line: {{ color: "#C0392B", width: 2.5 }}, marker: {{ size: 6, color: "#C0392B" }}
    }}
  ], {{
    barmode: "group",
    margin: {{ t: 18, r: 65, l: 60, b: 50 }},
    paper_bgcolor: "white", plot_bgcolor: "white",
    legend: {{ orientation: "h", y: 1.12, x: 0 }},
    xaxis: {{ tickangle: -35, tickfont: {{ size: 10 }} }},
    yaxis: {{ title: "Sales & Markdowns ($)", gridcolor: "#E5E7EB", tickprefix: "$" }},
    yaxis2: {{ title: "Direct Bleed ($)", overlaying: "y", side: "right", tickprefix: "$" }}
  }}, {{ responsive: true, displayModeBar: false }});
}}

initControls();
renderDashboard();
</script>
</body>
</html>
"""
    return html


DASHBOARD_HTML = build_dashboard_html()


class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = DASHBOARD_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8501), DashboardHandler)
    print("Executive BI Dashboard live at http://0.0.0.0:8501", flush=True)
    server.serve_forever()


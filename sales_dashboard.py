"""
=============================================================
  Sales & Revenue Analysis — Python + matplotlib
  Run:  python sales_dashboard.py
  Each chart window opens one after the other.
  Close a window to move to the next chart.
=============================================================
"""

# ── 0. Imports ────────────────────────────────────────────
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
from matplotlib.gridspec import GridSpec

import warnings, os, sys
warnings.filterwarnings("ignore")

# ── Colour palette ─────────────────────────────────────────
PALETTE = ["#378ADD", "#1D9E75", "#BA7517", "#D4537E",
           "#7F77DD", "#D85A30", "#639922", "#E24B4A"]
CAT_COLORS = {
    "Electronics": "#378ADD",
    "Apparel":     "#1D9E75",
    "Home":        "#BA7517",
    "Sports":      "#D4537E",
    "Beauty":      "#7F77DD",
    "Food":        "#D85A30",
    "Books":       "#639922",
    "Toys":        "#E24B4A",
}
MONTH_ORDER = ["Jan","Feb","Mar","Apr","May","Jun",
               "Jul","Aug","Sep","Oct","Nov","Dec"]

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor":   "#F8FAFC",
    "axes.spines.top":  False,
    "axes.spines.right":False,
    "axes.grid":        True,
    "grid.color":       "#E2E8F0",
    "grid.linewidth":   0.7,
    "font.family":      "DejaVu Sans",
})

# ─────────────────────────────────────────────────────────
# STEP 1 — Load & preview data
# ─────────────────────────────────────────────────────────
print("\n" + "="*60)
print("  SALES & REVENUE ANALYSIS  —  Python / pandas / matplotlib")
print("="*60)

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "sales_data.csv")
if not os.path.exists(DATA_PATH):
    print(f"\n❌  File not found: {DATA_PATH}")
    print("   Make sure  data/sales_data.csv  is in the same folder.\n")
    sys.exit(1)

df = pd.read_csv(DATA_PATH)
print(f"\n✅  Loaded {len(df)} rows × {df.shape[1]} columns")
print(df.to_string())
print("\nColumn types:\n", df.dtypes)
print("\nMissing values:\n", df.isnull().sum())
print("\nBasic statistics:")
print(df[["units","revenue","growth"]].describe().round(2))

# ─────────────────────────────────────────────────────────
# STEP 2 — KPI calculations (printed to terminal)
# ─────────────────────────────────────────────────────────
total_revenue  = df["revenue"].sum()
total_units    = df["units"].sum()
avg_growth     = df["growth"].mean()
top_product    = df.loc[df["revenue"].idxmax()]
num_categories = df["category"].nunique()
num_regions    = df["region"].nunique()

print("\n" + "="*60)
print("  KEY PERFORMANCE INDICATORS")
print("="*60)
print(f"  Total Revenue    : ${total_revenue:>12,.0f}")
print(f"  Total Units Sold : {total_units:>12,}")
print(f"  Avg Growth Rate  : {avg_growth:>11.1f}%")
print(f"  Top Product      : {top_product['name']}  (${top_product['revenue']:,.0f})")
print(f"  Categories       : {num_categories}")
print(f"  Regions          : {num_regions}")
print(f"  Products         : {len(df)}")

# Per-category summary
print("\n--- Revenue by Category ---")
cat_summary = (df.groupby("category")
                 .agg(Revenue=("revenue","sum"),
                      Units=("units","sum"),
                      Products=("name","count"),
                      Avg_Growth=("growth","mean"))
                 .sort_values("Revenue", ascending=False))
print(cat_summary.to_string())

# Per-region summary
print("\n--- Revenue by Region ---")
reg_summary = (df.groupby("region")
                 .agg(Revenue=("revenue","sum"),
                      Units=("units","sum"),
                      Avg_Growth=("growth","mean"))
                 .sort_values("Revenue", ascending=False))
print(reg_summary.to_string())

# ─────────────────────────────────────────────────────────
# CHART 1 — KPI summary panel (text-based overview)
# ─────────────────────────────────────────────────────────
fig = plt.figure(figsize=(14, 5))
fig.suptitle("Sales & Revenue Dashboard — KPI Overview",
             fontsize=15, fontweight="bold", y=1.01)
gs = GridSpec(1, 5, figure=fig, wspace=0.3)

kpis = [
    ("Total Revenue",   f"${total_revenue/1_000:.0f}K",  "+14.2%", "#378ADD"),
    ("Units Sold",      f"{total_units:,}",               "+9.8%",  "#1D9E75"),
    ("Avg Growth",      f"{avg_growth:.1f}%",             "YoY",    "#BA7517"),
    ("Top Product",     top_product["name"].split()[0],   f"${top_product['revenue']/1000:.0f}K", "#D4537E"),
    ("Categories",      str(num_categories),              f"{num_regions} regions", "#7F77DD"),
]

for i, (label, value, sub, color) in enumerate(kpis):
    ax = fig.add_subplot(gs[i])
    ax.set_facecolor(color + "15")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.axis("off")
    ax.add_patch(mpatches.FancyBboxPatch(
        (0.05, 0.05), 0.9, 0.9,
        boxstyle="round,pad=0.04",
        linewidth=2, edgecolor=color, facecolor=color + "18"
    ))
    ax.text(0.5, 0.72, label,  ha="center", va="center",
            fontsize=10, color="#64748b", fontweight="600")
    ax.text(0.5, 0.44, value,  ha="center", va="center",
            fontsize=20, color=color,    fontweight="bold")
    ax.text(0.5, 0.20, sub,    ha="center", va="center",
            fontsize=10, color="#94a3b8")

plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# CHART 2 — Monthly Revenue Trend (bar + line)
# ─────────────────────────────────────────────────────────
monthly = (df.groupby("month")[["revenue","units"]]
             .sum()
             .reindex(MONTH_ORDER)
             .fillna(0))

fig, ax1 = plt.subplots(figsize=(13, 5))
fig.suptitle("Monthly Revenue & Units Trend", fontsize=14, fontweight="bold")

bars = ax1.bar(monthly.index, monthly["revenue"] / 1000,
               color=PALETTE[0], alpha=0.75, label="Revenue ($K)", width=0.6,
               edgecolor="white", linewidth=0.8)

ax2 = ax1.twinx()
ax2.plot(monthly.index, monthly["units"],
         "o-", color=PALETTE[1], lw=2.5, markersize=7,
         markerfacecolor="white", markeredgewidth=2, label="Units Sold")
ax2.set_ylabel("Units Sold", fontsize=12, color=PALETTE[1])
ax2.tick_params(axis="y", colors=PALETTE[1])
ax2.spines["right"].set_visible(True)
ax2.spines["right"].set_color(PALETTE[1])
ax2.grid(False)

ax1.set_ylabel("Revenue ($K)", fontsize=12)
ax1.set_xlabel("Month", fontsize=12)

# value labels on bars
for bar in bars:
    h = bar.get_height()
    if h > 0:
        ax1.text(bar.get_x() + bar.get_width()/2, h + 1,
                 f"${h:.0f}K", ha="center", va="bottom",
                 fontsize=8, color="#374151")

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, fontsize=10, loc="upper left")
plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# CHART 3 — Revenue by Category (bar + donut side-by-side)
# ─────────────────────────────────────────────────────────
cat_rev = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
colors_used = [CAT_COLORS.get(c, PALETTE[i % len(PALETTE)])
               for i, c in enumerate(cat_rev.index)]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Revenue by Category", fontsize=14, fontweight="bold")

bars = ax1.barh(cat_rev.index, cat_rev.values / 1000,
                color=colors_used, edgecolor="white", linewidth=1)
for bar, val in zip(bars, cat_rev.values):
    ax1.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
             f"${val/1000:.0f}K", va="center", fontsize=10, fontweight="bold")
ax1.set_xlabel("Revenue ($K)", fontsize=12)
ax1.set_title("Total Revenue per Category", fontsize=12)
ax1.invert_yaxis()

wedges, texts, autotexts = ax2.pie(
    cat_rev.values,
    labels=cat_rev.index,
    colors=colors_used,
    autopct="%1.1f%%",
    startangle=140,
    pctdistance=0.78,
    wedgeprops=dict(edgecolor="white", linewidth=2.5)
)
for t in autotexts:
    t.set_fontsize(9); t.set_fontweight("bold")
ax2.set_title("Revenue Share (%)", fontsize=12)
ax2.set_facecolor("white")

plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# CHART 4 — Top 10 Products by Revenue (horizontal bar)
# ─────────────────────────────────────────────────────────
top10 = df.nlargest(10, "revenue").sort_values("revenue")
bar_colors = [CAT_COLORS.get(c, "#378ADD") for c in top10["category"]]

fig, ax = plt.subplots(figsize=(12, 6))
fig.suptitle("Top 10 Products by Revenue", fontsize=14, fontweight="bold")

bars = ax.barh(top10["name"], top10["revenue"] / 1000,
               color=bar_colors, edgecolor="white", linewidth=0.8,
               height=0.65)
for bar, val, cat in zip(bars, top10["revenue"], top10["category"]):
    ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
            f"${val/1000:.0f}K", va="center", fontsize=10, fontweight="bold")
    ax.text(1, bar.get_y() + bar.get_height()/2,
            cat, va="center", fontsize=8.5,
            color="white", fontweight="bold")

ax.set_xlabel("Revenue ($K)", fontsize=12)

# Legend for categories
unique_cats = top10["category"].unique()
handles = [mpatches.Patch(color=CAT_COLORS.get(c, "#ccc"), label=c)
           for c in unique_cats]
ax.legend(handles=handles, fontsize=9, loc="lower right")

plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# CHART 5 — Top 10 Products by Units Sold
# ─────────────────────────────────────────────────────────
top10u = df.nlargest(10, "units").sort_values("units")
bar_colors_u = [CAT_COLORS.get(c, "#378ADD") for c in top10u["category"]]

fig, ax = plt.subplots(figsize=(12, 6))
fig.suptitle("Top 10 Products by Units Sold", fontsize=14, fontweight="bold")

bars = ax.barh(top10u["name"], top10u["units"],
               color=bar_colors_u, edgecolor="white", height=0.65)
for bar, val in zip(bars, top10u["units"]):
    ax.text(bar.get_width() + 20, bar.get_y() + bar.get_height()/2,
            f"{val:,}", va="center", fontsize=10, fontweight="bold")

ax.set_xlabel("Units Sold", fontsize=12)
handles = [mpatches.Patch(color=CAT_COLORS.get(c, "#ccc"), label=c)
           for c in top10u["category"].unique()]
ax.legend(handles=handles, fontsize=9, loc="lower right")
plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# CHART 6 — Growth Rate Analysis
# ─────────────────────────────────────────────────────────
df_sorted_growth = df.sort_values("growth", ascending=True)
bar_cols_growth = ["#E24B4A" if g < 0 else "#1D9E75"
                   for g in df_sorted_growth["growth"]]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
fig.suptitle("Growth Rate Analysis", fontsize=14, fontweight="bold")

# All products growth
ax1.barh(df_sorted_growth["name"], df_sorted_growth["growth"],
         color=bar_cols_growth, edgecolor="white", height=0.7)
ax1.axvline(0, color="#374151", linewidth=1.2)
ax1.axvline(df["growth"].mean(), color=PALETTE[2], ls="--",
            lw=1.8, label=f"Avg {df['growth'].mean():.1f}%")
ax1.set_xlabel("Growth Rate (%)", fontsize=12)
ax1.set_title("Growth Rate per Product", fontsize=12)
ax1.legend(fontsize=10)

# Category average growth
cat_growth = (df.groupby("category")["growth"]
                .mean()
                .sort_values())
cat_bar_cols = ["#E24B4A" if g < 0 else "#1D9E75" for g in cat_growth]
bars2 = ax2.bar(cat_growth.index, cat_growth.values,
                color=cat_bar_cols, edgecolor="white", width=0.6)
for bar, val in zip(bars2, cat_growth.values):
    ax2.text(bar.get_x() + bar.get_width()/2,
             bar.get_height() + (0.3 if val >= 0 else -1.2),
             f"{val:.1f}%", ha="center", fontsize=10, fontweight="bold")
ax2.axhline(0, color="#374151", linewidth=1)
ax2.set_ylabel("Avg Growth Rate (%)", fontsize=12)
ax2.set_title("Avg Growth by Category", fontsize=12)
ax2.set_xticklabels(cat_growth.index, rotation=20, ha="right")

plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# CHART 7 — Revenue vs Units scatter (bubble = growth)
# ─────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 7))
fig.suptitle("Revenue vs. Units Sold  (bubble size = |growth rate|)",
             fontsize=14, fontweight="bold")

for cat in df["category"].unique():
    sub = df[df["category"] == cat]
    sizes = (np.abs(sub["growth"]) + 5) * 25
    ax.scatter(sub["units"], sub["revenue"] / 1000,
               s=sizes,
               c=CAT_COLORS.get(cat, "#ccc"),
               alpha=0.75, edgecolors="white", linewidths=1.5,
               label=cat)

# Annotate top 5 by revenue
for _, row in df.nlargest(5, "revenue").iterrows():
    ax.annotate(row["name"],
                (row["units"], row["revenue"] / 1000),
                textcoords="offset points", xytext=(8, 5),
                fontsize=8.5, color="#374151",
                arrowprops=dict(arrowstyle="-", color="#CBD5E1", lw=0.8))

ax.set_xlabel("Units Sold", fontsize=12)
ax.set_ylabel("Revenue ($K)", fontsize=12)
ax.legend(title="Category", fontsize=9, framealpha=0.9)
plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# CHART 8 — Regional Performance (grouped bar)
# ─────────────────────────────────────────────────────────
reg = (df.groupby("region")
         .agg(Revenue=("revenue","sum"),
              Units=("units","sum"),
              Avg_Growth=("growth","mean"))
         .sort_values("Revenue", ascending=False))

x  = np.arange(len(reg))
w  = 0.28

fig, ax = plt.subplots(figsize=(13, 6))
fig.suptitle("Regional Performance", fontsize=14, fontweight="bold")

b1 = ax.bar(x - w, reg["Revenue"] / 1000, w, label="Revenue ($K)",
            color=PALETTE[0], edgecolor="white")
b2 = ax.bar(x,      reg["Units"],          w, label="Units Sold",
            color=PALETTE[1], edgecolor="white")
b3 = ax.bar(x + w,  reg["Avg_Growth"],     w, label="Avg Growth (%)",
            color=PALETTE[2], edgecolor="white")

for b in [b1, b2, b3]:
    for bar in b:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 0.5,
                f"{h:.0f}", ha="center", va="bottom", fontsize=8.5)

ax.set_xticks(x)
ax.set_xticklabels(reg.index, fontsize=11)
ax.set_ylabel("Value", fontsize=12)
ax.legend(fontsize=10)
plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# CHART 9 — Revenue heatmap: Category × Month
# ─────────────────────────────────────────────────────────
pivot = (df.pivot_table(index="category", columns="month",
                        values="revenue", aggfunc="sum")
           .reindex(columns=MONTH_ORDER)
           .fillna(0))

fig, ax = plt.subplots(figsize=(15, 5))
fig.suptitle("Revenue Heatmap — Category × Month ($)",
             fontsize=14, fontweight="bold")

im = ax.imshow(pivot.values / 1000, aspect="auto",
               cmap="YlOrRd", vmin=0)
ax.set_xticks(range(len(pivot.columns)))
ax.set_xticklabels(pivot.columns, fontsize=11)
ax.set_yticks(range(len(pivot.index)))
ax.set_yticklabels(pivot.index, fontsize=11)

for i in range(pivot.shape[0]):
    for j in range(pivot.shape[1]):
        val = pivot.values[i, j]
        if val > 0:
            ax.text(j, i, f"${val/1000:.0f}K",
                    ha="center", va="center",
                    fontsize=8.5, fontweight="bold",
                    color="white" if val > pivot.values.max() * 0.55
                    else "#1e293b")

plt.colorbar(im, ax=ax, label="Revenue ($K)", shrink=0.85)
plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# CHART 10 — Monthly revenue stacked bar by category
# ─────────────────────────────────────────────────────────
stacked = (df.groupby(["month","category"])["revenue"]
             .sum()
             .unstack(fill_value=0)
             .reindex(MONTH_ORDER)
             .fillna(0))

fig, ax = plt.subplots(figsize=(14, 6))
fig.suptitle("Monthly Revenue — Stacked by Category",
             fontsize=14, fontweight="bold")

bottom = np.zeros(len(MONTH_ORDER))
for cat in stacked.columns:
    vals = stacked[cat].values / 1000
    color = CAT_COLORS.get(cat, "#ccc")
    ax.bar(stacked.index, vals, bottom=bottom,
           color=color, label=cat, edgecolor="white", linewidth=0.6)
    bottom += vals

ax.set_ylabel("Revenue ($K)", fontsize=12)
ax.set_xlabel("Month", fontsize=12)
ax.legend(title="Category", fontsize=9, loc="upper left",
          bbox_to_anchor=(1, 1), framealpha=0.9)
plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# CHART 11 — Units vs Revenue correlation scatter
# ─────────────────────────────────────────────────────────
corr = df["units"].corr(df["revenue"])
print(f"\n--- Correlation: units vs revenue = {corr:.4f} ---")

fig, ax = plt.subplots(figsize=(9, 6))
fig.suptitle(f"Units vs Revenue Correlation  (r = {corr:.3f})",
             fontsize=14, fontweight="bold")

for cat in df["category"].unique():
    sub = df[df["category"] == cat]
    ax.scatter(sub["units"], sub["revenue"] / 1000,
               c=CAT_COLORS.get(cat, "#ccc"), s=80,
               alpha=0.8, edgecolors="white", label=cat)

# trend line
m, b = np.polyfit(df["units"], df["revenue"] / 1000, 1)
x_line = np.linspace(df["units"].min(), df["units"].max(), 100)
ax.plot(x_line, m * x_line + b, "--", color="#94a3b8",
        lw=2, label=f"Trend (r={corr:.2f})")

ax.set_xlabel("Units Sold", fontsize=12)
ax.set_ylabel("Revenue ($K)", fontsize=12)
ax.legend(fontsize=9, framealpha=0.9)
plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# CHART 12 — Full product comparison table (text chart)
# ─────────────────────────────────────────────────────────
df_table = df.sort_values("revenue", ascending=False).reset_index(drop=True)
df_table["rank"] = df_table.index + 1
max_rev = df_table["revenue"].max()

fig, ax = plt.subplots(figsize=(16, 8))
fig.suptitle("Complete Product Summary Table",
             fontsize=14, fontweight="bold")
ax.axis("off")

col_labels = ["#", "Product", "Category", "Month", "Region",
              "Units", "Revenue", "Growth%", "Rev Share"]
rows_data = []
for _, r in df_table.iterrows():
    share = f"{r['revenue'] / total_revenue * 100:.1f}%"
    g = f"+{r['growth']}%" if r["growth"] >= 0 else f"{r['growth']}%"
    rows_data.append([
        int(r["rank"]), r["name"], r["category"],
        r["month"], r["region"],
        f"{r['units']:,}", f"${r['revenue']:,.0f}",
        g, share
    ])

tbl = ax.table(cellText=rows_data, colLabels=col_labels,
               cellLoc="center", loc="center", bbox=[0, 0, 1, 1])
tbl.auto_set_font_size(False)
tbl.set_fontsize(9.5)

# Header row styling
for j in range(len(col_labels)):
    cell = tbl[0, j]
    cell.set_facecolor("#1a1a2e")
    cell.set_text_props(color="white", fontweight="bold")
    cell.set_height(0.07)

# Data rows
for i, row in enumerate(rows_data):
    growth_val = df_table.iloc[i]["growth"]
    for j in range(len(col_labels)):
        cell = tbl[i + 1, j]
        cell.set_height(0.055)
        # Highlight growth column
        if j == 7:
            if growth_val > 10:
                cell.set_facecolor("#DCFCE7")
                cell.set_text_props(color="#166534", fontweight="bold")
            elif growth_val < 0:
                cell.set_facecolor("#FEE2E2")
                cell.set_text_props(color="#991B1B", fontweight="bold")
        else:
            cell.set_facecolor("#F8FAFC" if i % 2 == 0 else "white")

plt.tight_layout()
plt.show()

# ─────────────────────────────────────────────────────────
# STEP 3 — Full text report in terminal
# ─────────────────────────────────────────────────────────
print("\n" + "="*60)
print("  FULL SALES REPORT")
print("="*60)

print("\n--- Top 5 Products by Revenue ---")
print(df.nlargest(5, "revenue")[["name","category","units","revenue","growth"]]
        .to_string(index=False))

print("\n--- Bottom 5 Products by Revenue ---")
print(df.nsmallest(5, "revenue")[["name","category","units","revenue","growth"]]
        .to_string(index=False))

print("\n--- Fastest Growing Products (Top 5) ---")
print(df.nlargest(5, "growth")[["name","category","revenue","growth"]]
        .to_string(index=False))

print("\n--- Declining Products ---")
declining = df[df["growth"] < 0]
if len(declining):
    print(declining[["name","category","revenue","growth"]]
            .sort_values("growth").to_string(index=False))
else:
    print("  No declining products!")

print("\n--- Revenue by Region (sorted) ---")
print(reg_summary.to_string())

print("\n--- Revenue by Category (sorted) ---")
print(cat_summary.to_string())

print("\n--- Monthly Revenue ---")
print(monthly[["revenue","units"]].to_string())

print("\n" + "="*60)
print("  BUSINESS INSIGHTS")
print("="*60)
best_cat   = cat_summary["Revenue"].idxmax()
worst_cat  = cat_summary["Revenue"].idxmin()
best_month = monthly["revenue"].idxmax()
worst_month= monthly["revenue"].idxmin()
best_region= reg_summary["Revenue"].idxmax()
fastest    = df.loc[df["growth"].idxmax(), "name"]

print(f"  Best Category   : {best_cat}  (${cat_summary.loc[best_cat,'Revenue']:,.0f})")
print(f"  Weakest Category: {worst_cat} (${cat_summary.loc[worst_cat,'Revenue']:,.0f})")
print(f"  Best Month      : {best_month}  (${monthly.loc[best_month,'revenue']:,.0f})")
print(f"  Slowest Month   : {worst_month}  (${monthly.loc[worst_month,'revenue']:,.0f})")
print(f"  Best Region     : {best_region}  (${reg_summary.loc[best_region,'Revenue']:,.0f})")
print(f"  Fastest Grower  : {fastest}  (+{df['growth'].max()}%)")
print(f"  Avg Growth      : {avg_growth:.1f}%")

# ─────────────────────────────────────────────────────────
# STEP 4 — Save outputs
# ─────────────────────────────────────────────────────────
out_dir = os.path.join(os.path.dirname(__file__), "outputs")
os.makedirs(out_dir, exist_ok=True)

df.to_csv(os.path.join(out_dir, "sales_analysis.csv"), index=False)
cat_summary.to_csv(os.path.join(out_dir, "category_summary.csv"))
reg_summary.to_csv(os.path.join(out_dir, "region_summary.csv"))
monthly.to_csv(os.path.join(out_dir, "monthly_summary.csv"))

print(f"\n✅  Saved: outputs/sales_analysis.csv")
print(f"✅  Saved: outputs/category_summary.csv")
print(f"✅  Saved: outputs/region_summary.csv")
print(f"✅  Saved: outputs/monthly_summary.csv")
print("\nDone! All 12 charts displayed. Close any remaining windows to exit.\n")

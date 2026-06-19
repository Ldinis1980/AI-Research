"""
Stack Overflow Developer Survey — descriptive analysis and regressions
Produces: paper/figures/fig1_satisfaction_by_ai_use.pdf
          paper/figures/fig2_years_experience.pdf
          data/results_table.csv
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV  = os.path.join(BASE, "data", "results.csv")
FIG  = os.path.join(BASE, "paper", "figures")
os.makedirs(FIG, exist_ok=True)

# ── 1. load ──────────────────────────────────────────────────────────────────
df_raw = pd.read_csv(CSV, low_memory=False)
print(f"Raw data: {len(df_raw):,} rows × {len(df_raw.columns)} columns")

for col in ["AISelect", "JobSat", "YearsCode", "WorkExp", "DevType"]:
    print(f"  {col}: {'YES' if col in df_raw.columns else 'MISSING'}")

# ── 2. analysis frame ─────────────────────────────────────────────────────────
ai_order = [
    "No, and I don't plan to",
    "No, but I plan to soon",
    "Yes, I use AI tools monthly or infrequently",
    "Yes, I use AI tools weekly",
    "Yes, I use AI tools daily",
]
COLS = ["AISelect", "JobSat", "WorkExp", "YearsCode", "DevType"]
df = df_raw[COLS].dropna(subset=["AISelect", "JobSat", "WorkExp"])
df = df[df["AISelect"].isin(ai_order)].copy()
df["AIUse"] = pd.Categorical(df["AISelect"], categories=ai_order, ordered=True)
df["AIUse_num"] = df["AIUse"].cat.codes  # 0–4

# Primary role (first entry in semicolon-separated field)
df["DevType_primary"] = df["DevType"].str.split(";").str[0].str.strip()
df["DevType_primary"] = df["DevType_primary"].fillna("Unknown")

print(f"\nAnalysis frame: {len(df):,} rows")

# ── 3. satisfaction by AI-use ─────────────────────────────────────────────────
sat_stats = (
    df.groupby("AIUse", observed=True)["JobSat"]
    .agg(n="count", mean="mean", median="median")
    .reset_index()
)
print("\n=== Satisfaction by AI-use category ===")
print(sat_stats.to_string(index=False))

# ── 4. regressions ────────────────────────────────────────────────────────────
# Model 1: baseline
m1 = smf.ols("JobSat ~ AIUse_num + WorkExp", data=df).fit()

# Model 2: add DevType fixed effects (C() notation)
m2 = smf.ols("JobSat ~ AIUse_num + WorkExp + C(DevType_primary)", data=df).fit()

# Model 3: robustness — restrict to respondents with >5 years experience
df_senior = df[df["WorkExp"] > 5].copy()
m3 = smf.ols("JobSat ~ AIUse_num + WorkExp", data=df_senior).fit()

print("\n=== Model 1: baseline OLS ===")
print(f"  AIUse_num  coef={m1.params['AIUse_num']:.4f}  SE={m1.bse['AIUse_num']:.4f}  p={m1.pvalues['AIUse_num']:.4f}")
print(f"  WorkExp    coef={m1.params['WorkExp']:.4f}  SE={m1.bse['WorkExp']:.4f}  p={m1.pvalues['WorkExp']:.4f}")
print(f"  R²={m1.rsquared:.4f}  N={int(m1.nobs):,}")

print("\n=== Model 2: with DevType fixed effects ===")
print(f"  AIUse_num  coef={m2.params['AIUse_num']:.4f}  SE={m2.bse['AIUse_num']:.4f}  p={m2.pvalues['AIUse_num']:.4f}")
print(f"  WorkExp    coef={m2.params['WorkExp']:.4f}  SE={m2.bse['WorkExp']:.4f}  p={m2.pvalues['WorkExp']:.4f}")
print(f"  R²={m2.rsquared:.4f}  N={int(m2.nobs):,}")

print("\n=== Model 3: robustness (WorkExp > 5 years) ===")
print(f"  AIUse_num  coef={m3.params['AIUse_num']:.4f}  SE={m3.bse['AIUse_num']:.4f}  p={m3.pvalues['AIUse_num']:.4f}")
print(f"  WorkExp    coef={m3.params['WorkExp']:.4f}  SE={m3.bse['WorkExp']:.4f}  p={m3.pvalues['WorkExp']:.4f}")
print(f"  R²={m3.rsquared:.4f}  N={int(m3.nobs):,}")

# ── 5. save results table ─────────────────────────────────────────────────────
records = []
for label, model, note in [
    ("Baseline OLS", m1, "AIUse_num + WorkExp"),
    ("With DevType FE", m2, "AIUse_num + WorkExp + DevType FE"),
    ("Senior only (>5 yrs)", m3, "AIUse_num + WorkExp, WorkExp>5"),
]:
    records.append({
        "model": label,
        "specification": note,
        "n": int(model.nobs),
        "coef_AIUse": round(model.params["AIUse_num"], 4),
        "se_AIUse": round(model.bse["AIUse_num"], 4),
        "pval_AIUse": round(model.pvalues["AIUse_num"], 4),
        "coef_WorkExp": round(model.params["WorkExp"], 4),
        "se_WorkExp": round(model.bse["WorkExp"], 4),
        "pval_WorkExp": round(model.pvalues["WorkExp"], 4),
        "r2": round(model.rsquared, 4),
    })

sat_records = sat_stats.copy()
sat_records.columns = ["ai_use_category", "n", "mean_jobsat", "median_jobsat"]

results_path = os.path.join(BASE, "data", "results_table.csv")
pd.DataFrame(records).to_csv(results_path, index=False)
print(f"\nSaved results_table.csv to {results_path}")

# ── 6. additional descriptives ────────────────────────────────────────────────
print("\n=== Additional descriptives ===")
print(f"JobSat  mean={df['JobSat'].mean():.2f}  median={df['JobSat'].median():.1f}  sd={df['JobSat'].std():.2f}")
print(f"WorkExp mean={df['WorkExp'].mean():.1f}  median={df['WorkExp'].median():.1f}  sd={df['WorkExp'].std():.1f} years")

top_roles = df_raw["DevType"].dropna().str.split(";").explode().str.strip().value_counts().head(8)
print("\nTop developer roles (full raw sample):")
print(top_roles.to_string())

# ── 7. Figure 1 ───────────────────────────────────────────────────────────────
short_labels = ["No, don't\nplan to", "No, but\nplan to", "Monthly /\ninfrequent", "Weekly", "Daily"]
se_vals = df.groupby("AIUse", observed=True)["JobSat"].sem().values

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(
    short_labels,
    sat_stats["mean"],
    color=["#d62728", "#ff7f0e", "#bcbd22", "#17becf", "#1f77b4"],
    edgecolor="white",
    width=0.6,
)
ax.errorbar(range(len(short_labels)), sat_stats["mean"], yerr=se_vals * 1.96,
            fmt="none", color="black", capsize=4, linewidth=1.2)
ax.set_ylim(0, 10)
ax.set_ylabel("Mean job satisfaction (0–10)", fontsize=11)
ax.set_xlabel("AI tool use frequency", fontsize=11)
ax.set_title("Job Satisfaction by AI Tool Use\n(Stack Overflow Developer Survey 2025)", fontsize=12)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
for bar, n in zip(bars, sat_stats["n"]):
    ax.text(bar.get_x() + bar.get_width() / 2, 0.3, f"n={n:,}",
            ha="center", va="bottom", fontsize=7.5, color="white", rotation=90)
plt.tight_layout()
fig.savefig(os.path.join(FIG, "fig1_satisfaction_by_ai_use.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(FIG, "fig1_satisfaction_by_ai_use.png"), bbox_inches="tight", dpi=150)
plt.close()
print("\nSaved fig1_satisfaction_by_ai_use.pdf/.png")

# ── 8. Figure 2 ───────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
we = df["WorkExp"].dropna()
ax.hist(we, bins=range(0, int(we.max()) + 2, 1), color="#1f77b4", edgecolor="white", alpha=0.85)
ax.axvline(we.median(), color="#d62728", linewidth=1.5, linestyle="--",
           label=f"Median = {we.median():.0f} yrs")
ax.axvline(we.mean(), color="#ff7f0e", linewidth=1.5, linestyle=":",
           label=f"Mean = {we.mean():.1f} yrs")
ax.set_xlabel("Years of professional work experience", fontsize=11)
ax.set_ylabel("Number of respondents", fontsize=11)
ax.set_title(f"Distribution of Professional Work Experience\n(analysis frame, n={len(df):,})", fontsize=12)
ax.legend(fontsize=10)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
fig.savefig(os.path.join(FIG, "fig2_years_experience.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(FIG, "fig2_years_experience.png"), bbox_inches="tight", dpi=150)
plt.close()
print("Saved fig2_years_experience.pdf/.png")

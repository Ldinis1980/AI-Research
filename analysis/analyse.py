"""
Stack Overflow Developer Survey — descriptive analysis
Produces: paper/figures/fig1_satisfaction_by_ai_use.pdf
          paper/figures/fig2_years_experience.pdf
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
import os

# ── paths ──────────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV  = os.path.join(BASE, "data", "results.csv")
FIG  = os.path.join(BASE, "paper", "figures")
os.makedirs(FIG, exist_ok=True)

# ── 1. load ─────────────────────────────────────────────────────────────────
df_raw = pd.read_csv(CSV, low_memory=False)
print(f"Raw data: {len(df_raw):,} rows × {len(df_raw.columns)} columns")
print()
print("Key columns present:")
for col in ["AISelect", "JobSat", "YearsCode", "WorkExp", "DevType"]:
    present = col in df_raw.columns
    print(f"  {col}: {'YES' if present else 'MISSING'}")
print()

# note: survey has no YearsCodePro; WorkExp = professional work experience (years)
# ── 2. analysis frame ───────────────────────────────────────────────────────
COLS = ["AISelect", "JobSat", "WorkExp", "YearsCode", "DevType"]
df = df_raw[COLS].dropna(subset=["AISelect", "JobSat", "WorkExp"])
print(f"Analysis frame (AISelect + JobSat + WorkExp non-missing): {len(df):,} rows")
print()

# ── 3. ordered AI-use variable ──────────────────────────────────────────────
ai_order = [
    "No, and I don't plan to",
    "No, but I plan to soon",
    "Yes, I use AI tools monthly or infrequently",
    "Yes, I use AI tools weekly",
    "Yes, I use AI tools daily",
]
# keep only recognised categories
df = df[df["AISelect"].isin(ai_order)].copy()
df["AIUse"] = pd.Categorical(df["AISelect"], categories=ai_order, ordered=True)
df["AIUse_num"] = df["AIUse"].cat.codes   # 0–4

print(f"After filtering to known AISelect values: {len(df):,} rows")
print()

# ── 4. mean & median satisfaction by AI-use ─────────────────────────────────
sat_stats = (
    df.groupby("AIUse", observed=True)["JobSat"]
    .agg(n="count", mean="mean", median="median")
    .reset_index()
)
print("=== Satisfaction by AI-use category ===")
print(sat_stats.to_string(index=False))
print()

# ── 5. OLS: JobSat ~ AIUse_num + WorkExp ────────────────────────────────────
model = smf.ols("JobSat ~ AIUse_num + WorkExp", data=df).fit()
coef  = model.params["AIUse_num"]
se    = model.bse["AIUse_num"]
pval  = model.pvalues["AIUse_num"]
r2    = model.rsquared
print("=== OLS: JobSat ~ AIUse_num + WorkExp ===")
print(f"  AIUse_num  coef={coef:.4f}  SE={se:.4f}  p={pval:.4f}")
print(f"  WorkExp    coef={model.params['WorkExp']:.4f}  SE={model.bse['WorkExp']:.4f}  p={model.pvalues['WorkExp']:.4f}")
print(f"  R²={r2:.4f}  N={int(model.nobs):,}")
print()

# ── 6. additional descriptives ───────────────────────────────────────────────
print("=== Additional descriptives ===")
print(f"JobSat  mean={df['JobSat'].mean():.2f}  median={df['JobSat'].median():.1f}  sd={df['JobSat'].std():.2f}  range=[{df['JobSat'].min():.0f}, {df['JobSat'].max():.0f}]")
print(f"WorkExp mean={df['WorkExp'].mean():.1f}  median={df['WorkExp'].median():.1f}  sd={df['WorkExp'].std():.1f} years")

print()
print("AISelect distribution in analysis frame:")
print(df["AISelect"].value_counts().to_string())

top_roles = df_raw["DevType"].dropna().str.split(";").explode().str.strip().value_counts().head(8)
print()
print("Top developer roles (full raw sample, multi-select exploded):")
print(top_roles.to_string())

# share who use AI daily among each DevType (top 5 roles)
print()
top5 = top_roles.head(5).index.tolist()
df_roles = df_raw[["DevType","AISelect"]].dropna()
df_roles = df_roles[df_roles["AISelect"].isin(ai_order)].copy()
df_roles["DevType_primary"] = df_roles["DevType"].str.split(";").str[0].str.strip()
df_roles_top = df_roles[df_roles["DevType_primary"].isin(top5)]
daily_by_role = (
    df_roles_top.groupby("DevType_primary")["AISelect"]
    .apply(lambda s: (s == "Yes, I use AI tools daily").mean())
    .sort_values(ascending=False)
)
print("Share using AI daily by primary role (top 5 roles):")
print(daily_by_role.round(3).to_string())

# ── 7. Figure 1: mean satisfaction by AI-use (bar chart) ────────────────────
short_labels = [
    "No, don't\nplan to",
    "No, but\nplan to",
    "Monthly /\ninfrequent",
    "Weekly",
    "Daily",
]
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(
    short_labels,
    sat_stats["mean"],
    color=["#d62728", "#ff7f0e", "#bcbd22", "#17becf", "#1f77b4"],
    edgecolor="white",
    width=0.6,
)
# error bars: ±1 SD / sqrt(n)
se_vals = df.groupby("AIUse", observed=True)["JobSat"].sem().values
ax.errorbar(
    x=range(len(short_labels)),
    y=sat_stats["mean"],
    yerr=se_vals * 1.96,
    fmt="none",
    color="black",
    capsize=4,
    linewidth=1.2,
)
ax.set_ylim(0, 10)
ax.set_ylabel("Mean job satisfaction (0–10)", fontsize=11)
ax.set_xlabel("AI tool use frequency", fontsize=11)
ax.set_title("Job Satisfaction by AI Tool Use\n(Stack Overflow Developer Survey)", fontsize=12)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
for bar, n in zip(bars, sat_stats["n"]):
    ax.text(bar.get_x() + bar.get_width() / 2, 0.3, f"n={n:,}",
            ha="center", va="bottom", fontsize=7.5, color="white", rotation=90)
plt.tight_layout()
fig.savefig(os.path.join(FIG, "fig1_satisfaction_by_ai_use.pdf"), bbox_inches="tight")
plt.close()
print()
print("Saved fig1_satisfaction_by_ai_use.pdf")

# ── 8. Figure 2: distribution of years of professional experience ────────────
fig, ax = plt.subplots(figsize=(8, 5))
we = df["WorkExp"].dropna()
bins = range(0, int(we.max()) + 2, 1)
ax.hist(we, bins=bins, color="#1f77b4", edgecolor="white", alpha=0.85)
ax.axvline(we.median(), color="#d62728", linewidth=1.5, linestyle="--",
           label=f"Median = {we.median():.0f} yrs")
ax.axvline(we.mean(), color="#ff7f0e", linewidth=1.5, linestyle=":",
           label=f"Mean = {we.mean():.1f} yrs")
ax.set_xlabel("Years of professional work experience", fontsize=11)
ax.set_ylabel("Number of respondents", fontsize=11)
ax.set_title("Distribution of Professional Work Experience\n(analysis frame, n={:,})".format(len(df)), fontsize=12)
ax.legend(fontsize=10)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
fig.savefig(os.path.join(FIG, "fig2_years_experience.pdf"), bbox_inches="tight")
plt.close()
print("Saved fig2_years_experience.pdf")

print()
print("=== Figure paths ===")
for f in ["fig1_satisfaction_by_ai_use.pdf", "fig2_years_experience.pdf"]:
    path = os.path.join(FIG, f)
    print(f"  {path}  exists={os.path.exists(path)}")

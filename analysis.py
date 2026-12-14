"""Reproducible analysis for the IBM HR Analytics Employee Attrition dataset."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
OUT = ROOT / "outputs"
CHARTS = ROOT / "powerbi" / "assets"
OUT.mkdir(exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)
(ROOT / "sql").mkdir(exist_ok=True)

THEME = {"bg": "#0b1220", "panel": "#111c2f", "grid": "#26354b", "text": "#edf3fb", "muted": "#9aabc0", "teal": "#48d6c6", "coral": "#ff7e79", "blue": "#7aa7ff", "gold": "#f4c76b"}
plt.rcParams.update({"figure.facecolor": THEME["bg"], "axes.facecolor": THEME["panel"], "axes.edgecolor": THEME["grid"], "axes.labelcolor": THEME["muted"], "xtick.color": THEME["muted"], "ytick.color": THEME["muted"], "text.color": THEME["text"], "font.family": "DejaVu Sans", "font.size": 10, "axes.titleweight": "bold", "savefig.facecolor": THEME["bg"]})

def save_chart(fig, filename):
    fig.tight_layout(pad=1.8)
    fig.savefig(CHARTS / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)

def main():
    raw = pd.read_csv(DATA)
    df = raw.copy()
    df.columns = [c.strip() for c in df.columns]
    df["Attrition"] = df["Attrition"].astype(str).str.strip().str.title()
    df["Department"] = df["Department"].astype(str).str.strip()
    df["Gender"] = df["Gender"].astype(str).str.strip().str.title()
    df["MonthlyIncome"] = pd.to_numeric(df["MonthlyIncome"], errors="coerce")
    df["YearsAtCompany"] = pd.to_numeric(df["YearsAtCompany"], errors="coerce")
    df["TenureMissing"] = df["YearsAtCompany"].isna()
    # Never infer tenure from other tenure fields: unknown tenure stays unknown and is excluded from tenure rates.
    df["TenureBand"] = pd.cut(df["YearsAtCompany"], [-np.inf, 1, 3, 5, 10, np.inf], labels=["0–1 years", "2–3 years", "4–5 years", "6–10 years", "11+ years"], right=True)
    df["TenureOrder"] = df["TenureBand"].cat.codes.replace(-1, np.nan) + 1
    # Preserve every observed salary; use IQR only as a diagnostic flag, not a deletion/winsorization rule.
    q1, q3 = df["MonthlyIncome"].quantile([.25, .75])
    iqr = q3 - q1
    df["SalaryOutlier"] = (df["MonthlyIncome"] < q1 - 1.5 * iqr) | (df["MonthlyIncome"] > q3 + 1.5 * iqr)
    df["SalaryBand"] = pd.cut(df["MonthlyIncome"], [-np.inf, 5000, 10000, np.inf], labels=["Under 5k", "5k–9,999", "10k+"], right=False)
    df["SalaryOrder"] = df["SalaryBand"].cat.codes.replace(-1, np.nan) + 1
    df["AttritionFlag"] = df["Attrition"].map({"Yes": 1, "No": 0}).astype("int8")
    # Source has one row per employee; assert grain before calculating denominator-based rates.
    assert df["EmployeeNumber"].is_unique, "EmployeeNumber must be unique"
    assert set(df["Attrition"].dropna().unique()) <= {"Yes", "No"}

    data_quality = pd.DataFrame({"column": df.columns, "missing_count": df.isna().sum().values, "missing_pct": (df.isna().mean().values * 100).round(2)})
    data_quality.to_csv(OUT / "data_quality.csv", index=False)
    cleaned = df.drop(columns=["AttritionFlag", "TenureMissing", "SalaryOutlier"])
    cleaned.to_csv(OUT / "employee_attrition_clean.csv", index=False)
    df.to_csv(ROOT / "powerbi" / "employee_attrition.csv", index=False)
    df[["EmployeeNumber", "Attrition", "Department", "Gender", "MonthlyIncome", "YearsAtCompany", "SalaryBand", "TenureBand"]].to_csv(ROOT / "sql" / "employee_attrition_load.csv", index=False)

    def summary(group):
        return group.agg(employees=("EmployeeNumber", "count"), leavers=("AttritionFlag", "sum"), avg_monthly_income=("MonthlyIncome", "mean")).assign(attrition_rate=lambda x: x.leavers / x.employees)
    overall = pd.DataFrame([{"employees": len(df), "leavers": int(df.AttritionFlag.sum()), "attrition_rate": float(df.AttritionFlag.mean()), "missing_tenure": int(df.TenureMissing.sum()), "salary_iqr_outliers": int(df.SalaryOutlier.sum()), "salary_iqr_low": float(q1 - 1.5 * iqr), "salary_iqr_high": float(q3 + 1.5 * iqr)}])
    overall.to_csv(OUT / "overall_summary.csv", index=False)
    summary(df.groupby("Department", observed=True)).reset_index().to_csv(OUT / "attrition_by_department.csv", index=False)
    summary(df.groupby("TenureBand", observed=False)).reset_index().to_csv(OUT / "attrition_by_tenure.csv", index=False)
    summary(df.groupby("SalaryBand", observed=False)).reset_index().to_csv(OUT / "attrition_by_salary_band.csv", index=False)
    summary(df.groupby("Gender", observed=True)).reset_index().to_csv(OUT / "attrition_by_gender.csv", index=False)

    # Independent manual denominator check via raw Boolean counts and Python integer division.
    manual = []
    for dept, g in df.groupby("Department", observed=True):
        n = int(len(g)); leavers = int((g["Attrition"] == "Yes").sum())
        manual.append({"Department": dept, "employees": n, "leavers": leavers, "manual_rate": leavers / n})
    pd.DataFrame(manual).to_csv(OUT / "manual_rate_verification.csv", index=False)
    assert sum(x["employees"] for x in manual) == len(df)
    assert sum(x["leavers"] for x in manual) == int((df.Attrition == "Yes").sum())
    assert abs(sum(x["manual_rate"] * x["employees"] for x in manual) / len(df) - df.AttritionFlag.mean()) < 1e-12

    dept = summary(df.groupby("Department", observed=True)).sort_values("attrition_rate")
    fig, ax = plt.subplots(figsize=(8.4, 4.6)); bars=ax.barh(dept.index, dept.attrition_rate*100, color=[THEME["blue"], THEME["teal"], THEME["coral"]][:len(dept)], height=.52)
    for b,n,l in zip(bars, dept.employees, dept.leavers): ax.text(b.get_width()+.35,b.get_y()+b.get_height()/2,f"{b.get_width():.1f}%   {l}/{n}",va="center",color=THEME["text"],fontsize=9)
    ax.set_title("Attrition differs across departments",loc="left",pad=15,fontsize=14); ax.set_xlabel("Attrition rate (%)"); ax.set_xlim(0,max(dept.attrition_rate*100)*1.28); ax.grid(axis="x",color=THEME["grid"],alpha=.6); ax.set_axisbelow(True); sns.despine(ax=ax,left=True,bottom=True); save_chart(fig,"department_attrition.png")

    tenure=summary(df.groupby("TenureBand",observed=False)); fig,ax=plt.subplots(figsize=(8.4,4.6)); colors=[THEME["coral"] if x==tenure.attrition_rate.max() else THEME["teal"] for x in tenure.attrition_rate]; bars=ax.bar(tenure.index.astype(str),tenure.attrition_rate*100,color=colors,width=.58)
    for b,n,l in zip(bars,tenure.employees,tenure.leavers): ax.text(b.get_x()+b.get_width()/2,b.get_height()+.4,f"{l}/{n}",ha="center",color=THEME["muted"],fontsize=9)
    ax.set_title("Attrition is concentrated in early tenure",loc="left",pad=15,fontsize=14); ax.set_ylabel("Attrition rate (%)"); ax.grid(axis="y",color=THEME["grid"],alpha=.6); ax.set_axisbelow(True); sns.despine(ax=ax,left=True,bottom=True); save_chart(fig,"tenure_attrition.png")

    salary=summary(df.groupby("SalaryBand",observed=False)); fig,ax=plt.subplots(figsize=(8.4,4.6)); bars=ax.bar(salary.index.astype(str),salary.attrition_rate*100,color=[THEME["coral"],THEME["gold"],THEME["teal"]],width=.58)
    for b,n,l in zip(bars,salary.employees,salary.leavers): ax.text(b.get_x()+b.get_width()/2,b.get_height()+.4,f"{l}/{n}",ha="center",color=THEME["muted"],fontsize=9)
    ax.set_title("Attrition falls across the salary bands",loc="left",pad=15,fontsize=14); ax.set_ylabel("Attrition rate (%)"); ax.grid(axis="y",color=THEME["grid"],alpha=.6); ax.set_axisbelow(True); sns.despine(ax=ax,left=True,bottom=True); save_chart(fig,"salary_attrition.png")

    insights={"overall": overall.iloc[0].to_dict(), "department": dept.reset_index().to_dict(orient="records"), "tenure": tenure.reset_index().to_dict(orient="records"), "salary": salary.reset_index().to_dict(orient="records"), "gender": summary(df.groupby("Gender",observed=True)).reset_index().to_dict(orient="records")}
    (OUT/"analysis_results.json").write_text(json.dumps(insights,indent=2,default=str),encoding="utf-8")
    top_dept = dept.sort_values("attrition_rate", ascending=False).iloc[0]
    low_dept = dept.sort_values("attrition_rate").iloc[0]
    early = tenure.iloc[0]
    late = tenure.iloc[-1]
    low_salary = salary.iloc[0]
    high_salary = salary.iloc[-1]
    (OUT/"KEY_INSIGHTS.md").write_text(
        "# Verified findings\n\n"
        f"- Overall: **{int(df.AttritionFlag.sum())}/{len(df)} = {df.AttritionFlag.mean():.2%}** attrition.\n"
        f"- Department: **{top_dept.name}** has the highest rate ({int(top_dept.leavers)}/{int(top_dept.employees)} = {top_dept.attrition_rate:.2%}); **{low_dept.name}** is lowest ({int(low_dept.leavers)}/{int(low_dept.employees)} = {low_dept.attrition_rate:.2%}).\n"
        f"- Tenure: **{early.name}** is highest ({int(early.leavers)}/{int(early.employees)} = {early.attrition_rate:.2%}), compared with {int(late.leavers)}/{int(late.employees)} = {late.attrition_rate:.2%} for **{late.name}**.\n"
        f"- Salary: the **{low_salary.name}** band is {low_salary.attrition_rate:.2%} ({int(low_salary.leavers)}/{int(low_salary.employees)}), versus {high_salary.attrition_rate:.2%} ({int(high_salary.leavers)}/{int(high_salary.employees)}) in **{high_salary.name}**.\n\n"
        "Rates use the within-group employee count as denominator. See the corresponding summary CSVs, chart assets, and `manual_rate_verification.csv` for counts and independent arithmetic. These are descriptive associations in a fictional sample, not causal effects.\n",
        encoding="utf-8")
    print(json.dumps(insights,indent=2,default=str))

if __name__ == "__main__": main()

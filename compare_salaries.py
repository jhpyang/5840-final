from pathlib import Path
import pandas as pd

folder = Path("analyzed_jobs")
jobs = pd.read_csv(folder / "us_salary_candidates.csv", low_memory=False)
overall = jobs.assign(market_segment_proxy="Overall")
groups = pd.concat([overall, jobs]).groupby(["market_segment_proxy", "potential_skill_mention"])
summary = groups["annual_salary_midpoint_usd"].agg(["count", "mean", "median"]).round(2)
summary.to_csv(folder / "salary_comparison.csv")
print(summary)

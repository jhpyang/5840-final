from pathlib import Path  #AI- Used ChatGPT to use pathlib for input and output paths.
import pandas as pd

folder = Path("analyzed_jobs")  #AI- Used ChatGPT to build the CSV path with pathlib.
jobs = pd.read_csv(folder / "us_salary_candidates.csv", low_memory=False)  #AI
overall = jobs.assign(market_segment_proxy="Overall")  #AI- Used ChatGPT to add an overall group and use groupby and agg to summarize both levels.
groups = pd.concat([overall, jobs]).groupby(["market_segment_proxy", "potential_skill_mention"])  #AI
summary = groups["annual_salary_midpoint_usd"].agg(["count", "mean", "median"]).round(2)  #AI
summary.to_csv(folder / "salary_comparison.csv")  #AI- Used ChatGPT to export the salary table through a pathlib path.
print(summary)

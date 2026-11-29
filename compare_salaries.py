from pathlib import Path  #AI- Used ChatGPT to import the libraries used to read and summarize the salary table.
import pandas as pd  #AI

folder = Path("analyzed_jobs")  #AI- Used ChatGPT to load salary candidates and compare overall and role-specific groups.
jobs = pd.read_csv(folder / "us_salary_candidates.csv", low_memory=False)  #AI
overall = jobs.assign(market_segment_proxy="Overall")  #AI
groups = pd.concat([overall, jobs]).groupby(["market_segment_proxy", "potential_skill_mention"])  #AI
summary = groups["annual_salary_midpoint_usd"].agg(["count", "mean", "median"]).round(2)  #AI- Used ChatGPT to calculate counts, means and medians, then save and display the results.
summary.to_csv(folder / "salary_comparison.csv")  #AI
print(summary)  #AI

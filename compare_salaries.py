import pandas as pd

jobs = pd.read_csv('analyzed_jobs/us_salary_candidates.csv', low_memory=False)
role_groups = jobs['market_segment_proxy'].unique().tolist()
role_groups.append('Overall')
rows = []

for role in role_groups:
    if role == 'Overall':
        role_jobs = jobs
    else:
        role_jobs = jobs[jobs['market_segment_proxy'] == role]

    known_skills = role_jobs[role_jobs['potential_skill_mention'].notna()]
    for skill_detected in known_skills['potential_skill_mention'].unique():
        skill_jobs = role_jobs[role_jobs['potential_skill_mention'] == skill_detected]
        salary = skill_jobs['annual_salary_midpoint_usd']
        rows.append((role, skill_detected, len(salary[salary.notna()]),
                     round(salary.mean(), 2), round(salary.median(), 2)))

summary = pd.DataFrame(rows, columns=[
    'market_segment_proxy', 'potential_skill_mention', 'count', 'mean', 'median',
])
summary = summary.sort_values(['market_segment_proxy', 'potential_skill_mention'])
summary.to_csv('analyzed_jobs/salary_comparison.csv', index=False)
print(summary)

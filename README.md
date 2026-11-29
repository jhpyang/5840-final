# Technical Skill Mentions and Advertised Salaries

AEM 5840 · Job posting analysis

This project examines how employers describe technical skills in job advertisements and how advertised pay differs between postings with and without a detected skill mention. It compares pay across the full sample and within two groups defined by job title.

**The median advertised salary gap was $36,950 across all sampled roles, $1,500 within technical and data roles, and $8,700 within other roles.** Technical and data roles made up 69% of postings with a detected skill mention and 22% of postings without one.

## Data and sample

The November 3, 2026 snapshot contains 4,446 job postings from 19 employer boards represented in the dataset. The records include job titles, employer boards, departments, locations, full descriptions, posting links, and pay fields where available. The project uses public job board data from two sources. [Ashby Job Postings API](https://developers.ashbyhq.com/docs/public-job-posting-api) · [Greenhouse Job Board API](https://developers.greenhouse.io/job-board.html)

| Platform | Employer boards | Postings | Candidate annual pay ranges | U.S. salary sample |
| --- | ---: | ---: | ---: | ---: |
| Ashby | 7 | 1,378 | 998 | 928 |
| Greenhouse | 12 | 3,068 | 984 | 754 |
| **Total** | **19** | **4,446** | **1,982** | **1,682** |

## Analysis

1. Deduplicate postings by platform, employer board, and posting ID. Use location text to identify likely U.S. postings.
2. Take the annual USD range from structured pay fields when available. Otherwise, extract a single candidate annual range from the description. Calculate the midpoint of each retained range.
3. Search descriptions for programming, data engineering, machine learning, and generative AI terms. Use job titles to group postings into technical and data roles or other roles.
4. Compare salary midpoints between postings with and without a detected skill mention, overall and within each role group.

## Results

Salary figures are in USD per year. Each median summarizes the advertised salary midpoints in its group.

| Role group | Skill mention detected | No skill mention detected | Median gap |
| --- | ---: | ---: | ---: |
| All roles | $260,000 (715 postings) | $223,050 (967 postings) | +$36,950 |
| Technical and data roles | $276,000 (491 postings) | $274,500 (212 postings) | +$1,500 |
| Other roles | $218,200 (224 postings) | $209,500 (755 postings) | +$8,700 |

![Median advertised salary gap by role group](figures/salary_gap.png)

Both within-group gaps are smaller than the overall gap. Technical and data roles also have the higher median in each skill-mention category, so the overall comparison brings together groups with different pay levels and different role mixes.

![Role composition by skill mention](figures/role_composition.png)

Of the 715 postings with a detected skill mention, 491 were technical and data roles. Of the 967 postings without a detected mention, 212 were technical and data roles. For a recruiting team benchmarking advertised pay, role-specific comparisons give more relevant reference points than a single figure pooled across the sample.

## Project files

| File | Contents |
| --- | --- |
| [Raw snapshot](jobs_full_descriptions.csv.gz) | Job postings collected from Ashby and Greenhouse |
| [Salary comparison](analyzed_jobs/salary_comparison.csv) | Posting counts, mean salary midpoints, and median salary midpoints |
| [Detailed skill comparison](analyzed_jobs/salary_exploration_unvalidated.csv) | Salary statistics by role group and type of skill evidence |
| [Employer board coverage](analyzed_jobs/board_coverage_revised.csv) | Posting counts and salary sample sizes by board |
| [Review sample](analyzed_jobs/manual_validation_sample.csv) | Sampled posting descriptions with extracted location, salary, and skill evidence |

## Reproduce the results

Run from the repository root. The scripts use the saved snapshot and write the result tables to `analyzed_jobs/` and the two figures to `figures/`.

```bash
python -m pip install -r requirements.txt
python analyze_full_job_market.py --input jobs_full_descriptions.csv.gz --output analyzed_jobs
python compare_salaries.py
python visualize_salaries.py
```

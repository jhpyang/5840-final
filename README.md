# Technical Skill Mentions and Advertised Salaries

AEM 5840 · Job posting analysis

**How does advertised pay differ between job postings that mention technical skills and those with no detected mention?** Across the sampled U.S. postings, the median advertised salary midpoint was $36,950 higher for postings with a detected skill mention. Within technical and data roles, the gap narrowed to $1,500. Within other roles, it was $8,700.

## Results

Each posting's salary is measured as the midpoint of its advertised annual range in USD. The table reports the median of those midpoints, with the number of postings in parentheses.

| Role group | Skill mention detected | No skill mention detected | Median difference |
| --- | ---: | ---: | ---: |
| All roles | $260,000 (715) | $223,050 (967) | +$36,950 |
| Technical and data roles | $276,000 (491) | $274,500 (212) | +$1,500 |
| Other roles | $218,200 (224) | $209,500 (755) | +$8,700 |

Technical and data roles made up 69% of postings with a detected skill mention and 22% of postings without one. The smaller gaps within both role groups suggest that the mix of roles may explain part of the overall difference.

## Data and analysis

The November 3, 2026 snapshot contains 4,446 postings from 22 employer job boards on Ashby and Greenhouse. The analysis identified 1,982 candidate annual salary ranges. Of those, 1,682 also met the U.S. location rules and entered the salary comparison. [Ashby Job Postings API](https://developers.ashbyhq.com/docs/public-job-posting-api) · [Greenhouse Job Board API](https://developers.greenhouse.io/job-board.html)

The workflow uses structured pay fields where available and extracts a single identifiable annual range from the description otherwise. It searches posting descriptions for programming, data engineering, machine learning, and generative AI terms, then uses job titles to separate technical and data roles from other roles.

The comparison covers postings from selected employers with identifiable pay ranges. Keyword matches can capture employer descriptions as well as job qualifications, and pay differences may also reflect employer, location, or seniority. The results describe advertised pay across the sampled postings.

## Figures

![Median advertised salary gap by role group](figures/salary_gap.png)

![Role composition by skill mention](figures/role_composition.png)

[Download the interactive salary comparison](https://github.com/jhpyang/5840-final/raw/refs/heads/main/figures/interactive_salary.html) and open it in a browser. Use the dropdown to switch between the mean and median or explore one role group. Hover over a bar to see the salary and posting count.

## Project files

| File | Contents |
| --- | --- |
| [Salary comparison](analyzed_jobs/salary_comparison.csv) | Counts, means, and medians for the overall sample and both role groups |
| [Detailed salary comparison](analyzed_jobs/salary_exploration_unvalidated.csv) | Pay statistics by role group and type of skill evidence |
| [Employer board coverage](analyzed_jobs/board_coverage_revised.csv) | Posting and salary sample counts by employer board |
| [Review sample](analyzed_jobs/manual_validation_sample.csv) | Posting descriptions and extracted evidence for checking location, salary, and skill labels |
| [Raw snapshot](jobs_full_descriptions.csv.gz) | Original job posting records |

## Reproduce the results

Run the following commands from the repository root. The analysis uses the saved snapshot and runs offline.

```bash
python -m pip install -r requirements.txt
python analyze_full_job_market.py --input jobs_full_descriptions.csv.gz --output analyzed_jobs
python compare_salaries.py
python visualize_salaries.py
```

# AEM 5840 岗位分析项目交接

## 研究问题
在所选雇主的招聘广告中，提到编程、数据工程或 AI 相关技能的岗位，其公布的薪资区间中点是否更高？按职位名称划分技术/数据岗与其他岗位后，差异还有多大？随包的一页英文提案记录了项目范围。

## 在新环境复现
在解压目录打开终端，按顺序运行下列命令。数据为 2026-11-03 的固定快照，分析无需 API 密钥。
~~~bash
python -m pip install -r requirements.txt
python analyze_full_job_market.py --input jobs_full_descriptions.csv.gz --output analyzed_jobs
python compare_salaries.py
~~~

原始招聘表和全量派生表以 .csv.gz 无损压缩保存，可用 pandas.read_csv 直接读取。重跑脚本会在 analyzed_jobs 中生成未压缩的全量派生表。

## 读结果
先看 analyzed_jobs/salary_comparison.csv，count 是岗位数，mean 和 median 是广告薪资区间中点的均值和中位数（美元/年）。True 包括所有命中技能规则的岗位。False 表示规则未命中。salary_exploration_unvalidated.csv 进一步区分要求、偏好或普通提及。board_coverage_revised.csv 给出各招聘板覆盖情况。

原始数据 4,446 条，其中 1,982 条识别出候选年薪，1,682 条同时符合美国地点规则。总体两组中位数相差 36,950 美元，技术/数据岗内仅相差 1,500 美元，其他岗位内相差 8,700 美元。技能命中组有 491/715 属于技术/数据岗，未命中组只有 212/967。岗位构成可能解释部分总体差异。

## 下一步
打开 analyzed_jobs/manual_validation_sample.csv，对照 description、location 和 salary_evidence，填写 manual_us_location、manual_salary_valid、manual_skill_label 和 review_notes。优先检查薪资是否为年基本工资、多地区薪档是否混用，以及技能词是否仅出现在公司或产品介绍中。当前脚本不会自动读取手工标注；根据核查结果修订规则并重跑，或明确记录人工排除条件。终稿应说明样本来自所选雇主，薪资是广告区间中点，技能与薪资的关联不能作因果解释。

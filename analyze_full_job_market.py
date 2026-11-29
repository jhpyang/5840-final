#!/usr/bin/env python3
"""Offline analysis of Ashby + Greenhouse public job-board CSV (no network requests).
Run: python analyze_full_job_market.py --output analyzed_jobs
Uses explicit candidate rules; flags ambiguity rather than imputing missing information.
"""
import argparse, html, json, re  #AI- Used ChatGPT to add command-line parsing, HTML decoding, JSON serialization, and regex matching.
from pathlib import Path  #AI- Used ChatGPT to use pathlib to handle snapshot and output paths.
import pandas as pd
import numpy as np

MONEY=r'\$\s*([\d,]+(?:\.\d{1,2})?)\s*(?:-|–|—|to)\s*\$?\s*([\d,]+(?:\.\d{1,2})?)'  #AI- Used ChatGPT to build regular expressions for salary ranges, pay context, locations, titles, and skill language.
RANGE=re.compile(MONEY,re.I)  #AI
ANNUAL=re.compile(r'\b(annual(?:ly)?|yearly|per\s+year|a\s+year|/\s*(?:yr|year)|base\s+salary|salary\s+range|base\s+pay|base\s+compensation|yearly\s+salary|annual\s+base)\b',re.I)  #AI
HOURLY=re.compile(r'\b(hourly|per\s+hour|/\s*hr|/\s*hour|an\s+hour)\b',re.I)  #AI
VARIABLE=re.compile(r'\b(ote|on.target.earnings|total\s+compensation|commission|bonus|equity|stock|rsu|incentive\s+compensation|target\s+earnings)\b',re.I)  #AI
US_EXPLICIT=re.compile(r'\b(?:united states|u\.s\.|usa|us-[a-z]|remote[ ,\-/]*(?:united states|us|usa)|\b(?:new york|california|texas|florida|washington dc|district of columbia|san francisco|seattle|boston|chicago|atlanta|austin|denver|los angeles|brooklyn|miami|philadelphia|arizona|colorado|massachusetts|new jersey|north carolina|south carolina|pennsylvania|oregon|utah|virginia|maryland|ohio|georgia|michigan|illinois|minnesota|wisconsin|connecticut|indiana|tennessee|nevada|idaho|iowa|kansas|missouri|alabama|louisiana|kentucky|oklahoma|rhode island|delaware|hawaii|alaska|maine|new hampshire|vermont|new mexico|nebraska|arkansas|mississippi|montana|wyoming|south dakota|north dakota|west virginia)\b)',re.I)  #AI
NONUS=re.compile(r'\b(?:canada|toronto|vancouver|london|united kingdom|uk|europe|emea|india|bengaluru|bangalore|singapore|australia|sydney|germany|berlin|france|paris|poland|brazil|mexico|japan|tokyo|china|shanghai|netherlands|amsterdam|spain|madrid|ireland|dublin|portugal|lisbon|philippines|manila|hong kong)\b',re.I)  #AI
TECH_TITLE=re.compile(r'\b(software|engineer(?:ing)?|developer|data scientist|data analyst|data engineer|analytics engineer|machine learning|artificial intelligence|devops|technical architect|security engineer|research scientist|business intelligence|quantitative|infrastructure engineer|site reliability)\b',re.I)  #AI
# Focus on concrete job skills; mention != requirement.
SKILLS={  #AI
 'programming':r'(?<![A-Za-z])python(?![A-Za-z])|\bjava(?:script)?\b|\btypescript\b|\bSQL\b|\bC\+\+\b|\bprogramming\b|\bscala\b|\brust\b|\bgolang\b',  #AI
 'data_engineering':r'\bETL\b|\bdata\s+pipelines?\b|\bapache\s+spark\b|\bhadoop\b|\bdbt\b|\bairflow\b',  #AI
 'ai_ml':r'\bmachine\s+learning\b|\bdeep\s+learning\b|\bneural\s+networks?\b|\bPyTorch\b|\bTensorFlow\b|\bNLP\b|\bcomputer\s+vision\b',  #AI
 'llm':r'\bLLMs?\b|\blarge\s+language\s+models?\b|\bgenerative\s+AI\b|\bLangChain\b|\bprompt\s+engineering\b|\bretrieval.augmented\s+generation\b'  #AI
}  #AI
REQUIREMENT=re.compile(r'\b(required|requirements?|qualifications?|must\s+have|proficien(?:t|cy)|hands.on\s+experience|experience\s+(?:with|in|using)|strong\s+knowledge|familiar(?:ity)?\s+with|ability\s+to|you\s+have|you\s+bring|we.re\s+looking\s+for)\b',re.I)  #AI
PREFERRED=re.compile(r'\b(preferred|nice\s+to\s+have|bonus\s+points|a\s+plus|ideally|desirable)\b',re.I)  #AI

def salary_from_text(description):
    """Conservative salary range extraction; reject ambiguous multiple geographic ranges."""
    txt=re.sub(r'\s+',' ',html.unescape(str(description or '')))  #AI- Used ChatGPT to normalize HTML text before extracting salary ranges.
    candidates=[]
    for m in RANGE.finditer(txt):  #AI- Used ChatGPT to iterate over regex matches, read captured amounts, and inspect the surrounding text.
        lo=float(m.group(1).replace(',',''));hi=float(m.group(2).replace(',',''))  #AI
        if lo<15000 or hi>600000 or hi<lo:continue
        before=txt[max(0,m.start()-170):m.start()]  #AI
        after=txt[m.end():m.end()+85]  #AI
        context=before+' '+after
        annual=bool(ANNUAL.search(context))  #AI- Used ChatGPT to use regex matches to exclude hourly and variable pay and retain surrounding evidence.
        hourly=bool(HOURLY.search(context))  #AI
        variable=bool(VARIABLE.search(before[-65:]+after[:35]))  #AI
        if hourly:continue
        if not annual:continue
        if variable and not re.search(r'base\s+(?:salary|pay|compensation)',context,re.I):continue  #AI
        candidates.append((lo,hi,txt[max(0,m.start()-80):min(len(txt),m.end()+70)]))  #AI
    uniq=[]
    for x in candidates:
        if (x[0],x[1]) not in [(y[0],y[1]) for y in uniq]:uniq.append(x)  #AI- Used ChatGPT to deduplicate ranges with a comprehension and unpack the single valid match.
    if len(uniq)==1:return (*uniq[0][:2], 'text_single_annual_range',uniq[0][2],len(uniq))  #AI
    if len(uniq)>1:return (np.nan,np.nan,'text_ambiguous_multiple_ranges',' | '.join(x[2][:130] for x in uniq[:3]),len(uniq))  #AI
    return (np.nan,np.nan,'no_unambiguous_annual_range','',0)

def skill_status(desc,title):
    txt=str(desc or '')
    title=str(title or '')
    cats=[k for k,p in SKILLS.items() if re.search(p,txt,re.I)]  #AI- Used ChatGPT to classify skill families with regex and use the title as a role proxy.
    # Title also useful to find tech jobs but NOT infer specific skills.
    if not cats:return ('not_detected','',bool(TECH_TITLE.search(title)))  #AI
    # Local 180-character proximity heuristic, review needed.
    for k in cats:  #AI- Used ChatGPT to inspect the context of each regex match to distinguish requirements and preferences.
        for match in re.finditer(SKILLS[k],txt,re.I):  #AI
            left=txt[max(0,match.start()-130):match.start()]  #AI
            right=txt[match.end():match.end()+90]  #AI
            if REQUIREMENT.search(left[-110:]+right[:70]):  #AI
                return ('requirement_candidate',';'.join(cats),bool(TECH_TITLE.search(title)))  #AI
    if PREFERRED.search(txt):return ('mention_or_preferred_candidate',';'.join(cats),bool(TECH_TITLE.search(title)))  #AI
    return ('mention_only_candidate',';'.join(cats),bool(TECH_TITLE.search(title)))  #AI

def main():
    a=argparse.ArgumentParser();a.add_argument('--input',default=('jobs_full_descriptions.csv' if Path('jobs_full_descriptions.csv').exists() else 'jobs_full_descriptions.csv.gz'));a.add_argument('--output',default='analyzed_jobs');args=a.parse_args()  #AI- Used ChatGPT to configure command-line options and choose the available snapshot file.
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)  #AI
    df=pd.read_csv(args.input,low_memory=False).drop_duplicates(['source','board','job_id']).copy()  #AI- Used ChatGPT to chain CSV loading with deduplication and a DataFrame copy.
    df['location_text']=df.location.fillna('').astype(str)  #AI- Used ChatGPT to normalize missing locations and classify them with vectorized regex matches and NumPy selection.
    df['us_location_confidence']=np.select([  #AI
        df.location_text.str.contains(US_EXPLICIT)&~df.location_text.str.contains(NONUS),  #AI
        df.location_text.str.contains(NONUS)&~df.location_text.str.contains(US_EXPLICIT),  #AI
        df.location_text.str.contains(US_EXPLICIT)&df.location_text.str.contains(NONUS)],  #AI
        ['likely_us','likely_non_us','mixed_locations'],default='unknown')  #AI
    parsed=[salary_from_text(v) for v in df.description.fillna('')]  #AI- Used ChatGPT to turn parsed salary results into multiple columns and validate pay units with vectorized string and range methods.
    df[['text_salary_min','text_salary_max','text_salary_status','salary_evidence','salary_range_count']]=pd.DataFrame(parsed,index=df.index)  #AI
    structural=(df.salary_currency.eq('USD')&df.salary_interval.astype(str).str.contains('YEAR',case=False)&df.salary_min.between(15000,600000)&df.salary_max.between(15000,600000)&(df.salary_min<=df.salary_max))  #AI
    text_valid=(df.text_salary_status=='text_single_annual_range')
    df['salary_source']=np.select([structural,text_valid],['ashby_structured_annual_usd','description_annual_usd'],default='none_or_ambiguous')  #AI- Used ChatGPT to prioritize structured pay over parsed ranges with NumPy selection.
    df['annual_salary_min_usd']=np.where(structural,df.salary_min,np.where(text_valid,df.text_salary_min,np.nan))  #AI
    df['annual_salary_max_usd']=np.where(structural,df.salary_max,np.where(text_valid,df.text_salary_max,np.nan))  #AI
    df['annual_salary_midpoint_usd']=(df.annual_salary_min_usd+df.annual_salary_max_usd)/2
    # Avoid using estimated wages where it might be OTE; manually review each company's salary disclosures.
    classified=[skill_status(x,y) for x,y in zip(df.description.fillna(''),df.title.fillna(''))]  #AI- Used ChatGPT to apply skill classification using zip and a comprehension, then expand the results into columns.
    df[['skill_evidence_status','skill_categories','tech_title_heuristic']]=pd.DataFrame(classified,index=df.index)  #AI
    df['potential_skill_mention']=df.skill_evidence_status.ne('not_detected')
    df['market_segment_proxy']=np.where(df.tech_title_heuristic,'Tech_Data_title_proxy','Non_Tech_title_proxy')  #AI- Used ChatGPT to assign the role proxy with NumPy selection.
    df.to_csv(out/'all_jobs_enriched.csv',index=False,encoding='utf-8-sig')  #AI- Used ChatGPT to export CSV results through pathlib paths.
    use=df[df.us_location_confidence.eq('likely_us')&df.annual_salary_midpoint_usd.notna()].copy()  #AI- Used ChatGPT to copy the filtered DataFrame for the salary sample.
    use.to_csv(out/'us_salary_candidates.csv',index=False,encoding='utf-8-sig')  #AI- Used ChatGPT to export the salary sample through a pathlib path.
    coverage_rows = []
    for source in df['source'].unique():
        if pd.isna(source):  #AI- Used ChatGPT to retain missing source values in coverage totals.
            source_jobs = df[df['source'].isna()]  #AI
        else:
            source_jobs = df[df['source'] == source]

        for board in source_jobs['board'].unique():
            if pd.isna(board):  #AI- Used ChatGPT to retain missing board values in coverage totals.
                board_jobs = source_jobs[source_jobs['board'].isna()]  #AI
            else:
                board_jobs = source_jobs[source_jobs['board'] == board]

            us_jobs = board_jobs[board_jobs['us_location_confidence'] == 'likely_us']
            salary_jobs = board_jobs[board_jobs['annual_salary_midpoint_usd'].notna()]
            us_salary_jobs = us_jobs[us_jobs['annual_salary_midpoint_usd'].notna()]
            coverage_rows.append((
                source, board, len(board_jobs), len(us_jobs), len(salary_jobs),
                len(us_salary_jobs), board_jobs['potential_skill_mention'].sum(),
            ))

    coverage = pd.DataFrame(coverage_rows, columns=[
        'source', 'board', 'jobs', 'likely_us', 'salary_candidate',
        'us_salary_candidate', 'skill_mentions',
    ])
    coverage = coverage.sort_values(['source', 'board'])
    coverage.to_csv(out/'board_coverage_revised.csv',index=False)  #AI- Used ChatGPT to export board coverage through a pathlib path.

    comparison_rows = []
    for role in use['market_segment_proxy'].unique():
        role_jobs = use[use['market_segment_proxy'] == role]
        for status in role_jobs['skill_evidence_status'].unique():
            skill_jobs = role_jobs[role_jobs['skill_evidence_status'] == status]
            salary = skill_jobs['annual_salary_midpoint_usd']
            comparison_rows.append((role, status, len(skill_jobs), salary.mean(), salary.median()))

    comparison = pd.DataFrame(comparison_rows, columns=[
        'market_segment_proxy', 'skill_evidence_status', 'n', 'salary_mean', 'salary_median',
    ])
    comparison = comparison.sort_values(['market_segment_proxy', 'skill_evidence_status'])
    comparison.to_csv(out/'salary_exploration_unvalidated.csv',index=False)  #AI- Used ChatGPT to export the comparison through a pathlib path.
    # Sample up to 100 postings across location, salary and skill groups for human review.
    df['audit_group']=df.us_location_confidence+' / '+df.salary_source+' / '+df.skill_evidence_status
    sample=df.groupby('audit_group',group_keys=False).apply(lambda x:x.sample(min(8,len(x)),random_state=42),include_groups=False).sample(frac=1,random_state=42).head(100)  #AI- Used ChatGPT to draw a reproducible stratified review sample using grouped apply and seeded sampling.
    sample=sample[['source','board','job_id','job_url','title','location','us_location_confidence','salary_source','annual_salary_min_usd','annual_salary_max_usd','salary_evidence','skill_evidence_status','skill_categories','description']].copy()
    sample['manual_us_location']='';sample['manual_salary_valid']='';sample['manual_skill_label']='';sample['review_notes']=''
    sample.to_csv(out/'manual_validation_sample.csv',index=False,encoding='utf-8-sig')  #AI- Used ChatGPT to export the review sample through a pathlib path.
    summary={
      'total_jobs':int(len(df)),
      'jobs_full_description_gt500':int(df.description.fillna('').str.len().gt(500).sum()),  #AI- Used ChatGPT to count descriptions over 500 characters with vectorized string methods.
      'location_status':df.us_location_confidence.value_counts(dropna=False).to_dict(),  #AI- Used ChatGPT to convert grouped quality counts to dictionaries for JSON serialization.
      'salary_source':df.salary_source.value_counts(dropna=False).to_dict(),  #AI
      'greenhouse_text_single_range':int(((df.source=='greenhouse')&text_valid).sum()),
      'greenhouse_text_multiple_ranges_ambiguous':int(((df.source=='greenhouse')&(df.text_salary_status=='text_ambiguous_multiple_ranges')).sum()),
      'us_salary_candidates':int(len(use)),
      'us_salary_by_source':use.source.value_counts().to_dict(),  #AI- Used ChatGPT to convert salary-sample frequency tables to dictionaries for JSON serialization.
      'us_salary_by_market_proxy':use.market_segment_proxy.value_counts().to_dict(),  #AI
      'us_salary_skill_status':use.skill_evidence_status.value_counts().to_dict(),  #AI
      'description':'These counts are unvalidated heuristic candidate counts, NOT a final estimate of salary premiums. Geographic identifiers, salary context and skills require human quality checks.'
    }
    (out/'quality_summary_revised.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')  #AI- Used ChatGPT to serialize the diagnostics to JSON and resolve the output path.
    print(json.dumps(summary,indent=2,ensure_ascii=False))  #AI
    print('Output directory:',out.resolve())  #AI

if __name__=='__main__':main()  #AI- Used ChatGPT to add a standalone script entry point using the module-name guard.

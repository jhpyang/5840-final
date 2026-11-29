#!/usr/bin/env python3
"""Offline analysis of Ashby + Greenhouse public job-board CSV (no network requests).
Run: python analyze_full_job_market.py --output analyzed_jobs
Uses explicit candidate rules; flags ambiguity rather than imputing missing information.
"""
import argparse, html, json, re
from pathlib import Path
import pandas as pd
import numpy as np

MONEY=r'\$\s*([\d,]+(?:\.\d{1,2})?)\s*(?:-|–|—|to)\s*\$?\s*([\d,]+(?:\.\d{1,2})?)'
RANGE=re.compile(MONEY,re.I)
ANNUAL=re.compile(r'\b(annual(?:ly)?|yearly|per\s+year|a\s+year|/\s*(?:yr|year)|base\s+salary|salary\s+range|base\s+pay|base\s+compensation|yearly\s+salary|annual\s+base)\b',re.I)
HOURLY=re.compile(r'\b(hourly|per\s+hour|/\s*hr|/\s*hour|an\s+hour)\b',re.I)
VARIABLE=re.compile(r'\b(ote|on.target.earnings|total\s+compensation|commission|bonus|equity|stock|rsu|incentive\s+compensation|target\s+earnings)\b',re.I)
US_EXPLICIT=re.compile(r'\b(?:united states|u\.s\.|usa|us-[a-z]|remote[ ,\-/]*(?:united states|us|usa)|\b(?:new york|california|texas|florida|washington dc|district of columbia|san francisco|seattle|boston|chicago|atlanta|austin|denver|los angeles|brooklyn|miami|philadelphia|arizona|colorado|massachusetts|new jersey|north carolina|south carolina|pennsylvania|oregon|utah|virginia|maryland|ohio|georgia|michigan|illinois|minnesota|wisconsin|connecticut|indiana|tennessee|nevada|idaho|iowa|kansas|missouri|alabama|louisiana|kentucky|oklahoma|rhode island|delaware|hawaii|alaska|maine|new hampshire|vermont|new mexico|nebraska|arkansas|mississippi|montana|wyoming|south dakota|north dakota|west virginia)\b)',re.I)
NONUS=re.compile(r'\b(?:canada|toronto|vancouver|london|united kingdom|uk|europe|emea|india|bengaluru|bangalore|singapore|australia|sydney|germany|berlin|france|paris|poland|brazil|mexico|japan|tokyo|china|shanghai|netherlands|amsterdam|spain|madrid|ireland|dublin|portugal|lisbon|philippines|manila|hong kong)\b',re.I)
TECH_TITLE=re.compile(r'\b(software|engineer(?:ing)?|developer|data scientist|data analyst|data engineer|analytics engineer|machine learning|artificial intelligence|devops|technical architect|security engineer|research scientist|business intelligence|quantitative|infrastructure engineer|site reliability)\b',re.I)
# Focus on concrete job skills; mention != requirement.
SKILLS={
 'programming':r'(?<![A-Za-z])python(?![A-Za-z])|\bjava(?:script)?\b|\btypescript\b|\bSQL\b|\bC\+\+\b|\bprogramming\b|\bscala\b|\brust\b|\bgolang\b',
 'data_engineering':r'\bETL\b|\bdata\s+pipelines?\b|\bapache\s+spark\b|\bhadoop\b|\bdbt\b|\bairflow\b',
 'ai_ml':r'\bmachine\s+learning\b|\bdeep\s+learning\b|\bneural\s+networks?\b|\bPyTorch\b|\bTensorFlow\b|\bNLP\b|\bcomputer\s+vision\b',
 'llm':r'\bLLMs?\b|\blarge\s+language\s+models?\b|\bgenerative\s+AI\b|\bLangChain\b|\bprompt\s+engineering\b|\bretrieval.augmented\s+generation\b'
}
REQUIREMENT=re.compile(r'\b(required|requirements?|qualifications?|must\s+have|proficien(?:t|cy)|hands.on\s+experience|experience\s+(?:with|in|using)|strong\s+knowledge|familiar(?:ity)?\s+with|ability\s+to|you\s+have|you\s+bring|we.re\s+looking\s+for)\b',re.I)
PREFERRED=re.compile(r'\b(preferred|nice\s+to\s+have|bonus\s+points|a\s+plus|ideally|desirable)\b',re.I)

def salary_from_text(description):
    """Conservative salary range extraction; reject ambiguous multiple geographic ranges."""
    txt=re.sub(r'\s+',' ',html.unescape(str(description or '')))
    candidates=[]
    for m in RANGE.finditer(txt):
        lo=float(m.group(1).replace(',',''));hi=float(m.group(2).replace(',',''))
        if lo<15000 or hi>600000 or hi<lo:continue
        before=txt[max(0,m.start()-170):m.start()]
        after=txt[m.end():m.end()+85]
        context=before+' '+after
        annual=bool(ANNUAL.search(context))
        hourly=bool(HOURLY.search(context))
        variable=bool(VARIABLE.search(before[-65:]+after[:35]))
        if hourly:continue
        if not annual:continue
        if variable and not re.search(r'base\s+(?:salary|pay|compensation)',context,re.I):continue
        candidates.append((lo,hi,txt[max(0,m.start()-80):min(len(txt),m.end()+70)]))
    uniq=[]
    for x in candidates:
        if (x[0],x[1]) not in [(y[0],y[1]) for y in uniq]:uniq.append(x)
    if len(uniq)==1:return (*uniq[0][:2], 'text_single_annual_range',uniq[0][2],len(uniq))
    if len(uniq)>1:return (np.nan,np.nan,'text_ambiguous_multiple_ranges',' | '.join(x[2][:130] for x in uniq[:3]),len(uniq))
    return (np.nan,np.nan,'no_unambiguous_annual_range','',0)

def skill_status(desc,title):
    txt=str(desc or '')
    title=str(title or '')
    cats=[k for k,p in SKILLS.items() if re.search(p,txt,re.I)]
    # Title also useful to find tech jobs but NOT infer specific skills.
    if not cats:return ('not_detected','',bool(TECH_TITLE.search(title)))
    # Local 180-character proximity heuristic, review needed.
    for k in cats:
        for match in re.finditer(SKILLS[k],txt,re.I):
            left=txt[max(0,match.start()-130):match.start()]
            right=txt[match.end():match.end()+90]
            if REQUIREMENT.search(left[-110:]+right[:70]):
                return ('requirement_candidate',';'.join(cats),bool(TECH_TITLE.search(title)))
    if PREFERRED.search(txt):return ('mention_or_preferred_candidate',';'.join(cats),bool(TECH_TITLE.search(title)))
    return ('mention_only_candidate',';'.join(cats),bool(TECH_TITLE.search(title)))

def main():
    a=argparse.ArgumentParser();a.add_argument('--input',default=('jobs_full_descriptions.csv' if Path('jobs_full_descriptions.csv').exists() else 'jobs_full_descriptions.csv.gz'));a.add_argument('--output',default='analyzed_jobs');args=a.parse_args()
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(args.input,low_memory=False).drop_duplicates(['source','board','job_id']).copy()
    df['location_text']=df.location.fillna('').astype(str)
    df['us_location_confidence']=np.select([
        df.location_text.str.contains(US_EXPLICIT)&~df.location_text.str.contains(NONUS),
        df.location_text.str.contains(NONUS)&~df.location_text.str.contains(US_EXPLICIT),
        df.location_text.str.contains(US_EXPLICIT)&df.location_text.str.contains(NONUS)],
        ['likely_us','likely_non_us','mixed_locations'],default='unknown')
    parsed=[salary_from_text(v) for v in df.description.fillna('')]
    df[['text_salary_min','text_salary_max','text_salary_status','salary_evidence','salary_range_count']]=pd.DataFrame(parsed,index=df.index)
    structural=(df.salary_currency.eq('USD')&df.salary_interval.astype(str).str.contains('YEAR',case=False)&df.salary_min.between(15000,600000)&df.salary_max.between(15000,600000)&(df.salary_min<=df.salary_max))
    text_valid=(df.text_salary_status=='text_single_annual_range')
    df['salary_source']=np.select([structural,text_valid],['ashby_structured_annual_usd','description_annual_usd'],default='none_or_ambiguous')
    df['annual_salary_min_usd']=np.where(structural,df.salary_min,np.where(text_valid,df.text_salary_min,np.nan))
    df['annual_salary_max_usd']=np.where(structural,df.salary_max,np.where(text_valid,df.text_salary_max,np.nan))
    df['annual_salary_midpoint_usd']=(df.annual_salary_min_usd+df.annual_salary_max_usd)/2
    # Avoid using estimated wages where it might be OTE; manually review each company's salary disclosures.
    classified=[skill_status(x,y) for x,y in zip(df.description.fillna(''),df.title.fillna(''))]
    df[['skill_evidence_status','skill_categories','tech_title_heuristic']]=pd.DataFrame(classified,index=df.index)
    df['potential_skill_mention']=df.skill_evidence_status.ne('not_detected')
    df['market_segment_proxy']=np.where(df.tech_title_heuristic,'Tech_Data_title_proxy','Non_Tech_title_proxy')
    df.to_csv(out/'all_jobs_enriched.csv',index=False,encoding='utf-8-sig')
    use=df[df.us_location_confidence.eq('likely_us')&df.annual_salary_midpoint_usd.notna()].copy()
    use.to_csv(out/'us_salary_candidates.csv',index=False,encoding='utf-8-sig')
    coverage=df.groupby(['source','board'],dropna=False).agg(jobs=('job_id','size'),likely_us=('us_location_confidence',lambda x:(x=='likely_us').sum()),salary_candidate=('annual_salary_midpoint_usd','count'),us_salary_candidate=('annual_salary_midpoint_usd',lambda x:0),skill_mentions=('potential_skill_mention','sum')).reset_index()
    coverage['us_salary_candidate']=[int(((df.source==r.source)&(df.board==r.board)&df.us_location_confidence.eq('likely_us')&df.annual_salary_midpoint_usd.notna()).sum()) for r in coverage.itertuples()]
    coverage.to_csv(out/'board_coverage_revised.csv',index=False)
    comparison=use.groupby(['market_segment_proxy','skill_evidence_status'],dropna=False).agg(n=('job_id','size'),salary_mean=('annual_salary_midpoint_usd','mean'),salary_median=('annual_salary_midpoint_usd','median')).reset_index()
    comparison.to_csv(out/'salary_exploration_unvalidated.csv',index=False)
    # Stratified 90 jobs to check salary and skill classification; not manually validated yet.
    df['audit_group']=df.us_location_confidence+' / '+df.salary_source+' / '+df.skill_evidence_status
    sample=df.groupby('audit_group',group_keys=False).apply(lambda x:x.sample(min(8,len(x)),random_state=42),include_groups=False).sample(frac=1,random_state=42).head(100)
    sample=sample[['source','board','job_id','job_url','title','location','us_location_confidence','salary_source','annual_salary_min_usd','annual_salary_max_usd','salary_evidence','skill_evidence_status','skill_categories','description']].copy()
    sample['manual_us_location']='';sample['manual_salary_valid']='';sample['manual_skill_label']='';sample['review_notes']=''
    sample.to_csv(out/'manual_validation_sample.csv',index=False,encoding='utf-8-sig')
    summary={
      'total_jobs':int(len(df)),
      'jobs_full_description_gt500':int(df.description.fillna('').str.len().gt(500).sum()),
      'location_status':df.us_location_confidence.value_counts(dropna=False).to_dict(),
      'salary_source':df.salary_source.value_counts(dropna=False).to_dict(),
      'greenhouse_text_single_range':int(((df.source=='greenhouse')&text_valid).sum()),
      'greenhouse_text_multiple_ranges_ambiguous':int(((df.source=='greenhouse')&(df.text_salary_status=='text_ambiguous_multiple_ranges')).sum()),
      'us_salary_candidates':int(len(use)),
      'us_salary_by_source':use.source.value_counts().to_dict(),
      'us_salary_by_market_proxy':use.market_segment_proxy.value_counts().to_dict(),
      'us_salary_skill_status':use.skill_evidence_status.value_counts().to_dict(),
      'description':'These counts are unvalidated heuristic candidate counts, NOT a final estimate of salary premiums. Geographic identifiers, salary context and skills require human quality checks.'
    }
    (out/'quality_summary_revised.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(summary,indent=2,ensure_ascii=False))
    print('Output directory:',out.resolve())

if __name__=='__main__':main()

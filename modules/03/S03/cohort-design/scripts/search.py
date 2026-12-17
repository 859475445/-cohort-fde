"""Optional public keywords only. PubMed E-utilities ESearch+EFetch."""
import argparse,urllib.parse,urllib.request,xml.etree.ElementTree as ET
import hashlib,json,time,re
from datetime import datetime,timezone
from pathlib import Path
def fetch(api,args):
    url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'+api+'.fcgi?'+urllib.parse.urlencode(dict(db='pubmed',tool='cohort_fde',**args))
    with urllib.request.urlopen(url,timeout=25) as r:return r.read()
def extract(blob):
    root=ET.fromstring(blob)
    def txt(e):return ''.join(e.itertext()).strip() if e is not None else ''
    records={}
    for a in root.findall('.//PubmedArticle'):
        pmid=txt(a.find('./MedlineCitation/PMID'))
        if not pmid.isdigit():continue
        lines=[]
        for node in a.findall('.//Abstract/AbstractText'):
            for s in re.split(r'(?<=[.?!])\s+(?=[A-Z])',txt(node)):
                if re.search(r'\d',s):lines.append(s)
        records[pmid]=dict(title=txt(a.find('.//ArticleTitle')),doi=txt(a.find(".//ArticleId[@IdType='doi']")),url='https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/',numeric_context=lines,status='待核原文与表注')
    return records
def search(q,n):
    ids=json.loads(fetch('esearch',dict(term=q,retmode='json',retmax=n,sort='relevance')))['esearchresult']
    if not ids['idlist']:return dict(query=q,count=ids['count'],records={})
    time.sleep(.45)
    xml=fetch('efetch',dict(id=','.join(ids['idlist']),retmode='xml'))
    return dict(query=q,count=ids['count'],pmids=ids['idlist'],retrieved=datetime.now(timezone.utc).isoformat(),digest=hashlib.sha256(xml).hexdigest(),records=extract(xml))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('query');p.add_argument('--limit',type=int,choices=range(1,51),default=10)
    a=p.parse_args()
    print('仅发送公开关键词到 PubMed。禁止使用原始项目描述或个人信息。\n',a.query)
    if input('确认以上为公开词时输入 PUBLIC > ')=='PUBLIC':
        res=search(a.query,a.limit)
        path=Path('pubmed-'+datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')+'.json')
        path.write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8');print(path)

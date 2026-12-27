import json,sys,os
sys.path.insert(0,'../rules_no_ai')
from rules import read
T=json.load(open('truth.json',encoding='utf-8'));A={x['id']:x for x in json.load(open('answers.json',encoding='utf-8'))};B={x['id']:x for x in json.load(open('blind.json',encoding='utf-8'))}
ok=dict(items=0,asked=0,date=0,all=0);ri=0
for t in T:
    a=A[t['id']];i={k:v for k,v in a['spoiled'].items() if v}==t['spoiled'];s=a['asked']==t['asked'];d=(a['date'] or None)==t['date'];ok['items']+=i;ok['asked']+=s;ok['date']+=d;ok['all']+=i and s and d
    b=B[t['id']];q=read(b['message'],b['today'],b['order'],b['today']);ri+=(q.get('spoiled') or {})==t['spoiled']
    if not(i and s and d):print(t['id'],'truth',t['spoiled'],t['asked'],t['date'],'| AI',a['spoiled'],a['asked'],a['date'],'|',b['message'])
print('AI of',len(T),ok,'| no-AI rules, items only:',ri);print('Riya:',A.get('riya'))

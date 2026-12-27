import json,sys
sys.path.insert(0,'rules_no_ai')
from rules import read
o=[]
for i in(1,2):
    for x in json.load(open(f'blind/test_{i}.json',encoding='utf-8')):
        try:a=read(x['message'],x['today'],x['order'],x['new_parcel_would_arrive'])
        except Exception as e:print('crash',x['id'],e);a=dict(kind='other',spoiled=None,accepts=None)
        o.append({'id':x['id'],**a})
json.dump(o,open('answers_rules.json','w',encoding='utf-8'),ensure_ascii=False);print(len(o))

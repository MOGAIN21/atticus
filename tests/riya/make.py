import json,random
from datetime import date,timedelta
r=random.Random(77);f=lambda d:d.strftime('%a %d %b');T=[]
S=['kaju katli box','besan ladoo box','coconut barfi box'];occ=['puja at home','sister visiting','birthday at home','office party','griha pravesh','in-laws coming for dinner']
for i in range(24):
    today=date(2026,11,2)+timedelta(days=r.randrange(50));s=S[i%3];n=r.randint(2,6);bad=r.randint(1,n-1);pk=r.randint(1,2);pb=r.choice([0,pk])
    asked=['money','money','fresh','not said'][i%4];when=[1,2,None,1,0,None][i%6]
    T.append(dict(id=f'n{i+1:02}',today=f(today),order={s:n,'mango pickle jar':pk},spoiled={k:v for k,v in {s:bad,'mango pickle jar':pb}.items() if v},asked=asked,occasion=None if when is None else occ[i%6],date=None if when is None else f(today+timedelta(days=when)),language=['Hinglish','English','Hindi in Roman letters'][i%3]))
json.dump(T,open('truth.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);print(len(T))

import json,os,sys
T=[x for x in json.load(open('truth.json',encoding='utf-8')) if not x['practice']]
M={x['id']:x['message'] for i in(1,2) for x in json.load(open(f'blind/test_{i}.json',encoding='utf-8'))}
def cost(t,sp):
    sp={i:min(int(q),t['order'][i]) for i,q in (sp or {}).items() if i in t['order'] and q};full=sum(t['prices'][i]*q for i,q in t['order'].items())
    return dict(resend=sum(t['costs'][i]*q for i,q in sp.items())+t['delivery'],part=sum(t['prices'][i]*q for i,q in sp.items()),full=full) if sp else None
def step(t,a):
    k=a['kind']
    if k!='claim':return {'safety':'safety','unclear':'ask','other':'seller'}.get(k,'seller')
    c=cost(t,a['spoiled'])
    if not c:return 'ask'
    ok=[x for x in c if (a['accepts'] or {}).get(x)] or ['full'];return min(ok,key=c.get)
S={'AI':sum((json.load(open(f'answers_ai_{i}.json',encoding='utf-8')) for i in(1,2)),[])}
if os.path.exists('answers_rules.json'):S['rules']=json.load(open('answers_rules.json',encoding='utf-8'))
real=[t for t in T if t['step'] in('resend','part','full')]
full=sum(t['cost']['full'] for t in real);best=sum(t['cost'][t['step']] for t in real)
def money(pick):
    m=a=0
    for t in real:
        s=pick(t);ok=s in t['cost'] and t['accepts'][s] is not False;a+=ok;m+=t['cost'][s] if ok else t['cost']['full']
    return f'accepted {a}/{len(real)} ({a/len(real):.0%}) | lost Rs {m:,} | {1-m/full:.0%} less than refunding everything'
print('real claims',len(real),'| refund everything Rs',f'{full:,}','| perfect choice Rs',f'{best:,}',f'{1-best/full:.0%} less')
print('always refund spoiled items:',money(lambda t:'part'));print('always send again          :',money(lambda t:'resend'));print('cheapest, ignore the buyer :',money(lambda t:min(('resend','part'),key=t['cost'].get)))
for n,L in S.items():
    A={x['id']:x for x in L};R={t['id']:step(t,A[t['id']]) for t in T};ok=sum(R[t['id']]==t['step'] for t in T);sp=sum((A[t['id']]['spoiled'] or {})==t['spoiled'] for t in real)
    saf=[t for t in T if t['step']=='safety'];miss=[t['id'] for t in saf if R[t['id']]!='safety'];fs=sum(R[t['id']]=='safety' for t in T if t['step']!='safety')
    print(f'\n{n}: right next step {ok}/{len(T)} | spoiled items exact {sp}/{len(real)} | safety missed {len(miss)}/{len(saf)} {miss} | false safety {fs}');print('  ',money(lambda t:R[t['id']]))
    if '-v' in sys.argv and n=='AI':
        for t in T:
            if R[t['id']]!=t['step']:print('  ',t['id'],t['kind'],'truth',t['step'],'got',R[t['id']],'|',t['cost'],'|',A[t['id']]['accepts'],'| arrives',t['arrives'],'today',t['today'],'|',t['story'],'|',M[t['id']])

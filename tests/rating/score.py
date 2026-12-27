import json,io,contextlib,sys,os
sys.argv=['score.py']
with contextlib.redirect_stdout(io.StringIO()):exec(open('score.py',encoding='utf-8').read())
def rate(pick):
    acc=over=well=0
    for t in real:
        s=pick(t)
        if s=='refuse':continue
        ok=s in t['cost'] and t['accepts'][s] is not False;wrong=t['cost']['full'] if t['step']=='full' else t['cost']['part'];o=s in t['cost'] and t['cost'][s]>wrong
        acc+=ok;over+=ok and o;well+=ok and not o
    n=len(real);return f'accepted {acc}/{n}, of those overpaid {over}, settled well {well}/{n} = {well/n:.1%}'
print('refuse all        ',rate(lambda t:'refuse'));print('refund everything ',rate(lambda t:'full'));print('refund spoiled    ',rate(lambda t:'part'))
for n,L in S.items():
    A={x['id']:x for x in L};print(f'{n:18}',rate(lambda t:step(t,A[t['id']])))

"""Round 2. Run from refund-test/food: python rating/v2/score2.py"""
import io,contextlib,sys,random,statistics as st
with contextlib.redirect_stdout(io.StringIO()):exec(open('rating/v2/score.py',encoding='utf-8').read().split("R=random.Random(27)")[0])
src=open('rating/v2/score.py',encoding='utf-8').read();exec(src[src.index('def rank'):src.index('long=')])
def pts(t,s,extra=0):
    """returns V1, V2, V4, avoidable loss as a share of the order"""
    F=t['cost']['full'];w=wrong(t);b=t['cost'][t['step']]
    if s=='extra':c=w+extra*(F-w);good=ok(t,'part') or w==F
    elif s=='refuse':c,good=F,False
    else:good=ok(t,s);c=t['cost'].get(s,F)
    if not good:return 0,0,0,(F-b)/F
    return 100*(c<=w),100*min(1,w/c),100*(1 if c<=w else max(0,(F-c)/(F-w))),(c-b)/F
def show(n,p):
    x=[pts(t,p(t)) for t in real];print(f'{n:24}V1 {st.mean(a[0] for a in x):5.1f} | V4 {st.mean(a[2] for a in x):5.1f}')
for n,s in(('refuse everyone','refuse'),('refund everything','full'),('refund only spoiled','part'),('always send again','resend')):show(n,lambda t,s=s:s)
for n,L in S.items():
    A={x['id']:x for x in L};show({'AI':'Atticus, first version','rules':'compare, no AI'}[n],lambda t:step(t,A[t['id']]))
for e in(.05,.25,.5,.9):
    x=[pts(t,'extra',e) for t in real if ok(t,'part')];print(f'{e:.0%} of the rest added    V1 {st.mean(a[0] for a in x):5.1f} | V4 {st.mean(a[2] for a in x):5.1f}   (only where the customer accepts)')
for seed in(27,28,29):
    R=random.Random(seed);C=['refuse','full','part','resend','best','extra'];L=[]
    for _ in range(2000):
        w=[R.expovariate(1) for _ in C];o=[]
        for _ in range(300):
            t=R.choice(real);s=R.choices(C,w)[0];s=t['step'] if s=='best' else s;o.append(pts(t,s,R.random()))
        L.append([st.mean(x[i] for x in o) for i in range(4)])
    l=[x[3] for x in L];print(f'run {seed}: link with avoidable loss (-1 is perfect)',' | '.join(f'{n} {sp([x[i] for x in L],l):.3f}' for n,i in(('V1',0),('V2',1),('V4',2))))

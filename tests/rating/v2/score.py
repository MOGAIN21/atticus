"""Run from refund-test/food: python rating/v2/score.py"""
import io,contextlib,sys,random,statistics as st
sys.argv=['score.py']
with contextlib.redirect_stdout(io.StringIO()):exec(open('score.py',encoding='utf-8').read())
wrong=lambda t:t['cost']['full'] if t['step']=='full' else t['cost']['part']
ok=lambda t,s:s in t['cost'] and t['accepts'][s] is not False
def v(t,s):
    if s=='refuse' or not ok(t,s):return 0,0,0
    c=t['cost'][s];return 100*(c<=wrong(t)),100*min(1,wrong(t)/c),100*min(1,t['cost'][t['step']]/c)
loss=lambda t,s:(t['cost'][s] if s!='refuse' and ok(t,s) else t['cost']['full'])-t['cost'][t['step']]
def show(n,p):
    x=[v(t,p(t)) for t in real];print(f'{n:20}'+' | '.join(f'V{i+1} {st.mean(a[i] for a in x):5.1f}' for i in range(3)))
for n,s in(('refuse everyone','refuse'),('refund everything','full'),('refund only spoiled','part'),('always send again','resend')):show(n,lambda t,s=s:s)
for n,L in S.items():
    A={x['id']:x for x in L};show({'AI':'Atticus, first version','rules':'compare, no AI'}[n],lambda t:step(t,A[t['id']]))
R=random.Random(27);C=['refuse','full','part','resend','best'];M=[]
for _ in range(2000):
    w=[R.expovariate(1) for _ in C];M.append(w)
def play(w,n):
    o=[]
    for _ in range(n):
        t=R.choice(real);s=R.choices(C,w)[0];s=t['step'] if s=='best' else s
        if s not in t['cost'] and s!='refuse':s='full'
        o.append((v(t,s),loss(t,s)/t['cost']['full']))
    return o
def rank(a):
    o=sorted(range(len(a)),key=a.__getitem__);r=[0]*len(a);i=0
    while i<len(o):
        j=i
        while j<len(o) and a[o[j]]==a[o[i]]:j+=1
        for k in o[i:j]:r[k]=(i+j)/2
        i=j
    return r
def sp(a,b):return st.correlation(rank(a),rank(b))
long=[play(w,400) for w in M];LR=[[st.mean(x[0][i] for x in L) for L in long] for i in range(3)];LL=[st.mean(x[1] for x in L) for L in long]
print('\nlink with avoidable loss (-1 is perfect):',' '.join(f'V{i+1} {sp(LR[i],LL):.2f}' for i in range(3)))
for n in(3,5,10,20):
    P=[play(w,n) for w in M];out=[]
    for i in range(2):
        avg=st.mean(LR[i]);raw=[st.mean(x[0][i] for x in p) for p in P];sm=[(sum(x[0][i] for x in p)+5*avg)/(n+5) for p in P]
        out.append(f'V{i+1} off by {st.mean(abs(a-b) for a,b in zip(raw,LR[i])):.0f}, with 5 added {st.mean(abs(a-b) for a,b in zip(sm,LR[i])):.0f}, link with loss {sp(raw,LL):.2f}')
    print(f'{n:3} complaints:',' | '.join(out))

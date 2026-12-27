"""Extra, added after seeing the practice result, so not part of the pass mark: batches of 120 instead of 40."""
import sys;sys.argv=['x','none','0.001']
src=open('sim.py',encoding='utf-8').read().split("mk=lambda")[0]
exec(src);import random
b0=batch
def batch(R,rate,base,rule):return b0(R,rate,base,rule,120)
rule=lambda k,n,b:k>=3 and tail(k,n,b)<.001
R=random.Random(3);N=600;fa=c=bf=0;left=[]
for _ in range(N):
    t=R.uniform(.01,.04);s=sum(R.random()<t for _ in range(600));base=max((s+3)/720,.01)
    fa+=any(batch(R,t,base,rule) for _ in range(30))
    r=batch(R,.2,base,rule)
    if r:c+=1;bf+=r[1];left.append(r[2] if r[1] else 0)
    else:left.append(0)
print(f'batches of 120: false alarm {fa/N:.1%} | noticed {c/N:.1%} | before sold out {bf/N:.1%} | held back {sum(left)/N:.0f} of 120')

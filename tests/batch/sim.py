"""Batch warning. A shop sells 5 foods, each made in batches of 40 and sold at about 4 a day.
Normal claims: 1-4% of orders (differs by shop). A bad batch: 20% (also tried 10% and 40%). Claims arrive 2-6 days after the order.
Rule: warn when this many claims on one batch would be very unlikely at the shop's usual rate, and there are at least 3."""
import random,math,sys
def tail(k,n,p):return 1-sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k)) if k<=n else 0
def batch(R,rate,base,rule,size=40):
    day=0;sold=0;cl=[];orders=[]
    while sold<size:
        for _ in range(sum(R.random()<.1 for _ in range(40))):
            if sold<size:
                sold+=1;orders.append(day)
                if R.random()<rate:cl.append(day+R.randint(2,6))
        day+=1
    last=orders[-1]
    for d in range(last+7):
        k=sum(c<=d for c in cl);n=sum(o<=d for o in orders)
        if k and any(c==d for c in cl) and rule(k,n,base):return d,d<last,size-n
    return None
def shops(seed,rule,bad,N=1500):
    R=random.Random(seed);fa=0;caught=before=0;left=[]
    for _ in range(N):
        true=R.uniform(.01,.04);seen=sum(R.random()<true for _ in range(600));base=max((seen+3)/(600+120),.01)
        fa+=any(batch(R,true,base,rule) for _ in range(90))      # 5 foods x 18 batches in 6 months
        b=batch(R,bad,base,rule)
        if b:caught+=1;before+=b[1];left.append(b[2] if b[1] else 0)
        else:left.append(0)
    return f'normal shops with a false alarm in 6 months {fa/N:.1%} | bad batch noticed {caught/N:.1%} | before sold out {before/N:.1%} | average packs held back {sum(left)/N:.1f} of 40'
mk=lambda a,m=3:(lambda k,n,b:k>=m and tail(k,n,b)<a)
if sys.argv[1]=='tune':
    for a in(.01,.003,.001,.0005,.0002,.0001):print(a,shops(1,mk(a),.2,300))
else:
    a=float(sys.argv[2])
    for bad in(.1,.2,.4):print("rule, bad batch at",bad,shops(2,mk(a),bad,600))
    print('warn at 2nd claim   ',shops(2,lambda k,n,b:k>=2,.2,500));print('warn at every claim ',shops(2,lambda k,n,b:True,.2,500))

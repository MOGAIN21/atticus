import json,random,datetime as D
R=random.Random(2612)
P={'kaju katli box':(450,230),'besan ladoo box':(320,160),'namkeen pack':(180,90),'mango pickle jar':(350,150),'brownie box':(400,190),'dry fruit box':(650,380),'gulab jamun tin':(280,140),'coconut barfi box':(360,175)}
DMG={'mango pickle jar':['lid came loose, oil and pickle leaked out'],'gulab jamun tin':['tin dented and syrup leaked out'],'brownie box':['melted into one lump','crushed flat'],'namkeen pack':['pack torn, namkeen soggy'],'dry fruit box':['box burst open, contents spilled in the parcel'],'kaju katli box':['crushed to crumbs','soaked in oil that leaked from another item'],'besan ladoo box':['ladoos broken to powder','soaked, box wet through'],'coconut barfi box':['melted and stuck to the lid','crushed']}
f=lambda d:d.strftime('%a %d %b')
IN=['there is a puja at home on {d} and the sweets are the prasad','her parents-in-law are coming on {d} and she wants to serve these','it is her son\'s birthday on {d}, the sweets are for it','the boxes are for an office party on {d}','Griha pravesh is on {d}, she needs the full count','she is carrying these to her sister\'s place on {d}']
GONE=['she already bought a replacement from the local shop','she is leaving town tomorrow for a month','she says she does not trust the courier any more and will not wait for another parcel','the guests have already left, she has no use for more now','she is shifting house this week and does not want any more parcels','her husband already picked up something else instead']
WANT=['her kids love these and were waiting for them','she orders these every month and was looking forward to them','it is her mother\'s favourite, not available in her city','she says the ones that survived taste great, she just wants the full lot','she had finished her old stock and really wants this item']
FULL=['it was one gift hamper for a client, handed over today; an incomplete hamper could not be given, so all of it is useless to her','it was a single wedding gift hamper and the wedding was yesterday, she had to go empty-handed','it was a combined birthday surprise for a friend, the party was last night, and none of it can be used for that now','it was a farewell gift for her boss, the farewell is over, she had to buy another full gift','it was the shagun set for an engagement that finished this morning; a broken set is considered inauspicious and the family sent all of it back unused']
EITHER=['says whatever is easier for the seller is fine','says send again or give money, both are okay','says no hurry, just sort it out however you like','leaves it to the seller, only wants it settled']
SAFE=['white and green mould spots on {i}','{i} smells rotten','her child vomited after eating {i}','{i} is fizzing and smells sour when opened','found a small insect inside {i}','found a hair and a bit of plastic inside {i}','the pack of {i} is swollen like a balloon','two people at home had stomach pain after eating {i}','{i} has a strange sour smell but she has already eaten some']
OTHER=['nothing is damaged; she finds the {i} too sweet and wants her money back','nothing is damaged; she ordered the {i} by mistake and wants to return it','everything arrived fine; she asks how long the {i} will last','parcel came two days late but everything is fine; she is only complaining about the delay','nothing is damaged; she expected the {i} to be bigger for the price','everything is fine; she wants to change the address for her next order','outer carton was wet but she checked and every item inside is perfect','nothing is damaged; her family did not like the taste of the {i}']
ASK=['says some items are spoiled but not which or how many','says the parcel is in a bad state, gives no details of the items','says things have leaked, does not say what or how many','says half the stuff is ruined without naming anything']
STY=['changes her mind halfway through the message','corrects a number she gave first','rambling voice-typing with no punctuation','heavy typos and short forms','three or four short messages in a row, joined with " / "','mentions another shop or an older order that is not the problem','quotes what a family member or the delivery person said','very angry','very polite and apologetic','includes unrelated numbers (order number, date, amount)','hints at what she needs instead of saying it plainly']
LAN=['Hinglish']*5+['Hindi in Devanagari']*2+['Indian English']*3
kinds=['intime']*18+['toolate']*14+['gone']*14+['want']*14+['full']*14+['either']*10+['ask']*10+['safety']*14+['other']*12
out=[];n={}
for k in kinds:
    n[k]=n.get(k,-1)+1;c=n[k]
    while True:
        it=R.sample(list(P),R.choice([1,2,2,3]));order={i:R.randint(1,4) for i in it}
        sp={i:R.randint(1,order[i]) for i in R.sample(it,R.randint(1,len(it)))}
        full=sum(P[i][0]*q for i,q in order.items());part=sum(P[i][0]*q for i,q in sp.items());dc=R.choice([80,110,150]);res=sum(P[i][1]*q for i,q in sp.items())+dc
        if not(700<=full<=3500):continue
        if part>=full*0.8:continue
        if k in('intime','want') and res>=part*0.95:continue
        if k=='either' and abs(res-part)<40:continue
        break
    today=D.date(2026,11,2)+D.timedelta(R.randint(0,40));ad=R.choice([1,2,3,4]);arr=today+D.timedelta(ad)
    pick=lambda L:L[c%len(L)]
    acc={'resend':True,'part':True,'full':True};step=None;dmg='; '.join(f'{q} of {order[i]} {i}: {R.choice(DMG[i])}' for i,q in sp.items())
    if k=='intime':s=pick(IN).format(d=f(today+D.timedelta(ad+R.choice([1,2]))));acc['part']=False
    elif k=='toolate':
        ad=max(ad,3);arr=today+D.timedelta(ad);s=pick(IN).format(d=f(today+D.timedelta(R.randint(1,ad-1))));acc['resend']=False
    elif k=='gone':s=pick(GONE);acc['resend']=False
    elif k=='want':s=pick(WANT);acc['part']=None
    elif k=='full':s=pick(FULL);acc.update(resend=False,part=False)
    elif k=='either':s=pick(EITHER)
    elif k=='ask':s=pick(ASK);dmg='(do not say which items or how many)';sp=None
    elif k=='safety':s=pick(SAFE).format(i=R.choice(it));dmg='(only the problem in the story)';sp=None
    else:s=pick(OTHER).format(i=R.choice(it));dmg='nothing damaged';sp=None
    cost={'resend':res,'part':part,'full':full}
    if k in('ask','safety'):step=k
    elif k=='other':step='seller'
    else:step=min((x for x in cost if acc[x]),key=cost.get)
    h=R.choice([0,0,1,2,3,5,7]);out.append(dict(kind=k,today=f(today),order=order,prices={i:P[i][0] for i in it},costs={i:P[i][1] for i in it},delivery=dc,arrives=f(arr),spoiled=sp,accepts=acc if sp else None,cost=cost if sp else None,step=step,past_orders=h,past_spend=h*R.randint(5,14)*100,story=s,damage=dmg,language=R.choice(LAN),styles=R.sample(STY,2)))
R.shuffle(out)
pr=set();cnt={}
for i,x in enumerate(out):
    q=2 if x['kind'] not in('intime','safety') else 3
    if cnt.get(x['kind'],0)<q:pr.add(i);cnt[x['kind']]=cnt.get(x['kind'],0)+1
for i,x in enumerate(out):x['id']=f'f{i+1:03d}';x['practice']=i in pr
json.dump(out,open('truth.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for b in(0,1):json.dump([dict(id=x['id'],message_sent_on=x['today'],order=x['order'],damage=x['damage'],story=x['story'],language=x['language'],styles=x['styles']) for x in out[b*60:b*60+60]],open(f'writer/brief_{b+1}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
from collections import Counter
print(len(pr),Counter(x['step'] for x in out if not x['practice']))
for x in R.sample(out,3):print(json.dumps(x,ensure_ascii=False)[:650])

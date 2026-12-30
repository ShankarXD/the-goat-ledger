"""Which subjects are hot on the big sports accounts this week? Asked once a week through Instagram's official Business Discovery, with the page's own key: about 25 questions, nothing else.
Kept: how much better than that account's usual post a subject or format does. Never kept: captions, links or pictures of others.
python3 scout.py      writes scout.json"""
import collections,datetime,json,os,re,statistics,subprocess,sys,unicodedata
import graph as G
F='scout.json'
ACCOUNTS='''433 goal espnfc brfootball score90 fabriziorom championsleague mls fifaworldcup premierleague laliga skysportsfootball ussoccer transfermarkt_official cbssportsgolazo
  bleacherreport sportscenter espn overtime houseofhighlights nba slam nfl ringmagazine atptour wta'''.split()
FORMATS=dict(duel=r'\bvs\.?\b|\bversus\b|\bor\b[^.\n]{0,25}\?|who.s better|who you got',top=r'\btop (3|5|10|three|five|ten)\b|\branking|\bmost\b.{0,30}\b(ever|history|all.time)',guess=r'\bguess\b|name (this|the) player|who (is|am) (this|i)\b|\bquiz\b',story=r'on this day|years ago|\bstory\b|\bjourney\b|\bremember when\b|\bfrom .{3,30} to ',number=r'\brecord\b|\bfirst player\b|\bstats?\b|\b\d{2,4} (goals|points|titles|games|assists)\b',goatrace=r'\bgoat\b|greatest of all time|all.time (top )?scor')
load=lambda:json.load(open(F)) if os.path.exists(F) else {}
plain=lambda s:' '+re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s.lower().replace('ø','o').replace('ı','i')).encode('ascii','ignore').decode()).strip()+' '
def names(L):
    """the people and clubs we have topics about -> how others write them"""
    N={k:{plain(k)} for x in L for k in x.get('who') or []}
    try:
        import players
        for k,q in players.P.items():
            if k in N: N[k]|={plain(q[1]),plain(re.sub(r' \(.*','',q[2]))}
    except Exception: pass
    K={k:plain(k) for k in N}   # "Ronaldo" is one man, very short names also mean other things
    return {k:{v for v in W if len(v)>5 and v not in{K[o] for o in K if o!=k}} for k,W in N.items()}
def read(ig,user):
    for f in('caption,like_count,comments_count,media_type,media_product_type,timestamp,permalink','caption,like_count,comments_count,timestamp'):
        try: return (G.get(ig,fields=f'business_discovery.username({user}){{followers_count,media.limit(30){{{f}}}}}')['business_discovery'].get('media') or {}).get('data',[])
        except (G.Refused,G.Lost,KeyError) as e:
            if G.stop(e): raise
    return []
def study(found,N):
    """found: [(account, posts)]. Every post counts as a multiple of what that account normally gets"""
    P,Q=collections.defaultdict(list),collections.defaultdict(list)
    for user,posts in found:
        v=[(p.get('like_count') or 0)+4*(p.get('comments_count') or 0) for p in posts];v0=statistics.median(v) if len(v)>7 else 0
        if not v0: continue
        for p,x in zip(posts,v):
            x=min(8,x/v0);c=p.get('caption') or '';t=plain(c)
            for k,W in N.items():
                if any(w in t for w in W): P[k].append((x,user))
            for f,r in FORMATS.items():
                if re.search(r,c.lower()): Q[f].append((x,user))
    good=lambda D,n:{k:round(statistics.median(x for x,_ in v),1) for k,v in D.items() if len(v)>=n and len({u for _,u in v})>1}
    return dict(people=dict(sorted(good(P,2).items(),key=lambda q:-q[1])[:60]),formats=good(Q,4))
def main():
    if not(G.PAGE and G.TOK): print('Not connected yet.');return
    import run
    ig=run.link_id()
    if not ig: print('No Instagram linked yet, nothing to look at.');return
    found=[]
    for u in ACCOUNTS:
        try: found.append((u,read(ig,u)))
        except (G.Refused,G.Lost) as e: G.say('stopping early:',e);break   # Meta asks for a break: next week is soon enough
        G.sleep(4)
    n=sum(bool(p) for _,p in found);print('accounts read:',n,'of',len(ACCOUNTS))
    if n<4: print('Not enough to learn from, the old notes stay.');return
    json.dump(dict(day=str(run.now().date()),accounts=n,**study(found,names(run.topics()))),open(F,'w'),ensure_ascii=False,indent=1);run.store('What is hot this week',F)
def current():
    import run
    d=load();return d if d and d['day']>=str(run.now().date()-datetime.timedelta(days=21)) else {}
def adjust():
    """-> function topic -> points, from the notes of the last three weeks"""
    d=current();v=lambda g,k:max(-1,min(2,d.get(g,{}).get(k,1)-1))
    def points(x): W=[v('people',w) for w in x.get('who') or []];return (9*max(W) if W else 0)+4*v('formats',x['format'])
    return points
def table():
    d=current();f=lambda g,n:', '.join(f'{k} {v}x' for k,v in list(d.get(g,{}).items())[:n] if g!='people' or v>1.2)
    return '\n'.join(f'{t} on the biggest sports accounts this week, against their usual post: {f(g,n)}' for t,g,n in(('People',"people",20),('Formats','formats',8)) if f(g,n))
if __name__=='__main__': main()

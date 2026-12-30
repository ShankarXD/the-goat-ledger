"""What do our own viewers finish, share and watch? Two days after posting every reel gets a rough mark from 1 (weak) to 5 (strong), compared with the others of the same days.
This repository is public: only that mark is kept. The real numbers stay in memory and are never printed or saved.
python3 learn.py      read them now and save the marks"""
import collections,datetime,json,math,os
import graph as G
F='learn.json'
load=lambda:json.load(open(F)) if os.path.exists(F) else dict(day='',marks={})
def worth(p):
    """views, then what counts most: how many send or save it, and how long they stay"""
    v=[]
    if p.get('ig') and p['ig']!='published':
        try:
            d={m['name']:m['values'][0]['value'] for m in G.get(p['ig']+'/insights',metric='views,reach,shares,saved,ig_reels_avg_watch_time')['data']};reach=max(1,d.get('reach',0))
            v.append(math.log2(1+d.get('views',0))+2*math.log2(1+100*(d.get('shares',0)+d.get('saved',0))/reach)+min(4,d.get('ig_reels_avg_watch_time',0)/5000))
        except (G.Refused,KeyError,IndexError,G.Lost) as e:
            if G.stop(e): raise
    if p.get('fb'):
        try: v.append(math.log2(1+G.get(p['fb'],fields='views')['views']))
        except (G.Refused,KeyError,TypeError,G.Lost) as e:
            if G.stop(e): raise
    return v
def refresh(days=2):
    """at most every few days, because Meta counts the questions"""
    import run
    d=load();now=run.now();today=str(now.date())
    if not(G.PAGE and G.TOK) or d['day']>str(now.date()-datetime.timedelta(days=days)): return False
    posts=json.load(open('state.json'))['posts'] if os.path.exists('state.json') else {}
    L=[p for k,p in posts.items() if '-r' in k and p.get('at') and p.get('t') and 48<=(now-datetime.datetime.fromisoformat(p['at'])).total_seconds()/3600<=24*11]
    if len(L)<8: return False
    R=[(p,worth(p)) for p in L];n=0
    for size in(1,2): # only alike with alike: reels on one network, reels on both
        Q=sorted([(sum(v),p['t'],p) for p,v in R if len(v)==size],key=lambda q:q[:2])
        if len(Q)<8: continue
        for i,(_,t,p) in enumerate(Q): d['marks'][t]=dict(m=1+i*5//len(Q),f=p['f'],s=p['s'],w=p.get('w',[]));n+=1
    d['day']=today;json.dump(d,open(F,'w'),ensure_ascii=False,indent=0);print('learned from',n,'reels',flush=True);return True
def adjust():
    """-> function topic -> points: do this format, this sport and these people do better than the average here?"""
    S=collections.defaultdict(list)
    for q in load()['marks'].values():
        for g in['f:'+q['f'],'s:'+q['s'],*['w:'+w for w in q['w']]]: S[g].append(q['m']-3)
    v=lambda g:sum(S[g])/(len(S[g])+4) if g in S else 0
    def points(x): W=[v('w:'+w) for w in x.get('who') or []];return max(-14,min(14,6*v('f:'+x['format'])+4*v('s:'+x['sport'])+(8*sum(W)/len(W) if W else 0)))
    return points
def table(L):
    """for the judge: the strongest and the weakest so far, without numbers"""
    B={x['t']:x.get('text') or x['t'] for x in L};M=load()['marks'];g=lambda a:[B[t] for t in reversed(M) if t in B and M[t]['m'] in a][:8]
    return '\n'.join(f'{n} on this page: '+' | '.join(x) for n,x in(('Did best',g((5,))),('Did worst',g((1,)))) if x)
if __name__=='__main__':
    import run
    if not(G.PAGE and G.TOK): print('Not connected yet.')
    elif refresh(1): run.store('What viewers liked',F)

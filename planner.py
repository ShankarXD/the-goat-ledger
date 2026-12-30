"""Builds plan.json: a year of topics. Every candidate is built from the saved readings and checked; only complete films are planned."""
import itertools,json,random,sys,zlib
import sources as S;S.OFF='1'
import topics as Q,players as P,us as U,clubs as K,tops as T,stories as Y,check,metrics
R=random.Random(147);DAYS=365;RES=200
FIRST='''duel:messi:ronaldo guess:pulisic race:pts:lebron-jordan-kobe story:leicester
club:real:barca num:ch:brady story:usa99
duel:mbappe:haaland guess:pele club:n_us:n_mx race:ko:tyson-ali-foreman
num:bo:messi duel:lebron:jordan story:denmark92
duel:cruyff:maradona club:liverpool:manutd race:ptd:mahomes-peyton-rodgers guess:yamal
race:cg:messi-ronaldo-mbappe-haaland duel:ali:tyson story:pele58 num:uc:real
club:n_br:n_ar guess:lebron duel:marta:amorgan
duel:messi:pele story:istanbul top:nbatitles race:uc:real-liverpool-barca
duel:ronaldo:lewa story:flugame club:milan:inter
top:wcgoals duel:serena:graf story:donovan91 guess:ronaldinho
num:ig:ronaldo duel:beckham:zidane race:pts:curry-durant-harden club:real:bayern
duel:messi:lebron story:aguero club:n_us:n_pt
race:gs:djokovic-federer-nadal num:wf:n_br story:iceland
top:nbapts guess:haaland story:messi22'''.split('\n')
C={}   # topic -> (score, format, us?)
def add(t,s): C.setdefault(t,s)
def fam(k): return Q.fame(k)
def cands():
    men=[k for k in P.P if not P.woman(k)];wom=[k for k in P.P if P.woman(k)];era=lambda k:int(P.P[k][10]);grp=lambda k:{'f':0,'m':1,'d':2,'g':4}[P.P[k][12]]
    for a,b in itertools.combinations(men,2):
        if P.P[a][12]=='g' or P.P[b][12]=='g' or fam(a)+fam(b)<16: continue
        add(f'duel:{a}:{b}',fam(a)+fam(b)-abs(era(a)-era(b))/30-abs(grp(a)-grp(b))*.8)
    for a,b in itertools.combinations(wom,2): add(f'duel:{a}:{b}',fam(a)+fam(b)-.5-abs(era(a)-era(b))/30)
    pos=lambda k:next((t for t in('ptd','sk','cyd','ryd') if (S.box('us').get(k,{}).get('v') or {}).get(t)),'') if U.sport(k)=='nfl' else ''
    for a,b in itertools.combinations(U.P,2):
        if U.sport(a)==U.sport(b) and U.woman(a)==U.woman(b): add(f'duel:{a}:{b}',fam(a)+fam(b)-(0 if pos(a)==pos(b) else 4))
    for a in 'messi ronaldo mbappe neymar beckham pele maradona'.split():
        for b in 'lebron jordan curry brady mahomes kobe'.split(): add(f'duel:{a}:{b}',fam(a)+fam(b)-.4)
    for a,b in itertools.combinations(['lebron','jordan','curry','kobe','shaq'],2): pass
    for a in 'lebron jordan curry kobe shaq'.split():
        for b in 'brady mahomes montana'.split(): add(f'duel:{a}:{b}',fam(a)+fam(b)-.4)
    lg=lambda k:K.C[k][5]
    for a,b in itertools.combinations(K.C,2):
        us=(lg(a)=='us')+(lg(b)=='us');mx=(lg(a)=='mx')+(lg(b)=='mx');sa=(lg(a) in('ar','br'))+(lg(b) in('ar','br'))
        if us==1 or mx==1 or sa==1: continue
        add(f'club:{a}:{b}',fam(a)+fam(b)+(1.2 if tuple(sorted((a,b))) in K.DERBY else .5 if lg(a)==lg(b) else 0))
    for a,b in itertools.combinations(K.N,2): add(f'club:{a}:{b}',fam(a)+fam(b)-(0 if 'n_us' in(a,b) else .4))
    for a,b in itertools.combinations(K.F,2):
        if K.F[a][4]==K.F[b][4]: add(f'club:{a}:{b}',fam(a)+fam(b))
    def groups(w,L,n,k,seen=set()):
        """k different groups of n, the famous ones more often"""
        got=set()
        for _ in range(4000):
            if len(got)>=k: break
            g=tuple(sorted(set(R.choices(L,[fam(x)**5 for x in L],k=n))))
            if len(g)==n and all(len(set(g)&set(o))<n-1 for o in got): got.add(g)
        for g in got: g=sorted(g,key=lambda x:-fam(x));add(f'race:{w}:'+'-'.join(g),2*sum(map(fam,g))/n)
    ys=S.box('years');has=lambda w,L:[k for k in L if f'{k}.{w}' in ys]
    fw=[k for k in men if P.P[k][12] in 'fm'];groups('cg',[k for k in has('cg',fw) if fam(k)>=8 and P.P[k][12]=='f'],4,70);groups('cg',[k for k in has('cg',fw) if fam(k)>=8],3,35);groups('ig',[k for k in has('ig',fw) if P.P[k][12]=='f' and fam(k)>=7.5],4,55)
    A=[k for k in U.P if k not in('taurasi','clark','ajaw')];groups('pts',has('pts',A),3,26);groups('ptd',has('ptd',A),3,10);groups('pyd',has('pyd',A),3,6);groups('ryd',has('ryd',['emmitt','bsanders','payton','dhenry','saquon']),3,4);groups('cyd',has('cyd',['jrice','moss','gonzalez','kelce','gronk','jefferson']),3,4);groups('ko',has('ko',A),3,14)
    groups('gs',has('gs',[k for k in A if not U.woman(k)]),3,8);groups('gs',has('gs',[k for k in A if U.woman(k)]),3,8)
    for w,L,n,k in(('lg',list(K.C),3,24),('uc',list(K.C),3,10),('wt',list(K.N),3,6)): groups(w,has(w,L),n,k)
    for sp in('nba','nfl'): groups('ch',has('ch',[k for k in K.F if K.F[k][4]==sp]),3,7)
    for k in P.P: add(f'guess:{k}',2*fam(k))
    for k in U.P: add(f'guess:{k}',2*fam(k))
    for i in T.L: add(f'top:{i}',18.5)
    for k in T.NT:
        add(f'top:{k}.Goals',14+(4 if k in('n_us','w_us','n_br','n_ar','n_en','n_mx','n_pt') else 1));add(f'top:{k}.Caps',12.5+(4 if k in('n_us','w_us','n_mx') else 0))
    def ranks(L,d,ts,k):
        for _ in range(k*40):
            g=sorted(set(R.choices(L,[fam(x)**5 for x in L],k=5)));t=R.choice(ts)
            if len(g)==5 and sum(x.startswith('rank:') and x.split(':')[1]==t and d==Q.dom(x.split(':')[2].split('-')[0]) for x in C)<k: add(f'rank:{t}:'+'-'.join(R.sample(g,5)),1.9*sum(map(fam,g))/5)
    f8=[k for k in men if fam(k)>=8.3 and P.P[k][12]!='g'];ranks(f8,'soccer','ag ig wcg ucg lg ic gpg'.split(),18);ranks(wom,'women',['ig','ic'],3);ranks([k for k in K.C if fam(k)>=8.5 and lg(k) not in('us','mx','ar','br')],'club',['lg','cap','since','cu'],4);ranks([k for k in K.N if fam(k)>=8.5],'nation',['wg','ww','wp'],4)
    ranks([k for k in U.P if U.sport(k)=='nba' and not U.woman(k)],'nba',['pts','ppg','st','a1'],8);ranks([k for k in U.P if U.sport(k)=='nfl' and k in S.box('us') and S.box('us')[k]['v'].get('ptd')],'nfl',['ptd','pyd'],4);ranks([k for k in U.P if U.sport(k)=='boxing'],'boxing',['ko','wn','kop'],4);ranks([k for k in U.P if U.sport(k)=='tennis'],'tennis',['ti','gs','wk'],4)
    for k in P.P:
        for t in('wc','bo','uc','lg','ig','wcg','ucg','ag','ic','ol','big'):
            if fam(k)>=8: add(f'num:{t}:{k}',2*fam(k)-.3+{'bo':1,'wc':1,'ig':.5,'uc':.5}.get(t,-.5))
    for k in U.P:
        for t in('ch','mvp','fm','sc','a1','st','gs','wk','wi','fo','ao','ti','ko','ptd','ctd','sk','ol'):
            if fam(k)>=8.5: add(f'num:{t}:{k}',2*fam(k)-.3+(.6 if t in('ch','mvp','gs','ko') else -.3))
    for k in K.C:
        for t in('uc','lg','bo','cu','el','sc'): add(f'num:{t}:{k}',2*fam(k)-.4)
    for k in K.N:
        for t in('wt','wg','ct','wf'): add(f'num:{t}:{k}',2*fam(k)-.6)
    for k in K.F:
        for t in('ch','mv','fi'): add(f'num:{t}:{k}',2*fam(k)-.6)
    for k in Y.B: add(f'story:{k}',20)
# topics of one kind that a year needs: (format, us) -> how many, and how often one person may turn up in it
NEED={('duel',0):265,('duel',1):130,('clubwar',0):180,('clubwar',1):36,('goatrace',0):165,('goatrace',1):72,('guess',0):148,('guess',1):56,('top',0):200,('top',1):80,('number',0):185,('number',1):72,('story',0):80,('story',1):60}
CAP={'duel':8,'clubwar':11,'goatrace':13,'number':3,'top':99,'guess':1,'story':9}
def main():
    cands()
    for t in ' '.join(FIRST).split():   # the same pair the other way round is the same film
        q=t.split(':')
        if q[0] in('duel','club'): C.pop(f'{q[0]}:{q[2]}:{q[1]}',None)
    ok={};n=0;bad={}
    kind=lambda t:{'duel':'duel','club':'clubwar','race':'goatrace','guess':'guess','story':'story','top':'top','rank':'top','num':'number'}[t.split(':')[0]]
    first=' '.join(FIRST).split();order=first+sorted((t for t in C if t not in first),key=lambda t:-C[t]-R.random()*1.2);cnt={};use={}
    for t in order:
        f0=kind(t);main_=[x for x in t.split(':')[1:] if x] if f0!='goatrace' else t.split(':')[2].split('-')
        if f0=='number': main_=[t.split(':')[2]]
        if t not in first:
            if all(cnt.get((f0,u),0)>=NEED[f0,u] for u in(0,1)): continue
            if f0 in('duel','clubwar','goatrace','number') and any(use.get((f0,x),0)>=CAP[f0]*(1.6 if x in('messi','ronaldo','mbappe','lebron','jordan','brady') else 1) for x in main_): continue
        try: f=Q.build(t);e=check.film(f)
        except Exception as x: bad[t]=type(x).__name__+' '+str(x)[:70];continue
        if e: bad[t]=str(e)[:120];continue
        us=int(f['sport']!='soccer');k=(f0,us)
        if t not in first and cnt.get(k,0)>=NEED[k]: continue
        cnt[k]=cnt.get(k,0)+1
        for x in main_: use[f0,x]=use.get((f0,x),0)+1
        who=[x for x in dict.fromkeys(list(f['clubs'] or f['who'])) if not x[:3] in('rv_','mt_','gk_') and x not in('coach','fan')] if f0 not in('number',) else main_
        if f0=='story': who=[x for x in Y.B[t[6:]]['who'] if x in P.P or x in U.P or x in K.C][:2] or [t[6:]]
        ok[t]=dict(t=t,format=f['format'],sport='mixed' if f0=='duel' and Q.sport(main_[0])!=Q.sport(main_[1]) else f['sport'],who=who[:5],text=((f"Guess the player from clues: {Q.full(main_[0])}." if f0=='guess' else f['caption']['title'])+f" Hook: {f['hook'].capitalize()}")[:220],s=C.get(t,20),us=us)
    miss=[t for t in first if t not in ok]
    print('usable',len(ok),cnt,'first missing',{t:bad.get(t) for t in miss});json.dump(bad,open('/tmp/bad.json','w'),indent=0)
    # ---------- the calendar: no format twice a day, at most one US entry (two on some weekends), nobody two days in a row
    per=[4,3,4,3,4];left={k:v for k,v in ok.items()};out=[];prev=set();tot=sum(per[d%5] for d in range(DAYS))
    for d in range(1,DAYS+1):
        want=per[(d-1)%5];day=[];fm=set();today=set();us=0
        if d<=len(FIRST):
            for t in FIRST[d-1].split():
                x=left.pop(t,None)
                if x and x['format'] not in fm: day.append(x);fm.add(x['format']);today|=set(x['who']);us+=x['us']
        while len(day)<want:
            rest=len(out)+len(day);best=None;pool={}
            for x in left.values(): pool[x['format'],x['us']]=pool.get((x['format'],x['us']),0)+1
            for x in left.values():
                if x['format'] in fm or set(x['who'])&(today|prev) or us and x['us']: continue
                share=pool[x['format'],x['us']]/max(1,NEED[x['format'],x['us']]);v=x['s']*.35+9*share+(3 if x['us'] and not us else 0)*(1 if d%7 else 0)+zlib.crc32((x['t']+str(d)).encode())%100/100
                if best is None or v>best[0]: best=(v,x)
            if not best: break
            x=best[1];left.pop(x['t']);day.append(x);fm.add(x['format']);today|=set(x['who']);us+=x['us']
        if len(day)<want: print('day',d,'has only',len(day))
        for x in day: out.append({**{k:x[k] for k in('t','format','sport','who','text')},'d':d})
        prev=today
    res=sorted(left.values(),key=lambda x:-x['s'])[:RES*2];seen={};R2=[]
    for x in res:
        if seen.get(x['format'],0)<RES//4: seen[x['format']]=seen.get(x['format'],0)+1;R2.append({k:x[k] for k in('t','format','sport','who','text')})
    json.dump(out+R2[:max(RES,len(R2))],open(f'{Q.HERE}/plan.json','w'),ensure_ascii=False,indent=0)
    print('planned',len(out),'reserve',len(R2),'US share',round(sum(x['sport']!='soccer' for x in out)/len(out),3))

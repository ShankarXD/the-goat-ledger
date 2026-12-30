"""The reels: what to compare, tell or guess, and how. Numbers are fetched when a reel is made.
topics.py list                      every planned topic as JSON (offline, fast)
topics.py make <topic> <film>       out/<film>.json with live, checked data (env ENTRY_NO = number of the entry)
topics.py fresh                     once every morning: new films about what is hot (fresh.py)
topics.py plan                      builds plan.json
topic ids: duel:a:b  club:a:b  race:<what>:a-b-c-d  guess:a  story:<name>  top:<list>  rank:<what>:a-b-c-d-e  num:<what>:a"""
import json,os,re,sys,random,zlib,itertools,datetime
import sources as S,players as P,us as U,clubs as K,metrics as M,words as W
HERE=os.path.dirname(os.path.abspath(__file__));M=M.M;SAME=__import__('metrics').SAME
class Drop(Exception): pass
isP=lambda k:k in P.P;isU=lambda k:k in U.P;isC=lambda k:k in K.C or k in K.N or k in K.F
sport=lambda k:'soccer' if isP(k) or k in K.C or k in K.N else K.F[k][4] if k in K.F else U.sport(k) if isU(k) else X[k]['sport']
woman=lambda k:P.woman(k) if isP(k) else U.woman(k) if isU(k) else False
def look(k): return P.look(k) if isP(k) else U.look(k) if isU(k) else K.look(k) if isC(k) else dict(X[k])
def fame(k): return P.fame(k) if isP(k) else U.fame(k) if isU(k) else K.fame(k)
def call(k):
    """how the voice says it"""
    if k in K.C: return K.C[k][2]
    if k in K.N: return {'n_us':'the USA','n_nl':'the Netherlands'}.get(k,K.N[k][2])
    if k in K.F: return K.F[k][2]
    return W.name(look(k)['n'])
def full(k): l=look(k);return l.get('full') or l.get('from')
def stats(k): return P.stats(k) if isP(k) else U.stats(k) if isU(k) else K.stats(k)
def dom(*k):
    s={sport(x) for x in k}
    if isC(k[0]): return 'club' if k[0] in K.C else 'nation' if k[0] in K.N else 'team'
    if len(s)>1: return 'cross'
    if s=={'soccer'}: return 'women' if woman(k[0]) else 'soccer'
    if s=={'nba'}: return 'wnba' if woman(k[0]) else 'nba'
    return s.pop()
def cross(k,q):
    s=sport(k);p=q.get('path') or [];y=min((x[1] for x in p),default=None)
    return dict(cht=q.get('lg') if s=='soccer' else q.get('ch') if s in('nba','nfl') else None,aw=q.get('bo') if s=='soccer' else q.get('mvp') if s in('nba','nfl') else None,fol=folk(k),ol=q.get('ol') or 0,ht=q.get('ht'),yr=y)
def folk(k):
    try: T=S.saved('lists','us',U.lists,U.grow)['fol']
    except Exception: return None
    return T.get({'neymar':'Neymar'}.get(k,full(k)))
def values(k,d):
    q=stats(k);q={a:int(v) if isinstance(v,float) and v==int(v) and a not in('ht','gpg','ppg') else v for a,v in q.items()};return cross(k,q) if d=='cross' else q
OLD=lambda d,t:M[d][t][5]=='old'
# ---------- films
def film(fmt,sp,title,hook,ask,who,clubs,beats,cap): return dict(format=fmt,sport=sp,title=title,hook=hook,ask=ask,who={k:look(k) for k in who},clubs={k:look(k) for k in clubs},beats=beats,caption=cap)
up=lambda s:re.sub(r'([.!?] )([a-zà-ž])',lambda m:m[1]+m[2].upper(),W.cap(s))
beat=lambda kind,say='',**d:dict(kind=kind,say=up(say),**d)
CAPQ=["Which number surprised you most?","Who did you have on top?","Did you see that coming?","Fair result, or are we missing a stat?","What would you have picked?"]
TAG={'soccer':['#soccer','#football'],'nba':['#nba','#basketball'],'nfl':['#nfl','#americanfootball'],'boxing':['#boxing','#heavyweight'],'tennis':['#tennis','#grandslam'],'mixed':['#sports','#goat']}
def tags(sp,names,more=()):
    L=[*TAG[sp][:2],*['#'+re.sub(r'[^0-9a-zA-ZÀ-ž]','',n).lower() for n in names if n],*more,'#sportshistory','#goat','#sportstrivia'];return ' '.join(list(dict.fromkeys(L))[:5])
def lowc(l):
    """a label as it stands in a sentence: World Cups, NFL MVPs"""
    l=l.lower()
    for x in "NBA NFL MVPs MVP WNBA MLS World Cups World Cup|Super Bowls Super Bowl|Champions Leagues Champions League|Ballon d'Ors Ballon d'Or|European Cups European Cup|US Open Cups US Opens|Europa Leagues Grand Slam|Pro Bowls French Opens Australian Opens Wimbledons Olympic Instagram Libertadores La Liga|Club World Cups UEFA Super Cups Premier League".replace('|',' ').split(' '):
        if x.lower() not in('cups','cup','leagues','league','bowls','bowl','open','opens','la','super','world','club','grand','slam','pro','us'): l=re.sub(rf"\b{re.escape(x.lower())}\b",x,l)
    for x in("World Cup","Super Bowl","Champions League","European Cup","US Open","Europa League","Grand Slam","Pro Bowl","La Liga","Super Cup","Premier League","MLS Cup"): l=re.sub(rf"\b{x}",x,l,flags=re.I)
    return W.cap(l)
def caption(sp,title,text,q,names,more=()): return dict(title=title[:95],text=f'{title}\n\n{text}\n\n{q}\n\nNumbers: Wikipedia, {datetime.date.today():%B %Y}.',tags=tags(sp,names,more))
# ---------- duel and club war
def score(V,A,B,d):
    """rounds that can be played: [(key, winner 0/1)]. Ties are left out"""
    o=[]
    for t,(lab,sub,fmt,w,sy,kind) in M[d].items():
        a,b=A.get(t),B.get(t)
        if a is None or b is None or a==b or fmt in('r','r1') and abs(a-b)<.02*max(a,b) or t=='ht' and abs(a-b)<.02: continue
        if W.shown(a,fmt)==W.shown(b,fmt): continue
        o.append((t,int(b<a if OLD(d,t) else b>a)))
    return o
def pick(o,d,R,n=5):
    """the side that leads on more of all the numbers wins, but only 3 to 2, and the last round decides. None if it was never close"""
    w=lambda t:M[d][t][3];sides=[[t for t,s in o if s==i] for i in(0,1)];lead=lambda i:(len(sides[i]),sum(map(w,sides[i])));win=0 if lead(0)>=lead(1) else 1;need=(n+1)//2
    def best(L,m,ban=()):
        o=[]
        for t in sorted(L,key=lambda t:-w(t)-R.random()*1.1):
            if len(o)<m and not any(len(s&{*o,*ban,t})>1 and t in s for s in SAME): o.append(t)
        return o
    u=best(sides[win],need);l=best(sides[1-win],need-1,u)
    if len(l)<need-1: l=(l+[t for t in sorted(sides[1-win],key=lambda t:-w(t)) if t not in l])[:need-1]   # few numbers: two related ones are better than no film
    if len(u)<need: u=best(sides[win],need)+[t for t in sorted(sides[win],key=lambda t:-w(t)) if t not in best(sides[win],need)][:need-len(u)]
    if len(u)<need or len(l)<need-1: return None
    last=max(u,key=lambda t:w(t)+.4*R.random());u.remove(last)
    if n==5: q=R.choice([[l[0],u[0],l[1],u[1]],[u[0],l[0],u[1],l[1]],[l[0],u[0],u[1],l[1]],[u[0],l[0],l[1],u[1]],[u[1],l[1],l[0],u[0]]])
    else: q=R.choice([[l[0],u[0]],[u[0],l[0]]])
    return win,q+[last]
HK=[("ONLY ONE CAN WIN","{A} or {B}? Five rounds, and it goes down to the very last one."),("5 ROUNDS. 1 WINNER.","{A} against {B}. No opinions today, only numbers."),("WHO HAS BIGGER NUMBERS?","Everybody has an opinion on {A} and {B}. The numbers have one too."),("LET'S SETTLE THIS","{A} or {B}? Pick one now. No changing your mind later."),("IT GETS VERY CLOSE","{A} against {B}. I promise, you will not know the winner until the end."),("WHO WINS THE LAST ROUND?","{A}, {B}, and a fight that is decided in the last second."),("PICK ONE. RIGHT NOW.","Quick, {A} or {B}? Lock it in, because it gets tight."),("NUMBERS DON'T LIE","Put {A} next to {B}, open the book, and hold your breath."),("ONE NAME GOES DOWN","Two names, one golden page. {A} or {B}, only one gets written down."),("THE LAST NUMBER HURTS","I looked up {A} and {B}, and the last number is the mean one."),("SAY A NAME NOW","Say it out loud before I start. {A} or {B}?"),("4 ROUNDS. STILL TIED.","After four rounds, {A} and {B} are tied. Guess what comes fifth."),("WHO BLINKS FIRST?","{A} walks out. {B} walks out. The book opens."),("ONE ROUND DECIDES IT","If you take away one number, {A} and {B} are perfectly even."),("CLOSER THAN YOU THINK","You think {A} against {B} is easy? Watch the score."),("BAR FIGHT, SETTLED","This is the {A} and {B} talk from every bar in town, but with numbers."),("WHICH SIDE ARE YOU ON?","Left side {A}, right side {B}. Where are you standing?"),("NOBODY RUNS AWAY WITH IT","{A} scores, {B} answers. It goes like this all the way."),("WHO WAS REALLY BETTER?","{A} or {B}? Dads and sons have been fighting over this for years.")]
HC=[("WHICH CLUB IS BIGGER?","{A} or {B}? Two giants, five rounds, one page in the book."),("ONLY ONE IS BIGGER","{A} against {B}. Pick your side before the first number falls."),("WHO HAS THE FULLER SHELF?","Open the trophy rooms of {A} and {B}. Somebody is about to be very quiet."),("5 ROUNDS. 1 WINNER.","{A} against {B}, and it is decided on the last page."),("THIS WILL HURT SOMEBODY","{A} or {B}? One half of the comments will not like this."),("SHOW ME THE TROPHIES","{A} says history. {B} says history too. Fine, show me the trophies."),("ONE SHELF IS HEAVIER","Two trophy shelves, {A} and {B}. One of them is heavier, but only just."),("TWO ALL. THEN WHAT?","{A} and {B} are even after four rounds. Then it gets loud."),("PICK A SCARF","Pick a scarf, {A} or {B}, and do not take it off before the end."),("WHO OWNS THE HISTORY?","{A} and {B}. All of their history in thirty seconds.")]
HN=[("WHICH COUNTRY IS BIGGER?","{A} against {B}. Forget the last game, we take all of history."),("ONLY ONE FLAG WINS","{A} or {B}? Five rounds, and it stays close until the end."),("WHO OWNS THE WORLD CUP?","{A}, {B}, and almost a hundred years of World Cups."),("FLAGS UP. WHO WINS?","{A} against {B}. Say your flag out loud. Here we go.")]
HT=[("WHO HAS MORE HISTORY?","{A} or {B}? Forget this season. We take all of history."),("ONE CITY WILL BE LOUD","{A} against {B}. Five rounds, and the last one decides."),("PICK YOUR TEAM","{A} or {B}? Say it out loud. No switching.")]
SPEC={('messi','ronaldo'):("STILL FIGHTING ABOUT THIS?","Messi or Ronaldo? Twenty years of arguing, five numbers, one page."),('lebron','jordan'):("JORDAN OR LEBRON?","Jordan or LeBron? Every barbershop in America has an answer. Here are the numbers."),('maradona','pele'):("THE FIRST BIG QUESTION","Before Messi and Ronaldo, the whole world fought about these two."),('haaland','mbappe'):("WHO OWNS THE NEXT DECADE?","Mbappé or Haaland? The two heirs, and only one page for them."),('n_ar','n_br'):("THE BIGGEST RIVALRY?","Argentina or Brazil? One border, two colors, and no polite answers."),('n_en','n_us'):("WHO INVENTED IT BETTER?","USA or England? One gave us the game. The other gave it a new name."),('messi','pele'):("OLD KING OR NEW KING?","Pelé had three World Cups. Messi has everything else. Or does he?"),('maradona','messi'):("ARGENTINA CAN'T DECIDE","Two number tens, one country, and a question that ruins dinners."),('barca','real'):("ONLY ONE CAN BE KING","Barcelona or Real Madrid? Half the planet just picked a side."),('brady','mahomes'):("CAN HE CATCH BRADY?","Tom Brady is done. Patrick Mahomes is not. How big is the gap?"),('ali','tyson'):("ALI OR TYSON?","Ali or Tyson? Your uncle has a strong opinion on this."),('messi','mbappe'):("KING VS THE HEIR","Messi against the man who took his record. Who has the bigger book?"),('curry','lebron'):("4 RINGS EACH. NOW WHAT?","LeBron or Curry? Both have four rings, so we need other numbers."),('n_mx','n_us'):("DOS A CERO?","USA or Mexico? This one gets loud in every backyard."),('celtics','lakers'):("LAKERS OR CELTICS?","Lakers or Celtics? The oldest fight in basketball, settled in five numbers."),('djokovic','federer'):("BEAUTY OR NUMBERS?","Federer or Djokovic? The heart says one name, the book says another. Maybe."),('graf','serena'):("SERENA OR STEFFI?","Serena or Steffi? Two queens, and only one throne."),('lebron','messi'):("MESSI OR LEBRON?","Different ball, same crown. Messi against LeBron."),('amorgan','marta'):("USA OR BRAZIL?","Alex Morgan or Marta? Two queens, one page."),('hamm','wambach'):("WHO IS THE USA'S QUEEN?","Mia Hamm or Abby Wambach? Three hundred goals between them.")}
SPEC[('mancity','manutd')]=("RED OR BLUE?","One city, two religions. Red or blue?");SPEC[('boca','river')]=("BOCA OR RIVER?","Boca or River? In Buenos Aires this question can end friendships.");SPEC[('inter','milan')]=("SAME CITY, SAME STADIUM","Milan or Inter? They share a stadium. They share nothing else.")
SPEC[('jordan','kobe')]=("TEACHER OR STUDENT?","Kobe studied every move of Jordan. Did he pass him anywhere?");SPEC[('jordan','messi')]=("GOAT VS GOAT","Six rings against a World Cup. Jordan and Messi, side by side.");SPEC[('brady','lebron')]=("KING OR THE GOAT?","LeBron or Tom Brady? America's two kings on one page.")
PRE5=["Two all. The last page decides.","Two all!","It is two to two. Everything on this one.","Two all! Last round.","Tied, two to two. Here it comes."]
def duel(a,b,R,V):
    d=dom(a,b);A,B=values(a,d),values(b,d);club=isC(a);o=score(V,A,B,d)
    if club and a in K.C and b in K.C:
        try: h=K.h2h(a,b)
        except Exception: h=None
        if h and h[0]!=h[1]: A['h2h'],B['h2h']=h;o.append(('h2h',int(h[1]>h[0])))
    r=pick(o,d,R)
    n=5
    if not r and d=='cross': r=pick(o,d,R,3);n=3
    clear=False
    if not r and tuple(sorted((a,b))) in SPEC:   # the pairs everybody asks for are shown even when the book has a clear answer: four to one
        s=[[t for t,x in o if x==i] for i in(0,1)];win=int(len(s[1])>len(s[0]));L_=sorted(s[1-win],key=lambda t:-M[d][t][3]);u=[]
        for t in sorted(s[win],key=lambda t:-M[d][t][3]):
            if len(u)<4 and not any(t in z and z&set(u) for z in SAME): u.append(t)
        u+=[t for t in sorted(s[win],key=lambda t:-M[d][t][3]) if t not in u][:4-len(u)]
        if len(u)==4 and L_: r=(win,[u[3],L_[0],u[2],u[1],u[0]]);clear=True
    if not r: raise Drop('never close, or not enough numbers')
    win,q=r;w=(a,b)[win];na,nb=call(a),call(b);sc=[0,0];L=[]
    h=SPEC.get(tuple(sorted((a,b)))) or R.choice((HN if a in K.N else HT if a in K.F else HC) if club else [x for x in HK if len(x[1])])
    if not h[1].startswith(('Dads',)) and woman(a) and 'Dads' in h[1]: h=HK[0]
    if n==3: h=(h[0].replace('5 ROUNDS','3 ROUNDS'),h[1].replace('Five rounds','Three rounds').replace('five rounds','three rounds').replace('five numbers','three numbers'))
    L.append(beat('hook',W.cap(h[1].format(A=na,B=nb)),text=h[0],**({'clubs':[a,b]} if club else {'who':[a,b]})))
    if n==3:
        for k in(a,b): L.append(beat('intro',W.cap(intro(k,V)),**{'club' if club else 'who':k},line=line(k)))
    for i,t in enumerate(q):
        lab,sub,fmt,_,sy,kind=M[d][t];x,y=A[t],B[t];v=int(y<x if kind=='old' else y>x);sc[v]+=1;hi,lo=((a,x),(b,y)) if v==0 else ((b,y),(a,x));say=V(sy)
        if '.' not in say[-2:]: say+='.'
        if d=='cross' and t=='aw': sub="BALLON D'OR / MVP"
        L.append(beat('duel',(('' if clear else V(PRE5)+' ' if n==5 else 'One all. Last round. ') if i==len(q)-1 else '')+say+' '+plural(W.cap(W.result(V,call(hi[0]),call(lo[0]),hi[1],lo[1],fmt,kind,x,y)),a,b),label=lab,sub=sub,a=dict(k=a,v=x,txt=W.shown(x,fmt)),b=dict(k=b,v=y,txt=W.shown(y,fmt)),win='ab'[v],score=list(sc)))
    los=(a,b)[1-win];nw=call(w);sc_=sorted(sc,reverse=True);s2=f'{sc_[0]} ROUNDS TO {sc_[1]}'
    L.append(beat('verdict',V(["{s}! This page is not close. {w}.","{s}. {w}, and it is loud and clear."] if clear else ["{s}. This page belongs to {w}.","{s}. {w} goes into the Ledger.","By one round! The book writes down {w}.","{s}. The numbers say {w}."],s=W.cap(W.A[sc_[0]]+' to '+W.A[sc_[1]]),w=nw),win=w,score=sc,line=s2));L[-1]['say']=plural(L[-1]['say'],w)
    q_=R.choice([("DO YOU AGREE?","So, do you agree with the book?"),("WHICH ROUND SURPRISED YOU?","Which round surprised you?"),("WHO SHOULD COME NEXT?",f"And who should face {nw} next?"),("WHAT DID WE FORGET?","Which number did we forget?")]+([] if club else [("WHO IS YOUR NUMBER ONE?","So, who is your number one?")]))
    L.append(beat('ask',q_[1],text=q_[0]));sp='mixed' if d=='cross' else sport(a);k0=M[d][q[-1]]
    lb=', '.join(lowc(M[d][t][0]) for t in q)
    return film('clubwar' if club else 'duel',sport(b) if d=='cross' and sport(a)=='soccer' else sport(a),f"{look(a)['n']} VS {look(b)['n']}",h[0],q_[0],[] if club else [a,b],[a,b] if club else [],L,caption(sp,f'{W.cap(full(a) if not club else na)} vs {W.cap(full(b) if not club else nb)}: who has the bigger numbers?',f'{W.W(n).capitalize()} rounds: {lb}. '+('' if clear else f'It is {n//2}-{n//2} before the last one.'),q_[1].replace('So, ','').replace('And ','').capitalize() if q_[1][:2] in('So','An') else q_[1],[W.name(look(a)['n']),W.name(look(b)['n'])]))
def plural(s,*ks):
    for k in ks:
        if k in K.F and k!='washington': s=W.many(s,K.F[k][2])
    return s
def line(k):
    if isP(k): return P.COUNTRY[P.P[k][3]].upper()
    if isU(k): return {'nba':'WNBA' if woman(k) else 'NBA','nfl':'NFL','tennis':'TENNIS','boxing':'BOXING'}[sport(k)]
    if isC(k): s=look(k).get('since');return f'SINCE {s}' if s else 'NATIONAL TEAM'
    return ''
def intro(k,V):
    import clues
    pg=(P.P.get(k) or U.P.get(k) or [0,0,''])[2]
    try: f=clues.fact(k,pg)
    except Exception: f=None
    return f"{full(k)}. "+(f[1] if f and W.count(f[1])<14 else '') if f else full(k)+'.'
def color(s,k,V):
    """adds the famous fact of the winner to the last line"""
    if not(isP(k) or isU(k)): return s
    x=intro(k,V);x=x[len(full(k))+2:];return s+(' '+x if x and W.count(s+x)<21 else '')
# ---------- race
RACE=dict(cg=('CLUB GOALS','ALL COMPETITIONS','goals','WHO GETS THERE FIRST?'),ig=('GOALS FOR COUNTRY','SENIOR NATIONAL TEAM','goals for country','WHO SCORED FASTER?'),pts=('NBA POINTS','REGULAR SEASON, ROUNDED','points','WHO SCORED FASTER?'),ptd=('TOUCHDOWN PASSES','REGULAR SEASON','touchdown passes','WHO THREW THEM FASTER?'),pyd=('PASSING YARDS','REGULAR SEASON','passing yards','WHO THREW FARTHER?'),ryd=('RUSHING YARDS','REGULAR SEASON','rushing yards','WHO RAN FASTER TO THE TOP?'),cyd=('RECEIVING YARDS','REGULAR SEASON','receiving yards','WHO CAUGHT MORE?'),gs=('GRAND SLAM TITLES','SINGLES','majors','WHO WON THEM FASTER?'),ko=('KNOCKOUTS','PROFESSIONAL','knockouts','WHO WAS THE FASTEST?'),lg=('LEAGUE TITLES','YEAR BY YEAR','titles','WHO TOOK OVER?'),uc=('EUROPEAN CUPS','YEAR BY YEAR','European Cups','WHO TOOK OVER EUROPE?'),wt=('WORLD CUPS','YEAR BY YEAR','World Cups','WHO TOOK OVER?'),ch=('CHAMPIONSHIPS','YEAR BY YEAR','rings','WHO TOOK OVER?'))
def years_of(k,w):
    import career as C
    def live():
        pg=(P.P.get(k) or U.P.get(k) or [0,0,0,0])[2]
        o=C.soccer(pg,{'cg':'club','ig':'country'}[w]) if w in('cg','ig') else C.nba(pg) if w=='pts' else C.nfl(pg,w) if w in('ptd','pyd','ryd','cyd') else C.majors(re.sub(r'\s*\(.*','',pg),woman(k)) if w=='gs' else C.boxing(pg,'ko') if w=='ko' else K.titles(k,w)
        q=stats(k) if not isC(k) else {};n=sum(o.values());ref={'ig':'ig','pts':'pts','ptd':'ptd','pyd':'pyd','ryd':'ryd','cyd':'cyd','gs':'gs','ko':'ko'}.get(w);r=q.get(ref) if ref else None
        if r and not(.97*r<=n<=1.005*r+1) and not(w=='pts' and .9*r<=n<=1.01*r): raise ValueError(f'{k} {w}: the years give {n}, the page says {r}')
        return {str(y):v for y,v in o.items()}
    def check(a,b,age):
        if any(b.get(y,0)<v-(30 if w=='pts' else 0) for y,v in a.items() if int(y)<datetime.date.today().year-1): raise ValueError('an old season got smaller')
        return b,b
    return {int(y):v for y,v in S.saved('years',f'{k}.{w}',live,check).items()}
def race(w,ks,R,V):
    lab,sub,noun,hk=RACE[w];club=isC(ks[0]);D={k:years_of(k,w) for k in ks};now=datetime.date.today().year
    if club:
        y0=min(min(d) for d in D.values());y0-=1;pts=[y for y in range(y0,now+1)];ser={k:[sum(v for y,v in D[k].items() if y<=t) for t in pts] for k in ks}
        keep=[i for i in range(len(pts)) if i in(0,len(pts)-1) or any(ser[k][i]!=ser[k][i-1] for k in ks)]
        while len(keep)>20: keep=[keep[0]]+keep[1:-1][::2]+[keep[-1]] if len(keep)>38 else [keep[0]]+[x for j,x in enumerate(keep[1:-1]) if j%3!=1]+[keep[-1]]
        times=[pts[i] for i in keep];ser={k:[v[i] for i in keep] for k,v in ser.items()}
    else:
        B={}
        for k in ks:
            b=stats(k).get('born')
            if not b: raise Drop('no birth date '+k)
            B[k]=b[0]
        last={k:max(y for y in D[k] if y<=now)-B[k] for k in ks};first={k:min(y for y,v in D[k].items() if v)-B[k] for k in ks}
        act=[k for k in ks if max(D[k])>=now-1];end=min([last[k] for k in act] or [max(last.values())]) if act else min(max(last.values()),40)
        beg=min(first.values());times=list(range(beg-1,end+1));ser={k:[sum(v for y,v in D[k].items() if y-B[k]<=t and y<=now) for t in times] for k in ks}
        if len(times)<5: raise Drop('too short a race')
        while len(times)>20: cut=[i for i in range(len(times)) if i%2==(len(times)-1)%2 or i==0];times=[times[i] for i in cut];ser={k:[v[i] for i in cut] for k,v in ser.items()}
    if w=='pts': ser={k:[round(x,-2) for x in v] for k,v in ser.items()}
    fin={k:v[-1] for k,v in ser.items()};o=sorted(ks,key=lambda k:-fin[k])
    if fin[o[0]]==fin[o[1]]: raise Drop('the race ends in a tie')
    lead=[max(ks,key=lambda k:ser[k][i]) if len({ser[k][i] for k in ks})>1 and sorted(ser[k][i] for k in ks)[-1]>sorted(ser[k][i] for k in ks)[-2] else None for i in range(len(times))]
    ch=[i for i in range(3,len(times)-2) if lead[i] and lead[i]!=o[0]];cut=ch[-1] if ch else max(3,round(len(times)*.45));cut=min(max(cut,3),len(times)-3);ld=lead[cut]
    txt=lambda v:f'{v:,}'+(' PTS' if w=='pts' else '');n=len(ks);cnt={3:'Three',4:'Four',5:'Five'}.get(n,'Two')
    names=[call(k) for k in ks];fav=sorted(ks,key=lambda k:-fame(k))
    hs=V(["{c} legends, one race. Pick your runner now.","{x}, {y}, and a race through the years. Who gets there first?","Same age, same track. {x} or {y}, who was faster?" if not club else "Year by year. {x} or {y}, who took over?","Put {x} and {y} on one track and press play."],c=cnt,x=call(fav[0]),y=call(fav[1])) if not club else V(["{x} or {y}? Watch who takes over, year by year.","Press play on history. {x}, {y}, and a very long race."],x=call(fav[0]),y=call(fav[1]))
    sub2=sub if club else 'BY AGE' if w!='pts' else 'BY AGE, ROUNDED'
    at=lambda i:(f'In {W.Y(times[i])}' if club else f'At {W.W(times[i])}')
    s1=(f"{at(cut)}, {call(ld)} is in front." if ld else f"{at(cut)}, it is wide open.");second=o[1]
    s1=V(["And they are off!","Here we go.","Slow start, and then it explodes."])+' '+s1+' '+V(["Remember that.","But look behind.","Keep watching."])
    s2=(f"Now watch {call(o[0])}. " if ld and ld!=o[0] else f"Can anybody catch {call(o[0])}? ")+(f"{at(-1)}, " if not club else 'Today, ')+f"it is {W.said(fin[o[0]])} against {W.said(fin[second])}."
    s1,s2=plural(s1,*ks),plural(s2,*ks)
    b=[beat('hook',W.cap(hs),who=list(ks),text=hk if club or R.random()<.4 else R.choice(['SAME AGE. WHO LEADS?','SAME AGE. WHO IS FASTER?','WHO WAS FASTER?'])),beat('race',s1,label=lab,sub=sub2,times=times[:cut+1],series={k:v[:cut+1] for k,v in ser.items()},txt={k:txt(v[cut]) for k,v in ser.items()}),
       beat('race',s2,label=lab,sub=sub2,times=times[cut:],series={k:v[cut:] for k,v in ser.items()},txt={k:txt(v[-1]) for k,v in ser.items()}),
       beat('rank',V(["The final order. {l} last, {s} second, {a} on top.","Write it down. {s} is second, {a} is first.","And that is the finish. {a}, then {s}."],l=call(o[-1]),s=call(second),a=call(o[0])),label=lab,sub=(f'BY AGE {times[-1]}' if not club else f'UNTIL {times[-1]}'),rows=[dict(k=k,v=fin[k],txt=txt(fin[k])) for k in reversed(o)]),
       beat('verdict',V(["{a} wins the race. Into the Ledger.","The Ledger writes down {a}.","First across the line, {a}."],a=call(o[0])),win=o[0],score=[fin[o[0]],fin[second]],line=f'{txt(fin[o[0]])} {noun.upper()}'[:26] if w!='pts' else f'{fin[o[0]]:,} POINTS')]
    q=R.choice([("WHO DID YOU PICK?","Be honest. Who did you pick at the start?"),("WHO IS MISSING HERE?","Who is missing on this track?"),("WHO WINS IN FIVE YEARS?","And who wins this race in five years?") if any(not club and max(D[k])>=now-1 for k in ks) else ("DID YOU SEE THAT COMING?","Did you see that coming?")])
    b.append(beat('ask',q[1],text=q[0]));sp=sport(ks[0])
    f=film('goatrace',sp,{'cg':'THE GOAL RACE','ig':'THE COUNTRY RACE','pts':'THE SCORING RACE','ko':'THE KNOCKOUT RACE','gs':'THE GRAND SLAM RACE'}.get(w,'THE TITLE RACE' if club else 'THE RECORD RACE'),hk,q[0],ks,[],b,caption(sp,f"{', '.join(W.cap(x) for x in names[:-1])} or {W.cap(names[-1])}: who was faster?",f"{lowc(lab)} "+(f'at the same age, up to {times[-1]}.' if not club else f'year by year, from {times[0]} to {times[-1]}.')+(' Club goals in all competitions, season by season.' if w=='cg' else ''),q[1],[W.name(look(k)['n']) for k in fav[:2]]))
    if club: f['who']={k:runner(k) for k in ks}
    return f
def runner(k):
    """a club or country in a race is a player in its shirt"""
    l=look(k);return dict(n=l['n'],full=full(k),no='',kit=l['kit'],sk=2,hair='crop',hc='black',beard='',sport=sport(k),build='lean',role='f',f='m')
# ---------- guess
NOBO={'CR Flamengo':'flamengo'}
CK=dict(l.split('|') for l in '''Le Mans|#a5161d #f2c21a #f2c21a #a5161d plain
Guingamp|#c8202f #17181c #17181c #c8202f plain
Monaco|#c8202f #ffffff #ffffff #c8202f halves
Lille|#c8202f #1c2c5e #1c2c5e #c8202f plain
Rennes|#c8202f #17181c #17181c #c8202f plain
Lens|#f5c518 #c8202f #17181c #f5c518 plain
Nantes|#f5e04a #1f7a45 #1f7a45 #f5e04a plain
Bordeaux|#1c2c5e #ffffff #ffffff #1c2c5e plain
Saint-Étienne|#1f8a4c #ffffff #ffffff #1f8a4c plain
Caen|#1f4fa3 #c8202f #1f4fa3 #1f4fa3 stripes
Cannes|#c8202f #ffffff #ffffff #c8202f plain
Red Bull Salzburg|#f4f4f0 #c8202f #c8202f #f4f4f0 plain
RB Leipzig|#f4f4f0 #c8202f #c8202f #f4f4f0 plain
Schalke 04|#1f4fa3 #ffffff #ffffff #1f4fa3 plain
Hamburger SV|#f4f4f0 #c8202f #c8202f #1f4fa3 plain
VfB Stuttgart|#f4f4f0 #c8202f #f4f4f0 #f4f4f0 plain
Werder Bremen|#1f8a5a #ffffff #ffffff #1f8a5a plain
VfL Wolfsburg|#7ab648 #ffffff #ffffff #7ab648 plain
1. FC Kaiserslautern|#b5121b #ffffff #b5121b #b5121b plain
Borussia Mönchengladbach|#f4f4f0 #17181c #17181c #f4f4f0 plain
Southampton|#c8202f #ffffff #17181c #ffffff stripes
West Ham United|#7a1f3f #8ec5ea #ffffff #7a1f3f plain
Blackburn Rovers|#1f4fa3 #ffffff #ffffff #1f4fa3 halves
Birmingham City|#1f4fa3 #ffffff #ffffff #1f4fa3 plain
Fulham|#f4f4f0 #17181c #17181c #f4f4f0 plain
Sunderland|#c8202f #ffffff #17181c #17181c stripes
Barnsley|#c8202f #ffffff #ffffff #c8202f plain
Middlesbrough|#c8202f #ffffff #c8202f #c8202f plain
Parma|#f4f4f0 #17181c #f4f4f0 #f4f4f0 plain
Fiorentina|#5a2d82 #ffffff #5a2d82 #5a2d82 plain
Sampdoria|#1f4fa3 #ffffff #ffffff #1f4fa3 hoops
Bologna|#1c2c5e #c8202f #ffffff #1c2c5e stripes
Udinese|#f4f4f0 #17181c #17181c #f4f4f0 stripes
Real Sociedad|#f4f4f0 #1f4fa3 #ffffff #1f4fa3 stripes
Villarreal|#f7dc1f #1f3a8f #f7dc1f #f7dc1f plain
Zaragoza|#f4f4f0 #1f4fa3 #1f4fa3 #f4f4f0 plain
Mallorca|#c4152a #17181c #17181c #c4152a plain
Real Sporting|#c8202f #ffffff #1c2c5e #c8202f stripes
Vasco da Gama|#17181c #ffffff #17181c #17181c sash
Corinthians|#f4f4f0 #17181c #17181c #f4f4f0 plain
Cruzeiro|#1f4fa3 #ffffff #ffffff #1f4fa3 plain
Fluminense|#7a1f3f #1f7a45 #ffffff #ffffff stripes
Botafogo|#17181c #ffffff #17181c #17181c stripes
Internacional|#c4152a #ffffff #ffffff #c4152a plain
Grêmio|#3aa0dc #17181c #17181c #ffffff stripes
Atlético Mineiro|#17181c #ffffff #17181c #ffffff stripes
Independiente|#c4152a #ffffff #1c2c5e #c4152a plain
Racing Club|#8ec5ea #ffffff #17181c #17181c stripes
Newell's Old Boys|#c4152a #17181c #17181c #17181c halves
Rosario Central|#f5c518 #1f3a8f #1f3a8f #f5c518 stripes
Argentinos Juniors|#c4152a #ffffff #ffffff #c4152a plain
Dynamo Kyiv|#f4f4f0 #1f4fa3 #1f4fa3 #f4f4f0 plain
Malmö FF|#8ec5ea #ffffff #ffffff #8ec5ea plain
Groningen|#1f8a4c #ffffff #ffffff #1f8a4c plain
Heerenveen|#1f4fa3 #ffffff #ffffff #1f4fa3 stripes
Genk|#1f4fa3 #ffffff #1f4fa3 #1f4fa3 plain
Anderlecht|#5a2d82 #ffffff #ffffff #5a2d82 plain
Basel|#c4152a #1f3a8f #1f3a8f #1f3a8f halves
Al Nassr|#f5d21f #1f4fa3 #1f4fa3 #f5d21f plain
Al Ahli|#1f8a4c #ffffff #ffffff #1f8a4c plain
Al-Ittihad|#f5d21f #17181c #17181c #17181c stripes
Galatasaray|#a5161d #f0a51e #a5161d #17181c halves
Fenerbahçe|#f5d21f #1c2c5e #ffffff #f5d21f stripes
Molde|#1f4fa3 #ffffff #ffffff #1f4fa3 plain
Orlando City|#5a2d82 #f5d21f #5a2d82 #5a2d82 plain
New York Cosmos|#f4f4f0 #1f7a45 #f4f4f0 #f4f4f0 plain
Orlando Pride|#5a2d82 #ffffff #5a2d82 #5a2d82 plain
Portland Thorns|#17181c #c8202f #17181c #17181c plain
Washington Spirit|#17181c #c8202f #17181c #17181c plain'''.split('\n'))
def clubkit(n):
    n0=re.sub(r"\s*\(.*|\b(FC|CF|SC|AC|AS|FF|S\.?C\.?|F\.?C\.?)\b\.?",'',n).strip()
    for k,r in K.C.items():
        if re.fullmatch(r[6],n0) or n0 in(r[2],r[3]) or n0==re.sub(r'\b(FC|CF|F\.C\.|S\.L\.)\b\.?','',r[3]).strip(): return P.kit(r[4])
    for k,v in CK.items():
        if k==n0 or k in n0 and len(k)>6: return P.kit(v)
    return None
def short(n,m=22):
    n=re.sub(r"\s*\(.*|\s+(FC|CF|SC|FF)$|^(FC|AC|AS|SSC|SS|CF|CR|SE|CD|Sociedade Esportiva|Olympique de) ",'',n).replace('Los Angeles','LA').replace('Philadelphia / San Francisco','San Francisco').replace(' / <br />',' / ').strip()
    if '/' in n: n=n.split('/')[-1].strip()
    n=n.replace('Paris Saint-Germain','Paris SG').upper();n='AC MILAN' if n=='MILAN' else n;return n if len(n)<=m else n[:m].rsplit(' ',1)[0]
def span(a,b,sp): return f'{a}-{b}' if b and b!=a else f'{a}' if b else f'SINCE {a}'
def guess(k,R,V):
    import clues
    s=sport(k);q=stats(k);p=[x for x in q.get('path') or [] if x[0]];w=woman(k);He,he,his=('She','she','her') if w else ('He','he','his');C=[];pg=(P.P.get(k) or U.P[k])[2]
    try: sig=clues.fact(k,pg)
    except Exception: sig=None
    big=lambda n:max([K.fame(c) for c,r in K.C.items() if re.fullmatch(r[6],re.sub(r'\s+(FC|CF|F\.C\.)$','',n))]+[0]);hard=[];easy=[]
    if q.get('born'):
        y=q['born'][0];hard.append(('year',f'BORN {y}','',V([f"First clue. Born in {W.Y(y)}.",f"We start easy to say, hard to guess. Born in {W.Y(y)}.",f"{He} was born in {W.Y(y)}. That is all you get for now."]),None))
    seen=set();P2=[]
    for x in p:
        n=short(x[0])
        if n in seen or not n or re.search(r'\b(B|II|C|U\d\d|YOUTH|RESERVES|ATLÈTIC|CASTILLA)$',n): continue
        seen.add(n);P2.append(x)
    P2.sort(key=lambda x:(big(x[0]) if s=='soccer' else 0,-x[4] if s=='soccer' else 0))
    pl=[(('club',short(x[0]),span(x[1],x[2],s),V([f"{He} played for {short(x[0]).title().replace(' Fc',' FC').replace('Ac ','AC ').replace('Sg','SG').replace('Psv','PSV').replace('La ','LA ') if s=='soccer' else 'the '+x[0].split('/')[-1].replace('<br />','').strip()}.",f"In {W.Y(x[1])}, a new shirt. "+(short(x[0]).title().replace('Ac ','AC ').replace('Sg','SG').replace('Psv','PSV').replace('La ','LA ') if s=='soccer' else 'The '+x[0].split('/')[-1].replace('<br />','').strip())+'.']),clubkit(x[0]) if s=='soccer' else None)) for x in P2]
    if s=='soccer':
        c=P.COUNTRY[P.P[k][3]];nt=(q.get('nat') or [c])[-1];ig,ic=q.get('ig'),q.get('ic')
        sub=f'{ig} GOALS' if ig and ig>=15 else f'{ic} GAMES' if ic else ''
        ctry=('country',c.upper() if c!='United States' else 'USA',sub,(f"{W.cap(W.said(ig))} goals for {c if c not in('United States','Netherlands') else 'the '+c}." if ig and ig>=15 else f"{W.cap(W.said(ic))} games for {c if c not in('United States','Netherlands') else 'the '+c}."),P.kit(P.KIT[P.P[k][3]]))
        num=('number',P.P[k][4],f'{his.upper()} SHIRT',f"The number on {his} back, {W.W(int(P.P[k][4]))}.",None);tro=[]
        if q.get('wc'): tro.append(('trophy',f"{q['wc']} WORLD CUP"+('S' if q['wc']>1 else ''),'WON',f"World champion. {'Once' if q['wc']==1 else W.W(q['wc']).capitalize()+' times'}.",None))
        if q.get('bo'): tro.append(('trophy',f"{q['bo']} BALLON D'OR"+('S' if q['bo']>1 else ''),'WON',f"{W.cap(W.W(q['bo']))} Ballon d'Or{'s' if q['bo']>1 else ''}.",None))
        if q.get('uc') and not tro: tro.append(('trophy',f"{q['uc']} EUROPEAN CUP"+('S' if q['uc']>1 else ''),'WON',f"King of Europe. {W.cap(W.W(q['uc']))} time{'s' if q['uc']>1 else ''}.",None))
        if len(pl)>=3: C=hard+[pl[0],pl[1],ctry,pl[-1]]
        elif len(pl)==2: C=hard+[pl[0],num,ctry,pl[1]]
        else: C=hard+[num,ctry]+tro[:1]+pl
        if len(C)<5: C.insert(1,num)
        last=('text',sig[0],'',sig[1],None) if sig else (tro[0] if tro and tro[0] not in C else num if num not in C else None)
    else:
        tro=[];lgn='WNBA' if w else 'NBA'
        if s in('nba','nfl'):
            if q.get('pick'): hard.append(('number',f"PICK {int(q['pick'])}",'IN THE DRAFT',f"{W.cap(W.W(int(q['pick'])))}{'' if q['pick']>1 else ''} was {his} number on draft night." if q['pick']>1 else f"First pick of the whole draft. Everybody wanted {'her' if w else 'him'}.",None))
            if q.get('college'): hard.append(('text',short(q['college']),'COLLEGE',f"College? {q['college']}.",None))
            t='SUPER BOWL' if s=='nfl' else lgn+' TITLE'
            if q.get('ch'): tro.append(('trophy',f"{q['ch']} {t}"+('S' if q['ch']>1 else ''),'WON',f"{W.cap(W.W(q['ch']))} ring{'s' if q['ch']>1 else ''}.",None))
            if q.get('mvp'): tro.append(('trophy',f"{q['mvp']} MVP AWARD"+('S' if q['mvp']>1 else ''),'REGULAR SEASON','One MVP trophy.' if q['mvp']==1 else W.cap(W.W(q['mvp']))+' MVP trophies.',None))
            sh=[('number',look(k)['no'],f'{his.upper()} JERSEY',f"The number on {his} jersey, {W.W(int(look(k)['no'])) if look(k)['no']!='0' else 'zero'}.",None)]
            C=hard[:3]+(pl[:1] if len(pl)>1 else [])+tro[:1]+(tro[1:] if len(pl)<2 else [])+pl[-1:]
            if len(C)<5: C=C[:-1]+sh+C[-1:]
        else:
            h=q.get('ht')
            if h: hard.append(('text',W.shown(h,'h').replace('"',''),'TALL',f"{W.cap(W.said(h,'h'))} tall.",None))
            if s=='tennis':
                if q.get('ti'): tro.append(('trophy',f"{int(q['ti'])} TITLES",'SINGLES',f"{W.cap(W.said(q['ti']))} singles titles.",None))
                if q.get('wk'): tro.append(('number',f"{q['wk']} WEEKS",'AT NUMBER ONE',f"{W.cap(W.said(q['wk']))} weeks at number one.",None))
                m=max(('ao','fo','wi','uo'),key=lambda x:q.get(x) or 0);nn=dict(ao='AUSTRALIAN OPEN',fo='FRENCH OPEN',wi='WIMBLEDON',uo='US OPEN')[m];n_=q.get(m)
                if n_: tro.append(('trophy',f"{n_} X {nn}",'SINGLES',f"{W.cap(W.W(n_))} time{'s' if n_>1 else ''} champion at {dict(ao='the Australian Open',fo='the French Open',wi='Wimbledon',uo='the US Open')[m]}.",None))
            else:
                if q.get('wn'): tro.append(('number',f"{int(q['wn'])} WINS",'PROFESSIONAL',f"{W.cap(W.said(q['wn']))} wins as a professional.",None))
                if q.get('ko'): tro.append(('number',f"{int(q['ko'])} KNOCKOUTS",'PROFESSIONAL',f"{W.cap(W.said(q['ko']))} of them by knockout.",None))
                if q.get('ol'): tro.append(('trophy','OLYMPIC GOLD','',"And an Olympic gold medal.",None))
                if q.get('rc'): hard.append(('number',f"{q['rc']:g} INCHES",'REACH',f"Arms of {W.said(q['rc'],'i')}, from fingertip to fingertip.",None))
                if q.get('path') is not None and q.get('fi'): hard.append(('number',f"{int(q['fi'])} FIGHTS",'PROFESSIONAL',f"{W.cap(W.said(q['fi']))} professional fights.",None))
            C=hard+tro
        last=('text',sig[0],'',sig[1],None) if sig else None
    C=[c for c in C if c]
    if last:   # nothing may be said twice: PICK 199 and PICK 199, 7 SUPER BOWLS and 7 RINGS
        word=lambda x:{w.rstrip('S') for w in re.findall(r"[A-Z']{3,}|\d+",x.upper())}-{'THE','WON','AND','HIS','HER'};num_=lambda x:{w for w in re.findall(r'\d+',x)}
        same=lambda c:c is not last and (len(word(c[1])&word(last[1]))>=2 or any(len(w)>1 for w in num_(c[1]+c[2])&num_(last[1])));D_=[c for c in C if not same(c)]
        if len(D_)<4:last=None
        else: C=D_
    if last:
        if last in C: C.remove(last)
        C=C[:5]+[last]
    C=C[:6]
    if len(C)<5: raise Drop('not enough clues')
    he_='HER' if w else 'HIM';hk=R.choice([(f'CAN YOU NAME {he_}?',f"You know this {'woman' if w else 'man'}. Say the name before the lights come on."),('WHO AM I?',"Somebody stands in the dark. Every clue gives a little more light."),('6 CLUES. 1 NAME.' if len(C)==6 else '5 CLUES. 1 NAME.',"First name that comes to your mind, lock it in. Then listen."),(f'WHO IS {he_[0]+he_[1:] if 0 else ("SHE" if w else "HE")}?',"Most people need the last clue. Let's see how fast you are.")])
    qa=R.choice([('HOW MANY CLUES DID YOU NEED?','How many clues did you need?'),('WHICH CLUE GAVE IT AWAY?','Which clue gave it away?'),('WHO DID YOU SAY FIRST?','Be honest, which name did you say first?'),('TOO EASY OR TOO HARD?','So, too easy or too hard?')])
    b=[beat('hook',hk[1],who=[k],text=hk[0])]+[beat('clue',c[3],n=i+1,type=c[0],text=c[1],sub=c[2],**({'kit':c[4]} if c[4] else {})) for i,c in enumerate(C)]
    b+=[beat('wait',"Three. Two. One.",text='LAST CHANCE',sec=3),beat('reveal',f"{full(k)}!",k=k,line=full(k).upper()),beat('ask',qa[1],text=qa[0])]
    return film('guess',s,'GUESS THE PLAYER' if s in('soccer','nba','nfl') else 'GUESS THE CHAMPION',hk[0],qa[0],[k],[],b,caption(s,R.choice([f"{W.W(len(C)).capitalize()} clues, one {'legend' if fame(k)>=8 else 'star'}. Can you name {he_.lower()}?",f"Can you name this {'woman' if w else 'man'} before the last clue?",f"Who is {'she' if w else 'he'}? {W.W(len(C)).capitalize()} clues in the dark",f"Guess the {'player' if s in('soccer','nba','nfl') else 'champion'}: how many clues do you need?"]),f"First clues: {C[0][1].lower().capitalize()}, {C[1][1].title() if len(C[1][1])>4 else C[1][1]}. The last one is easy, so say the name before the lights come on.",qa[1],['guesstheplayer','soccerquiz' if s=='soccer' else 'sportsquiz'],['#trivia']))
# ---------- top lists and rankings
def person(n):
    """key of somebody we can show, for a name in a list"""
    n0=n.strip()
    for D in(P.P,U.P):
        for k,p in D.items():
            if n0==re.sub(r'\s*\(.*','',p[2]) or n0=={'xavi':'Xavi','suarez':'Luis Suárez'}.get(k): return k
    return next((k for k,x in X.items() if x['full']==n0),None)
def clubkey(n,sp):
    for k,r in (K.C if sp=='soccer' else K.F).items():
        if re.fullmatch(r[6],n) or n==r[2]: return k
def nationkey(n): return next((k for k,r in K.N.items() if r[2]==n),None)
def tiny(n,typ='p'):
    """a name on a plinth: at most 14 letters"""
    n=n.replace('Stadium','').replace('1st of May','').replace('United States','USA').strip() if typ!='p' else n
    if typ=='p':
        w=n.split(' ')
        n=w[-1] if len(w)>1 and w[-1] not in('Jr.','Jr') else n
        if len(w)>2 and w[-2].lower() in('van','de','di','der','el','la','da','dos') : n=' '.join(w[-2:])
        if len(w)==2 and len(n)<4: n=' '.join(w)
    n=re.sub(r'^(1\. )?FC |^AC ','',n);n={'New Administrative Capital':'NEW CAPITAL','Borussia Mönchengladbach':'GLADBACH','Eintracht Frankfurt':'FRANKFURT','Internazionale':'INTER MILAN','Nottingham Forest':'N. FOREST','Dynamo Kyiv':'DYNAMO KYIV','Inter Miami CF':'INTER MIAMI','Minnesota Vikings':'VIKINGS','Buffalo Bills':'BILLS','Houston Dynamo':'HOUSTON','Sporting Kansas City':'SPORTING KC','San Jose Earthquakes':'SAN JOSE','Real Sociedad':'REAL SOCIEDAD'}.get(n,n)
    return n.upper() if len(n)<=14 else (n[:14].rsplit(' ',1)[0].upper() if ' ' in n[:14] else n[:14].upper())
ORD=['','first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth','thirteenth','fourteenth']
def toprows(rows,typ,sp):
    out=[]
    for n,v in rows:
        k=person(n) if typ=='p' else nationkey(n) if typ=='n' else clubkey(n,sp) if typ in('c','f') else None
        out.append((n,v,k))
    n=next((n for n in(5,4,6,3) if len(out)>n and out[n-1][1]>out[n][1] or len(out)==n),None)
    if not n: raise Drop('a tie at the edge of the list')
    return out[:n],out[n:]
def said_name(n,k,typ): return call(k) if k else re.sub(r'^1\. ','',n)
def topfilm(id,rows,typ,sp,title,lab,sub,hook,say,fmt,R,V,names=None,capt=None,ask=None):
    T,rest=toprows(rows,typ,sp);n=len(T);txt=lambda v:f'€{v:,.0f}M' if fmt=='eur' else W.shown(v,'n' if fmt=='n' else fmt);sd=lambda v:W.said(round(v))+(' million euros' if fmt=='eur' else '') if v>=100 or v==int(v) else W.said(v,'r1')
    if fmt not in('n','eur'): sd=lambda v:W.said(v,fmt)
    row=lambda x:dict(**({'k':x[2]} if x[2] else {}),n=look(x[2])['n'] if x[2] else tiny(x[0],typ),v=x[1],txt=txt(x[1]))
    ks=[x[2] for x in T if x[2]];nm=lambda x:W.cap(said_name(x[0],x[2],typ));miss=next(((i,x) for i,x in sorted(enumerate(rest),key=lambda z:-(fame(z[1][2]) if z[1][2] and z[1][2] not in X else 0)) if x[2] and x[2] not in X and fame(x[2])>=9),None) if typ in('p','c','n','f') else None
    club=typ in('c','n','f');H=list(dict.fromkeys(ks[:3]+([miss[1][2]] if miss else [])+ks[3:]))[:4]
    if not H and typ!='s': raise Drop('nobody to show')
    b=[beat('hook',say,text=hook,**({'clubs':H} if club else {'who':H}))]
    low=T[2:] if n>3 else T[1:]
    if len(low)>=2: b.append(beat('rank',V(["We start at {o}. {x}, {v}.","Number {o}. {x}, with {v}.","Down here at {o}, {x}. {v}!"],o=W.W(n),x=nm(T[-1]),v=sd(T[-1][1]))+(f" {nm(T[2])} is third." if n>3 else ''),label=lab,sub=sub,rows=[row(x) for x in reversed(low)]))
    if miss and typ=='p':
        i,x=miss;r=n+i+1
        if all(rest[j][1]>x[1] for j in range(i)) and x[1]!=T[-1][1] and r<=14 and (i+1>=len(rest) or rest[i+1][1]<x[1]): b.append(beat('count',f"And {call(x[2])}? {W.cap(sd(x[1]))}. Only number {W.W(r)}.",label=lab,sub=f'NUMBER {r}',k=x[2],v=x[1],txt=txt(x[1])))
    if n>3:
        x=T[1];tie=T[1][1]==T[2][1] or T[0][1]==T[1][1]
        if not tie: b.append(beat('count' if x[2] and not club else 'rank',V(["Second place. {x}, {v}.","So close to the top. {x}, {v}."],x=nm(x),v=sd(x[1])),label=lab,sub='NUMBER 2',**(dict(k=x[2],v=x[1],txt=txt(x[1])) if x[2] and not club else dict(rows=[row(T[2]),row(x)]))))
    top=T[0];tied=[x for x in T if x[1]==top[1]]
    g=top[1]/max(1e-9,next((x[1] for x in T if x[1]<top[1]),top[1]));more=' Nobody else is even close.' if g>=1.4 else ''
    if len(tied)==1: b.append(beat('rank',V(["And number one? {x}. {v}!","At the very top, {x}, with {v}.","The king of this page, {x}. {v}!" if typ=='p' and not(top[2] and woman(top[2])) and sp!='x' else "Number one, {x}. {v}!"],x=nm(top),v=sd(top[1]))+more,label=lab,sub=sub,rows=[row(x) for x in reversed(T)]))
    else: b.append(beat('rank',f"And the top is shared! {' and '.join(nm(x) for x in tied[:2]) if len(tied)==2 else W.cap(W.W(len(tied)))+' names'}, {sd(top[1])}{' each' if len(tied)>1 else ''}.",label=lab,sub=sub,rows=[row(x) for x in reversed(T)]))
    if len(tied)>1:
        for x in tied[:2]:
            if x[2] and not club: b.append(beat('count',(intro(x[2],V) if x[2] not in X else nm(x)+'.')+f" {W.cap(sd(x[1]))}.",label=lab,sub='SHARED FIRST PLACE',k=x[2],v=x[1],txt=txt(x[1])))
    if len(tied)==1 and top[2]: b.append(beat('verdict',color(V(["{x} signs the top of this page.","The first line of this page belongs to {x}.","Into the Ledger, in gold ink. {x}."],x=nm(top)),top[2],V),win=top[2],score=[top[1],T[1][1]],line=f'{txt(top[1])} {lab}'[:26] if len(f'{txt(top[1])} {lab}')<=26 else txt(top[1])))
    q=ask or R.choice([("WHO DID YOU EXPECT?","Honestly, who did you expect up there?"),("WHO CAN BREAK THIS?","Who can ever break this record?"),("WHO IS MISSING FOR YOU?","Who is missing for you?"),("DID YOU GET NUMBER ONE?","Did you get number one right?")])
    b.append(beat('ask',q[1],text=q[0]));who=[] if club else list(dict.fromkeys(H+ks+[x['k'] for x in b if x.get('k')]));cl=list(dict.fromkeys(H+ks)) if club else []
    return film('top',sp,title,hook,q[0],who,cl,b,caption(sp,capt or f"{say.split('. ')[0].rstrip('.?!')}?" if '?' in say.split('. ')[0] else capt or f'{title.title()}: the top {n}',f"{lowc(lab)}{', '+sub.lower() if sub else ''}. Number one: {txt(top[1])}." ,q[1],[nm(x) for x in T[:2]] if typ=='p' else [title]))
COND=dict(eng=lambda r:r[0][1]==r[1][1],sbteam=lambda r:r[0][1]==r[1][1]>r[2][1],ucltitles=lambda r:r[0][1]>2*r[1][1],wcteam=lambda r:sum(x[1]>0 for x in r)==8,wcteamgoals=lambda r:r[1][1]>=200>r[2][1],nflmvp=lambda r:sum(x[1]>3 for x in r)>=2,gsw=lambda r:r[0][0] not in('Serena Williams','Steffi Graf'),wkm=lambda r:r[0][1]>=417,wkw=lambda r:r[0][1]>=364 and r[0][0]!='Serena Williams',wkmrow=lambda r:230<=r[0][1]<=245,nflptd=lambda r:r[0][1]>600>=r[1][1],nflctd=lambda r:r[0][1]>150,uclwins=lambda r:r[0][1]==6,wcteampart=lambda r:r[0][1]>r[1][1] and r[0][0]=='Brazil',nbalost=lambda r:r[0][0]=='Los Angeles Lakers',nbamvp=lambda r:dict(map(tuple,r)).get('LeBron James')==4,el=lambda r:r[0][0]=='Sevilla',liberta=lambda r:r[0][0] not in('Boca Juniors','River Plate'),copa=lambda r:r[0][0]!='Brazil',mlsgoals=lambda r:r[0][0]=='Chris Wondolowski',plhatclub=lambda r:r[0][1]-r[1][1]<=5,intcaps=lambda r:r[0][1]>=200,plclean=lambda r:r[0][1]>=200,plapps=lambda r:r[0][1]>=600,nbagp=lambda r:r[0][0]=='LeBron James',nbareb=lambda r:r[1][1]>20000>r[2][1],nba1game=lambda r:r[0][1]==100,nfl=lambda r:1,ballonc=lambda r:r[0][0]!='Brazil',fees=lambda r:r[0][1]>200,wcwomen=lambda r:r[0][1]>=17,wkmx=lambda r:1,fra=lambda r:r[0][0].startswith('Paris'),mlscup=lambda r:r[0][0].endswith('Galaxy'),nflpow=lambda r:r[0][1]>r[1][1]+3,spa=lambda r:r[0][0]=='Real Madrid')
def top(i,R,V):
    import tops as T
    if '.' in i:
        k,w=i.split('.');r=T.nation(k,w);c={'w_us':'the USA','w_de':'Germany'}.get(k) or call(k);C=c.replace('the ','').upper();g=w=='Goals';wo=k[:2]=='w_'
        t=f"{C}'S BEST SCORERS" if g else f"{C}'S IRON {'WOMEN' if wo else 'MEN'}";say=V([f"Who scored the most goals for {c}? Say a name. Now listen.",f"Every kid in {c} dreams of this list. The best scorers of all time."]) if g else V([f"Who played the most games for {c}? It is not the first name you think.",f"One shirt, one flag, a hundred games and more. The most loyal players of {c}."])
        f=topfilm(i,r,'p','soccer',t,'GOALS FOR COUNTRY' if g else 'GAMES FOR COUNTRY',("WOMEN'S TEAM" if wo else "MEN'S TEAM") if k in('w_us','w_de','n_us') else C[:22],'WHO SCORED THE MOST?' if g else 'WHO PLAYED THE MOST?',say,'n',R,V,capt=f"The {'top scorers' if g else 'most capped players'} of {c}, all time");return f
    if i not in T.L: raise Drop('no such list '+i)
    r=T.rows(i);x=T.L[i];say=x[12];hook=x[11]
    if i in COND and not COND[i](r): say,hook=f"The biggest names in the history of this record. Do you know number one?",'WHO IS NUMBER ONE?'
    return topfilm(i,r,x[2],x[1],x[8],x[9],x[10],hook,say,x[13],R,V)
def rank(t,ks,R,V):
    """five famous names, one number: who is on top of these five"""
    d=dom(*ks);lab,sub,fmt,_,sy,kind=M[d][t];D=[(k,values(k,d).get(t)) for k in ks]
    if any(v is None for _,v in D): raise Drop('a number is missing')
    D.sort(key=lambda x:x[1] if kind=='old' else -x[1])
    if any(D[i][1]==D[i+1][1] for i in range(len(D)-1)): raise Drop('a tie')
    f=max(ks,key=fame);p=[k for k,_ in D].index(f)+1;n=len(ks);o=[call(k) for k,_ in D];c=isC(ks[0]);sd=lambda v:W.said(v,fmt);row=lambda x:dict(k=x[0],v=x[1],txt=W.shown(x[1],fmt))
    hs=V([f"{W.cap(W.W(n))} {'clubs' if c else 'legends'}, one number. Where does {call(f)} land?",f"Put these {W.W(n)} in order. {sy[0].rstrip('.')}. Pause if you dare."]);hk=V(['PUT THEM IN ORDER','CAN YOU RANK THESE 5?' if n==5 else 'CAN YOU RANK THEM?','WHO IS ON TOP?'])
    b=[beat('hook',W.cap(hs),text=hk,**({'clubs':list(ks)} if c else {'who':list(ks)})),beat('rank',f"At the bottom, {o[-1]}, {sd(D[-1][1])}. Then {o[-2]}, {sd(D[-2][1])}.",label=lab,sub=sub,rows=[row(x) for x in reversed(D[-2:])]),
       *([beat('count',f"In the middle, {o[2]}. {W.cap(sd(D[2][1]))}.",label=lab,sub='NUMBER 3',k=D[2][0],v=D[2][1],txt=W.shown(D[2][1],fmt))] if n>4 and not c else []),
       beat('count' if not c else 'rank',f"Second place, {o[1]}. {W.cap(sd(D[1][1]))}. So who is left?",label=lab,sub='NUMBER 2',**(dict(k=D[1][0],v=D[1][1],txt=W.shown(D[1][1],fmt)) if not c else dict(rows=[row(D[2]),row(D[1])]))),
       beat('rank',V(["{x}! {v}. Top of the page.","{x}, with {v}. Did you have that?","Number one of these, {x}. {v}!"],x=W.cap(o[0]),v=W.cap(sd(D[0][1]))),label=lab,sub=sub,rows=[row(x) for x in reversed(D)]),beat('verdict',color(V(["{x} signs this page.","The Ledger underlines {x}."],x=W.cap(o[0])),D[0][0],V),win=D[0][0],score=[D[0][1],D[1][1]],line=f'NUMBER 1 OF {n}')]
    q=R.choice([("HOW MANY DID YOU GET?","How many did you put in the right place?"),("WHO DID YOU HAVE ON TOP?","Who did you have on top?")]);b.append(beat('ask',q[1],text=q[0]));s=sport(ks[0]) if d!='cross' else next(sport(k) for k in ks if sport(k)!='soccer')
    return film('top',s,'PUT THEM IN ORDER',hk,q[0],[] if c else list(ks),list(ks) if c else [],b,caption(s if d!='cross' else 'mixed',f"{', '.join(W.cap(call(k)) for k in ks[:-1])} and {W.cap(call(ks[-1]))}: can you put them in order?",f"The number: {lowc(lab)}{', '+sub.lower() if sub else ''}.",q[1],[W.name(look(k)['n']) for k in sorted(ks,key=lambda k:-fame(k))[:2]]))
# ---------- one number that makes no sense
def number(t,k,R,V):
    """one athlete has more of it than several famous others together"""
    d=dom(k);lab,sub,fmt,_,sy,kind=M[d][t];v=values(k,d).get(t);c=isC(k)
    if not v: raise Drop('no number')
    above=0;pool=[x for x in(P.P if isP(k) else U.P if isU(k) else K.C if k in K.C else K.N if k in K.N else K.F) if x!=k and dom(x)==d and fame(x)>=(8 if d in('soccer','nba','nfl') else 7)];D={}
    for x in pool:
        q=S.box({'soccer':'players','women':'players','club':'clubs','nation':'clubs','team':'clubs'}.get(d,'us')).get(x)
        if not q: continue
        z=q['v'].get(t)
        if z is None and t in('bo','wcg','ucg','ag','big','wk') or z is None and d in('nba','tennis'):
            off=S.OFF;S.OFF='1'
            try: z=values(x,d).get(t)
            except Exception: z=None
            finally: S.OFF=off
        if t in('ag','ig','wcg','ucg','cg') and isP(x) and P.P[x][12] in 'gd' or z and z<v*.1: continue
        if z and z<v*.75: D[x]=z
        elif z and z>v: above+=1
    if above>7: raise Drop('not special: many have more')
    best=None;L=sorted(D)
    if len(L)<3: raise Drop('nobody to compare with')
    for _ in range(4000):
        m=R.choice([3,4,4,5]) if len(L)>=5 else 3;g=R.sample(L,min(m,len(L)));s=sum(D[x] for x in g)
        if s>=v or s<v*.7: continue
        f=sum(fame(x) for x in g)/len(g)+.35*len(g)+(1.2*s/v)+R.random()*.5
        if not best or f>best[0]: best=(f,g,s)
    if not best: raise Drop('no fitting group')
    g=best[1];live=[(x,values(x,d).get(t)) for x in g]
    if any(z is None for _,z in live) or sum(z for _,z in live)>=v: raise Drop('the others together have more by now')
    live.sort(key=lambda x:x[1]);s=sum(z for _,z in live);n=len(live);nk=call(k);sd=lambda x:W.said(x,fmt);tx=lambda x:W.shown(x,fmt);noun=sy[0].rstrip('.').split(',')[0]
    he='she' if not c and woman(k) else 'they' if c else 'he';hk,hs=R.choice([('THIS NUMBER IS UNREAL',f"There is one number next to {nk} that looks like a typo."),(f'1 AGAINST {n}',f"{nk} alone against {W.W(n)} legends together. Sounds unfair? Wait."),('ONE NUMBER. NO SENSE.',f"I checked this number three times. {nk}, and it makes no sense."),('IS THIS A TYPO?',f"Somebody wrote a number next to {nk}, and I thought it was a mistake.")])
    if c: hs=hs.replace('legends','famous names')
    names=W.cap(', '.join(call(x) for x,_ in live[:-1])+' and '+call(live[-1][0]))
    b=[beat('hook',W.cap(hs),text=hk,**({'clubs':[k]+g} if c else {'who':[k]+g})),
       beat('rank',f"First, the others. {names}. All of them huge.",label=lab,sub=sub,rows=[dict(k=x,v=z,txt=tx(z)) for x,z in live]),
       beat('count',f"Now put all {W.W(n)} together. {W.cap(sd(s))}.",label='ALL '+str(n)+' TOGETHER',sub=lab,k=live[-1][0],v=s,txt=tx(s)),
       beat('count',f"And {nk}, all alone? {W.cap(sd(v))}!",label=lab,sub=sub or 'ALL ALONE',k=k,v=v,txt=tx(v)),
       beat('verdict',V(["One beats {n}. Read that again.","{x}, more than all {n} together.","One name, one line, {n} legends behind it."] if not c else ["One beats {n}. Read that again.","{x}, more than all {n} together."],x=W.cap(nk),n=W.W(n)),win=k,score=[v,s],line=f'{tx(v)} BEATS {tx(s)}')]
    q=R.choice([("WHO COMES CLOSEST?","Who comes closest in your lifetime?"),("WILL ANYBODY BEAT THIS?","Will anybody ever beat this?"),("DID YOU KNOW THIS?","Honestly, did you know this?")]);b.append(beat('ask',q[1],text=q[0]));sp=sport(k)
    return film('number',sp,f"{look(k)['n']} AGAINST {n}"[:26],hk,q[0],[] if c else [k]+g,[k]+g if c else [],b,caption(sp,f"{W.cap(nk)} has more than {names[:1].lower()+names[1:] if names.startswith('The ') else names} together",f"{lowc(lab)}{', '+sub.lower() if sub else ''}: {tx(v)} against {tx(s)}.",q[1],[W.name(look(k)['n']),W.name(look(live[-1][0])['n'])]))
# ---------- looks of people who only appear in lists
from extras import X
def varied(t,no):
    """the same topic with other words, until opening, hook and closing question were not heard lately"""
    import fresh
    if t.startswith('fresh:'): f=fresh.get(t);f['no']=no;return f
    best=None
    for salt in range(9):
        try: f=build(t,no,salt)
        except Exception:
            if best: continue   # other words, other comparisons: this mixture does not work
            raise
        e=len(fresh.worn(f,False))
        if best is None or e<best[0]: best=(e,f)
        if not e: break
    return best[1]
PLACE=dict(nba='court',nfl='gridiron',boxing='ring',tennis='court')
def build(t,no=0,salt=0):
    """topic id -> film"""
    a=t.split(':');R=random.Random(zlib.crc32(t.encode())+salt*7919);V=W.Voice(R.random());S.USED.clear()
    if a[0]=='story': import stories;f=stories.film(a[1],R)
    else: f=dict(duel=lambda:duel(a[1],a[2],R,V),club=lambda:duel(a[1],a[2],R,V),race=lambda:race(a[1],a[2].split('-'),R,V),guess=lambda:guess(a[1],R,V),top=lambda:top(a[1],R,V),rank=lambda:rank(a[1],a[2].split('-'),R,V),num=lambda:number(a[1],a[2],R,V))[a[0]]()
    if a[0]!='story': f['src']=S.links()[:12] or [S.link(x) for x in pages(t)]
    if f['sport'] in PLACE and 'look' not in f: f['look']=dict(place=PLACE[f['sport']])
    return dict(id='',seed=zlib.crc32(t.encode())%10**6,no=no,topic=t,**f)
def pages(t):
    """source pages when nothing was fetched (offline)"""
    o=[]
    for k in [k for x in t.split(':')[1:] for k in x.split('-')]: o+=[P.P[k][2]] if isP(k) else [U.P[k][2]] if isU(k) else [K.C[k][3]] if k in K.C else [K.N[k][2]+' national football team'] if k in K.N else [K.F[k][3]] if k in K.F else []
    if t.startswith('top:'): import tops as T;i=t[4:];o=[T.NT[i.split('.')[0]]] if '.' in i else [T.L[i][3].replace('LBA+',T.LBA).replace('NFLC+',T.NFLC)]
    return o
def plan(): return json.load(open(f'{HERE}/plan.json'))
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['list']: import fresh;print(json.dumps(fresh.listing()+[{k:x[k] for k in('t','format','sport','who','text','d') if k in x} for x in plan()],ensure_ascii=False))
    elif a[:1]==['make'] and len(a)==3:
        import fresh;f=varied(a[1],int(os.environ.get('ENTRY_NO') or 1));f['id']=a[2];os.makedirs(f'{HERE}/out',exist_ok=True)
        import check;e=check.film(f)
        if e: print('not good enough:',e);sys.exit(3)
        json.dump(f,open(f'{HERE}/out/{a[2]}.json','w'),ensure_ascii=False,indent=1);S.store();fresh.remember(f);print('ready',a[1],'->',f'out/{a[2]}.json')
    elif a[:1]==['fresh']: import fresh;fresh.main('force' in a)
    elif a[:1]==['plan']: import planner;planner.main()
    else: print(__doc__);sys.exit(2)

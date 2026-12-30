"""Picture plates of the Ledger: chooses a topic, reads its numbers live, writes the words, and has card.js print it.
python3 cards.py make <auto|topic> <id>  -> out/<id>.jpg or out/<id>_1.jpg …, out/<id>.card.json      python3 cards.py plan  -> every topic, one JSON array
Topic ids: n:player:stat  d:a:b  g:player  t:list  c:club  k:a:b:c  f:player:fact  r:list  o:match or o:b:player  x:reel topic"""
import contextlib,datetime,hashlib,itertools,json,os,re,subprocess,sys
import players as P,us as U,clubs as C,sources as S
HERE=os.path.dirname(os.path.abspath(__file__));IN=lambda k:k in P.P
def seed(t): return int(hashlib.md5(t.encode()).hexdigest()[:7],16)
pick=lambda L,t:L[seed(t)%len(L)]
look=lambda k:P.look(k) if IN(k) else U.look(k);fame=lambda k:P.fame(k) if IN(k) else U.fame(k);sport=lambda k:'soccer' if IN(k) else U.sport(k);lady=lambda k:P.woman(k) if IN(k) else U.woman(k)
MEMO={}
def stats(k):
    if k not in MEMO: MEMO[k]=P.stats(k) if IN(k) else U.stats(k) if k in U.P else C.stats(k)
    return MEMO[k]
he=lambda k:'She' if lady(k) else 'He';his=lambda k:'her' if lady(k) else 'his'
nm=lambda k:look(k)['full'];MC=dict(r9='Ronaldo Nazário',bsanders='Barry Sanders',emmitt='Emmitt Smith',watt='J.J. Watt',bjk='Billie Jean King',shaq='Shaq')
def sn(k):
    """the short name as it is written in a sentence"""
    n=look(k)['n'];f=nm(k)
    if k in MC: return MC[k]
    w=f.split();u=n.upper()
    for i in range(len(w)):
        for j in range(len(w),i,-1):
            if ' '.join(w[i:j]).upper()==u: return ' '.join(w[i:j])
    return f
COUNTRY=lambda k:P.COUNTRY.get(P.P[k][3],'')
the=lambda c:'the '+c if c in('United States','Netherlands','Czech Republic','Soviet Union','Ivory Coast') else c
adj=dict(br='Brazil',ar='Argentina')
fnum=lambda v,f='n':f'{v:.2f}' if f=='r' else f'{v:.1f}' if f=='r1' else f'{int(v):,}'
def feet(m): i=round(m/.0254);return f'{i//12}′{i%12}″',f'{i//12} foot {i%12}' if i%12 else f'{i//12} feet'
# ---------- the statistics a plate may show: label in a table, words under a big number, format, weight
ST={'soccer':dict(wc=('WORLD CUPS','World Cups','n',5),bo=("BALLON D’ORS","Ballon d’Ors",'n',5),uc=('CHAMPIONS LEAGUES','Champions Leagues','n',4),co=('CONTINENTAL TITLES','continental titles','n',2.2),lg=('LEAGUE TITLES','league titles','n',2.6),ag=('CAREER GOALS','goals for club and country','n',4),ig=('GOALS FOR COUNTRY','goals for {c}','n',3.6),wcg=('WORLD CUP GOALS','World Cup goals','n',3.8),ucg=('CHAMPIONS LEAGUE GOALS','Champions League goals','n',3.2),ic=('GAMES FOR COUNTRY','games for {c}','n',2.4),gpg=('GOALS PER GAME','goals per game','r',3)),
 'nba':dict(ch=('CHAMPIONSHIPS','championships','n',5),mvp=('MVP AWARDS','MVP awards','n',4.5),fm=('FINALS MVPS','Finals MVPs','n',4),pts=('CAREER POINTS','career points','n',4),st=('ALL-STAR GAMES','All-Star selections','n',3),reb=('REBOUNDS','career rebounds','n',2.6),ast=('ASSISTS','career assists','n',2.6),ppg=('POINTS PER GAME','points per game','r1',3.4),sc=('SCORING TITLES','scoring titles','n',3),ol=('OLYMPIC GOLDS','Olympic gold medals','n',2.4)),
 'nfl':dict(ch=('SUPER BOWLS WON','Super Bowls won','n',5),mvp=('MVP AWARDS','MVP awards','n',4.5),fm=('SUPER BOWL MVPS','Super Bowl MVPs','n',4),st=('PRO BOWLS','Pro Bowls','n',3),ptd=('PASSING TDS','passing touchdowns','n',4),pyd=('PASSING YARDS','passing yards','n',3.6),ryd=('RUSHING YARDS','rushing yards','n',3.6),rtd=('RUSHING TDS','rushing touchdowns','n',3),cyd=('RECEIVING YARDS','receiving yards','n',3.6),ctd=('RECEIVING TDS','touchdown catches','n',3.4),rec=('CATCHES','catches','n',2.6),sk=('SACKS','sacks','r1',3.4)),
 'boxing':dict(wn=('WINS','wins','n',4),ko=('KNOCKOUTS','knockouts','n',4.4),kop=('KNOCKOUT RATE, %','percent of {h} wins by knockout','n',3.4),fi=('FIGHTS','professional fights','n',2.4),lo=('LOSSES','losses','n',0)),
 'tennis':dict(gs=('GRAND SLAMS','Grand Slam singles titles','n',5),wi=('WIMBLEDONS','Wimbledon titles','n',4),ao=('AUSTRALIAN OPENS','Australian Open titles','n',3),fo=('FRENCH OPENS','French Open titles','n',3.4),uo=('US OPENS','US Open titles','n',3.6),ti=('SINGLES TITLES','singles titles','n',3),wk=('WEEKS AT NO. 1','weeks at number one','n',3.8),wn=('MATCH WINS','match wins','n',2.6),ol=('OLYMPIC GOLDS','Olympic gold medals','n',2.2))}
def words(k,s):
    w=ST[sport(k)][s][1].replace('{h}',his(k)).replace('{c}',the(COUNTRY(k)) if IN(k) else '');v=stats(k)[s]
    if v==1: w=w.replace('Cups','Cup').replace('Leagues','League').replace('titles','title').replace('d’Ors','d’Or').replace('awards','award').replace('championships','championship').replace('Bowls','Bowl').replace('medals','medal').replace('MVPs','MVP')
    return w
def small(k,s):
    """what the number counts, said honestly"""
    q=stats(k)
    if s=='ag': return f'{nm(k)}. League games and national team only, {q["ca"]+q["ic"]:,} games in all.'
    if s=='ig': return f'{nm(k)}, in {q["ic"]} games for {the(COUNTRY(k))}.'
    if s=='gpg': return f'{nm(k)}. {q["ag"]} goals in {q["ca"]+q["ic"]} league and national team games.'
    if s=='ic': return f'{nm(k)} played for {the(COUNTRY(k))} {q["ic"]} times and scored {q["ig"]} goals.' if P.P[k][12]!='g' else f'{nm(k)} kept goal for {the(COUNTRY(k))} {q["ic"]} times.'
    if s=='ko': return f'{nm(k)}. {int(q["wn"])} wins in {int(q["fi"])} fights, {int(q["ko"])} of them by knockout.'
    if s=='kop': return f'{nm(k)}. {int(q["ko"])} of {int(q["wn"])} wins never reached the judges.'
    if s in('pts','reb','ast'): return f'{nm(k)}, in {his(k)} whole NBA career.' if not lady(k) else f'{nm(k)}, in her whole WNBA career.'
    W=[x for x in ranked(k) if x!=s and not {x,s}<={'ag','ig','gpg'} and not {x,s}<={'ko','kop','wn'}][:2];return f'{nm(k)}. Also '+' and '.join(f'{fnum(q[x],ST[sport(k)][x][2])} {words(k,x)}' for x in W)+'.' if W else f'{nm(k)}, born in {born(k)}.'
born=lambda k:(stats(k).get('born') or [None])[0]
OK=lambda k,s:stats(k).get(s) is not None
# ---------- what a number is worth: a true sentence that compares it with other famous names
def against(k,s,t=''):
    """'More than X and Y put together', only from numbers that were read for this plate"""
    v=stats(k)[s];sp=sport(k);L=[]
    if s in('gpg','ppg','kop'): return None
    for a in rivals(k):
        if not OK(a,s): continue
        x=stats(a)[s]
        if x and 2*x<=v<2.35*x and x>=5 and (not IN(k) or P.P[a][12]==P.P[k][12]): L.append((fame(a)-1,f'{"Exactly t" if 2*x==v else "More than t"}wice as many as {sn(a)}.',[a]))
    R=[a for a in rivals(k) if OK(a,s) and stats(a)[s]>=(3 if ST[sp][s][2]=='n' and v<30 else .2*v)][:26]
    for a,b in itertools.combinations(R,2):
        x=stats(a)[s]+stats(b)[s]
        if .84*v<=x<v: L.append(((fame(a)+fame(b))/2+1.6*(IN(k) and P.P[a][3]==P.P[b][3]==P.P[k][3]),f'More than {sn(a)} and {sn(b)} put together.',[a,b]))
    if not L: return None
    L.sort(key=lambda x:(-x[0],x[1]));return pick(L[:4],t or k+s)
def rivals(k): return [a for a in sorted(P.P if IN(k) else U.P,key=lambda a:(-fame(a),a)) if a!=k and sport(a)==sport(k) and lady(a)==lady(k) and (not IN(k) or P.P[a][12] in'fm') and fame(a)>=8 and (off(a).get('born') or [0])[0]<1994]
# ---------- plates
RED='#a3241d';Q=dict
def post(title,text,tags): return Q(title=title[:95],text=text,tags=' '.join(dict.fromkeys(tags)))
TAG=lambda s:'#'+re.sub(r'[^A-Za-z0-9]','',__import__('unicodedata').normalize('NFKD',s).encode('ascii','ignore').decode())
SPT=dict(soccer=['#soccer','#football'],nba=['#nba','#basketball'],nfl=['#nfl','#americanfootball'],boxing=['#boxing','#boxinghistory'],tennis=['#tennis','#grandslam'])
def tags(ks,sp,x=()): return ([*x]+[TAG(sn(k)) if k in P.P or k in U.P else '#'+re.sub(r'\W','',re.sub('^the ','',clname(k))) for k in ks[:2]]+SPT[sp]+['#sportshistory','#goat'])[:5]
SRC='Numbers: Wikipedia.'
def act(k,t,calm=0):
    """poses that look good cut off at the knee; calm ones where the arms must stay close"""
    a,b=pick(['cross:1','hips:1','stand:.4'] if calm==1 else ['celebrate:1.4','point:.8','cross:1','hips:1'],t+k).split(':');return Q(act=a,t=float(b))
one=lambda l,v:l if v!=1 else re.sub(r'(CUP|TITLE|BOWL|LEAGUE|SHIELD|FINAL|MVP|SEASON|MEDAL|GOLD|AWARD|CHAMPIONSHIP|GRAND SLAM|D’OR|WIMBLEDON|OPEN)S\b',r'\1',l)
def pl_n(t):
    _,k,s=t.split(':');q=stats(k);v=q[s];f=ST[sport(k)][s][2];a=against(k,s,t)
    head=a[1] if a else unique(k,s)
    if not head: raise ValueError('nothing true and surprising to say')
    w=words(k,s);pic=Q(lay='number',v=seed(t)%2,who=[look(k)],big=fnum(v,f),unit=w,head=head,line=small(k,s),**act(k,t))
    ask=pick(['Did you know it was that many?','Whose number surprises you more?','Will anyone beat that?'],t)
    return [pic],post(f'{sn(k)}: {fnum(v,f)} {w}',f'{fnum(v,f)} {w}. {head}\n\n{small(k,s)}\n\n{ask}\n\n{SRC}',tags([k],sport(k)))
def unique(k,s):
    """small numbers: is it the most among everybody the Ledger knows, and is that list complete?"""
    v=stats(k)[s]
    if IN(k) and not lady(k) and s=='wc' and v==3: return 'Nobody else has won it three times.' if max([n for x,n in S.box('lists')['people']['v']['win'].items() if x!=re.sub(r'\s*\(.*','',P.P[k][2])] or [0])<3 else None
    if s=='gpg' and v>=.75: return 'Almost a goal in every game.' if v>=.9 else 'Three goals in every four games.' if v<.8 else None
    if s=='kop' and v>=75: return 'The judges went home early.'
    if s=='ppg' and v>=27: return 'Every night. For a whole career.'
    if s=='lg' and v>=10: return f'{v} times champion of a country.'
    if s=='uc' and v>=5: return 'Most clubs never win one.'
    if s=='ic' and v>=150: return 'That is a lot of national anthems.'
    if s=='wk' and v>=200: return f'That is about {round(v/52.18,1):g} years at the top.'
    return None
def rows(a,b,n=5,t=''):
    sp=sport(a);A,B=stats(a),stats(b);L=[]
    for s,(l,_,f,w) in ST[sp].items():
        x,y=A.get(s),B.get(s)
        if x is None or y is None or s=='lo' or not x and not y: continue
        L.append((w+(seed(t+s)%100)/130,s,l,x,y,f))
    L.sort(reverse=True);o=[]
    for r in L:
        if len(o)<n and not any({r[1],q[1]} in({'ag','ig'},{'ko','kop'},{'ch','fm'}) for q in o[:n]) or len(L)<=n: o.append(r)
    wa=[r for r in L if r[3]>r[4]];wb=[r for r in L if r[4]>r[3]] # both sides get at least one line of their own, if they lead anywhere
    for W in(wa,wb):
        if W and not any(r in o for r in W): o[-1]=W[0]
    o.sort(key=lambda r:list(ST[sp]).index(r[1]));return [[l,fnum(x,f),fnum(y,f),'a' if x>y else 'b' if y>x else ''] for _,s,l,x,y,f in o]
def pl_d(t):
    _,a,b=t.split(':')
    if not IN(a) and not (a in U.P): return clubduel(t,a,b)
    R=rows(a,b,5,t)
    if len(R)<4: raise ValueError('too few numbers')
    head=pick((['Two shirts with the same number.'] if look(a)['no'] and look(a)['no']==look(b)['no'] else [])+(['Same country. Who did more?'] if IN(a) and P.P[a][3]==P.P[b][3] else [])+['Who has the better page?','Who has the bigger numbers?','Which name goes first?'],t)
    x=sum(r[3]=='a' for r in R);y=sum(r[3]=='b' for r in R)
    lay='duel' if seed(t)%3 else 'ledger2';return [Q(lay=lay,who=[look(a),look(b)],head=head,rows=R,acts=[act(a,t,1),act(b,t+'b',1)])],post(f'{sn(a)} or {sn(b)}?',f'{nm(a)} or {nm(b)}? '+(f'{sn(a) if x>y else sn(b)} leads {max(x,y)} lines to {min(x,y)}.' if x!=y else 'The table says it is even.')+f'\n\nWhich line matters most to you?\n\n{SRC} League goals count domestic leagues only.' if sport(a)=='soccer' else f'{nm(a)} or {nm(b)}? '+(f'{sn(a) if x>y else sn(b)} leads {max(x,y)} lines to {min(x,y)}.' if x!=y else 'The table says it is even.')+f'\n\nWhich line matters most to you?\n\n{SRC}',tags([a,b],sport(a)))
CL=dict(uc=('EUROPEAN CUPS','European Cups'),lg=('LEAGUE TITLES','league titles'),cu=('NATIONAL CUPS','national cups'),el=('EUROPA LEAGUES','Europa Leagues'),lib=('LIBERTADORES','Copa Libertadores'),cw=('CLUB WORLD CUPS','Club World Cups'),mc=('MLS CUPS','MLS Cups'),ss=('SUPPORTERS’ SHIELDS','Supporters’ Shields'),uo=('US OPEN CUPS','US Open Cups'),bo=("BALLON D’ORS","Ballon d’Ors won by its players"),cc=('CONCACAF TITLES','CONCACAF titles'),wt=('WORLD CUPS','World Cups'),wf=('WORLD CUP FINALS','World Cup finals'),ct=('CONTINENTAL TITLES','continental titles'),ww=('WORLD CUP WINS','World Cup games won'),wg=('WORLD CUP GOALS','World Cup goals'),wp=('WORLD CUPS PLAYED','World Cups played'),ch=('TITLES','titles'),fi=('FINALS','finals'),mv=('MVP SEASONS','MVP seasons'),uf=('EUROPEAN FINALS','European Cup finals'),cap=('SEATS','seats'))
clname=lambda k:(C.C.get(k) or C.N.get(k) or C.F[k])[2]
def clubduel(t,a,b):
    A,B=stats(a),stats(b);R=[[CL[s][0],fnum(A[s]),fnum(B[s]),'a' if A[s]>B[s] else 'b' if B[s]>A[s] else ''] for s in CL if A.get(s) is not None and B.get(s) is not None and (A[s] or B[s])]
    h=C.h2h(a,b)
    if h: R.insert(0,['GAMES WON IN THIS DERBY',fnum(h[0]),fnum(h[1]),'a' if h[0]>h[1] else 'b' if h[1]>h[0] else ''])
    if len(R)<4: raise ValueError('too few numbers')
    f=lambda k:Q(C.look(k),no='',full=clname(k));sp='soccer' if a not in C.F else C.F[a][4]
    return [Q(lay='ledger2',who=[f(a),f(b)],nofig=1,head=pick(['Which side is bigger?','Two clubs. One page.','Who has the better page?'] if a not in C.N else ['Which country has the better page?','Two countries. One page.'],t),rows=R[:6])],post(f'{clname(a)} or {clname(b)}?',f'{clname(a)} or {clname(b)}? Every line is a count of the whole history.\n\nWhich line decides it for you?\n\n{SRC}',tags([a,b],sp))
def kitof(name):
    for D in(C.C,C.F):
        for k,r in D.items():
            if name.lower() in(r[1].lower(),r[3].split()[-1].lower() if D is C.F else '',r[2].lower().replace('the ',''),r[3].lower()) or re.fullmatch(r[6],name): return C.look(k)['kit']
    return None
NICK=set('HAWKS CELTICS NETS HORNETS BULLS CAVALIERS MAVERICKS NUGGETS PISTONS WARRIORS ROCKETS PACERS CLIPPERS LAKERS GRIZZLIES HEAT BUCKS TIMBERWOLVES PELICANS KNICKS THUNDER MAGIC 76ERS SUNS BLAZERS KINGS SPURS RAPTORS JAZZ WIZARDS SUPERSONICS BULLETS ROYALS LYNX ACES MERCURY LIBERTY FEVER SKY STORM DREAM SPARKS MYSTICS CARDINALS FALCONS RAVENS BILLS PANTHERS BEARS BENGALS BROWNS COWBOYS BRONCOS LIONS PACKERS TEXANS COLTS JAGUARS CHIEFS RAIDERS CHARGERS RAMS DOLPHINS VIKINGS PATRIOTS SAINTS GIANTS JETS EAGLES STEELERS 49ERS SEAHAWKS BUCCANEERS TITANS COMMANDERS OILERS'.split())
def path(k):
    o=[]
    for c,a,b,loan,*_ in stats(k)['path']:
        if loan or re.search(r'\bII\b|\bB$|\b2$|\bC$|Castilla|[Rr]eserve|U-?\d\d|Academy',c): continue
        if not IN(k):
            u=c.upper().split()[-1]
            if u not in NICK: continue
            c='Trail Blazers' if u=='BLAZERS' else c.split()[-1]
        if o and (o[-1][2] or a)<a-9 and IN(k): break   # a farewell game years later is no station of a career
        if o and o[-1][0]==c: o[-1][2]=b;continue
        o.append([c,a,b])
    return o
def pl_g(t):
    k=t.split(':')[1];q=stats(k);R=path(k);sp=sport(k);H=he(k)
    if sp in('soccer','nba','nfl') and not 3<=len(R)<=7: raise ValueError('no telling path')
    e=lambda a,b:'' if b is None else f'{b%100:02d}' if a//100==b//100 else str(b);pr=[[c.replace('New York Cosmos','NY Cosmos').upper(),f'{a}–{e(a,b)}' if a!=b else str(a),kitof(c) or Q(a=['#e6d3a8','#dcc9a2'][i%2],b='#e6d3a8',p='plain')] for i,(c,a,b) in enumerate(R)]
    cl=[]
    if IN(k):
        cl.append([COUNTRY(k).upper(),f'{H} played {q["ic"]} games for this country'+(f' and scored {q["ig"]} goals.' if P.P[k][12]!='g' and q['ig'] else '.')] if q['ic'] else None)
    if IN(k): S_=[('wc','World Cup'),('bo','Ballon d’Or'),('uc','Champions League'),('ol','Olympic gold')]
    else: S_=[(s,x[1]) for s,x in ST[sp].items() if s!='lo']
    for s,l in S_:
        if q.get(s) and len(cl)<3: cl.append([(f'{fnum(q[s],ST[sp][s][2] if s in ST[sp] else "n")} '+(words(k,s) if s in ST[sp] else l)).upper(),{'wc':'The biggest prize there is.','bo':'The award for the best player in the world.','uc':'The top prize for a club in Europe.','ch':'With '+('one team.' if len(R)==1 else 'the teams on the page before.'),'mvp':'Voted the best player of the whole league.'}.get(s,'Over the whole career.')])
    if q.get('born'): cl.append([f'BORN IN {q["born"][0]}',f'And {feet(q["ht"])[1]} tall.' if q.get('ht') else 'That is one more hint.'])
    cl=[c for c in cl if c][:4]
    if len(cl)<3: raise ValueError('too few clues')
    W=look(k);L=[Q(lay='who',who=[W],head=f'Who is {H.lower()}?',line='SWIPE FOR THE CLUES',**act(k,t,1))]
    if len(R)>=3: L.append(Q(lay='path',head=f'{H} played for:',rows=pr))
    L.append(Q(lay='clues',head=f'{["","","","Three","Four"][len(cl)]} more clues' if len(R)>=3 else f'{["","","","Three","Four"][len(cl)]} clues',rows=cl))
    b=best(k);L.append(Q(lay='reveal',who=[W],line=f'{nm(k)}. {fnum(q[b],ST[sp][b][2])} {words(k,b)}.',**act(k,t+'r')))
    return L,post(f'Who is {H.lower()}?',f'{"Clubs, years, numbers" if len(R)>=3 else "Numbers and years"}, no name. The answer is on the last picture.\n\nAt which clue did you know?\n\n{SRC}',(['#guesstheplayer','#soccerquiz' if sp=='soccer' else '#sportsquiz']+SPT[sp]+['#sportshistory'])[:5])
def best(k):
    """the number a player is known for"""
    L=ranked(k)
    if not L: raise ValueError('no number '+k)
    return L[0]
def ranked(k):
    q=stats(k);sp=sport(k);W=dict(wc=lambda v:v*3.2,bo=lambda v:v*2.4,uc=lambda v:v*1.7,wcg=lambda v:v*.45,ig=lambda v:v*.07,ag=lambda v:v*.0105,lg=lambda v:v*.45,ic=lambda v:v*.035,ch=lambda v:v*2.3,mvp=lambda v:v*2.2,pts=lambda v:v/6500,ppg=lambda v:v*.17,ptd=lambda v:v/75,ryd=lambda v:v/2400,cyd=lambda v:v/2300,sk=lambda v:v/18,ko=lambda v:v/9,wn=lambda v:v/16 if sp=='boxing' else v/300,gs=lambda v:v*.8,wk=lambda v:v/45,st=lambda v:v*.33)
    L=[(W[s](q[s]),s) for s in W if s in ST[sp] and q.get(s)]
    return [x for _,x in sorted(L,reverse=True)]
def pl_k(t):
    ks=t.split(':')[1:];sp=sport(ks[0]);R=[];used=[]
    for k in ks: b=best(k);l=one(ST[sp][b][0],stats(k)[b]);R.append([fnum(stats(k)[b],ST[sp][b][2]),l])
    h=pick(['You keep one.','One stays.','Only one stays.','Pick one.'],t);same=IN(ks[0]) and len({P.P[k][3] for k in ks})==1
    return [Q(lay='keep',who=[look(k) for k in ks],head=h,rows=R,acts=[act(k,t,1) for k in ks])],post(f'{sn(ks[0])}, {sn(ks[1])} or {sn(ks[2])}?',f'{nm(ks[0])}, {nm(ks[1])}, {nm(ks[2])}. '+(f'Three from {the(COUNTRY(ks[0]))}, ' if same else 'Three legends, ')+'one place in your team.\n\nWho stays, and why?\n\n'+SRC,tags(ks,sp))
def pl_c(t):
    k=t.split(':')[1];q=stats(k);v=C.look(k);sp=C.F[k][4] if k in C.F else 'soccer';full=clname(k);R=[]
    big=q.get('since') if k not in C.N else (q.get('wt') or q.get('wm'))
    if not big: raise ValueError('no founding year')
    if k in C.N: L=[('wf','WORLD CUP FINALS'),('ww','WORLD CUP GAMES WON'),('wg','WORLD CUP GOALS'),('ct','CONTINENTAL TITLES'),('wp','WORLD CUPS PLAYED')];head=('World Cups won' if q['wt'] else 'games at World Cups') if big!=1 else 'World Cup won'
    elif k in C.F: L=[('ch','NBA TITLES' if sp=='nba' else 'SUPER BOWLS WON'),('fi','NBA FINALS' if sp=='nba' else 'SUPER BOWLS PLAYED'),('mv','MVP SEASONS'),('fm','FINALS MVPS' if sp=='nba' else 'SUPER BOWL MVPS')];head='The first year on this page'
    else: L=[('uc','EUROPEAN CUPS'),('lib','LIBERTADORES'),('mc','MLS CUPS'),('lg','LEAGUE TITLES'),('cu','NATIONAL CUPS'),('ss','SUPPORTERS’ SHIELDS'),('el','EUROPA LEAGUES'),('cc','CONCACAF TITLES'),('cap','SEATS AT HOME')];head='The first year on this page'
    R=[[fnum(q[s]),one(l,q[s])] for s,l in L if q.get(s)]
    if len(R)<2: raise ValueError('too few facts')
    if k in C.N: h=f'{["No","One","Two","Three","Four","Five","Six"][q["wt"]] if q["wt"]<7 else q["wt"]} World Cup{"" if q["wt"]==1 else "s"} won' if q['wt'] else f'{big} games at World Cups'
    else: y=datetime.date.today().year;h=f'{y-int(big)} years in the book'
    a=', '.join(f'{x} {y.lower()}' for x,y in R[:3]).replace('mls','MLS').replace('nba','NBA').replace('mvp','MVP').replace('concacaf','CONCACAF').replace('european cup','European Cup').replace('super bowl','Super Bowl').replace('world cup','World Cup').replace('europa league','Europa League').replace('libertadores','Copa Libertadores').replace('finals MVPs','Finals MVPs')
    return [Q(lay='club',club=Q(n=v['n'],kit=v['kit'],since=str(big)),head=h,facts=R[:3])],post(f'{cap(full)}: {h}' if k in C.N else f'{cap(full)}: founded in {big}',f'{cap(full)}'+(f'. {h}. ' if k in C.N else f', founded in {big}. ')+f'{cap(a)}.\n\nWhat is the first player you think of?\n\n{SRC}',tags([k],sp))
cap=lambda s:s[:1].upper()+s[1:]
# ---------- lists. They come whole from the pages that keep them (tops.py), four more from our complete tables of clubs
import tops as T
PROPER="UEFA Cup|UEFA Super Cups|European Cups|MLS Cup|NBA Finals|World Cup|World Cups|Champions League|Super Cup|European|Europa League|Europa Leagues|Europe|Euros|Libertadores|Premier League|La Liga|Grand Slam|Super Bowl|Super Bowls|Ballon d’Ors|Golden Shoes|MLS Cups|MLS|NBA|NFL|MVPs|MVP|UEFA|DFB-Pokal|Copa del Rey|Copa América|FA Cups|Liga MX|English|Spanish|Italian|German|French|Portuguese|Dutch|Argentine|Brazilian|North \\+ Central America|Club World Cups|Women’s|AP"
def sc(l):
    """the label of a list in normal letters"""
    l=l.lower().replace("'",'’')
    for p in sorted(PROPER.split('|'),key=lambda p:len(p)): l=re.sub(r'(?<![\w’])'+p.lower()+r'(?![\w])',p.replace('\\',''),l)
    return l.replace('club World Cups','Club World Cups').replace('North + Central America','North and Central America')
HEAD=dict(eng='Most league titles in England',spa='Most league titles in Spain',ita='Most league titles in Italy',ger='Most league titles in Germany',fra='Most league titles in France',por='Most league titles in Portugal',ned='Most league titles in the Netherlands',arg='Most league titles in Argentina',bra='Most league titles in Brazil',mex='Most league titles in Mexico',liberta='Most Copa Libertadores titles',concacaf='Most CONCACAF Champions Cups',intgoals='Most goals for a national team',wintgoals='Most goals for a national team',intcaps='Most games for a national team',wcwteam='Most goals at Women’s World Cups',wcwomen='Most goals at Women’s World Cups',wcteamgoals='Most World Cup goals by a country',nbatitles='Most NBA titles by a team',sbteam='Most Super Bowls by a team',ucltitles='Most European Cups',mlscup='Most MLS Cups',supercup='Most European Super Cups',cwc='Most Club World Cups',nbalost='Most NBA Finals lost',fees='The biggest transfer fees',stad='The biggest soccer stadiums',ballonc='Ballon d’Ors by country',ballonk='Most Ballon d’Ors won at one club',nba1game='Most points in one NBA game',uclseason='Most Champions League goals in one season',mlsseason='Most MLS goals in one season',wkmrow='Most weeks in a row at number one',uclnation='European Cups by country',plhatclub='Most Premier League hat tricks by a club',uclwins='Most European Cups as a player',uclassists='Most assists in the Champions League',plpens='Most penalties scored in the Premier League',plfree='Most free kick goals in the Premier League',plclean='Most clean sheets in the Premier League',plhat='Most Premier League hat tricks',ucllost='Most European Cup finals lost',wcfinals='Most goals in World Cup finals',eurogoals='Most goals at the Euros',euro='Most European Championships',hwdef='Most title defenses in one reign',nflmvp='Most NFL MVP awards',nbamvp='Most NBA MVP awards',nbafmvp='Most NBA Finals MVPs',pokal='Most German Cups',copadelrey='Most Spanish Cups')
def lists():
    if not LISTS:
        for k,r in T.L.items():
            if k in('boxko','wtransfer') or len(r)<14: continue
            lab=sc(r[9]);us=r[1] in('nba','nfl') and k not in HEAD;sb={'wcgames':'','uclwins':'','ballonk':'','liberta':'','wcteampart':'','plclean':'','plpens':'','plfree':'','plhat':'','uclassists':'','wcfinals':'','wcwomen':'','wcwteam':'','supercup':'','mlscup':'','nbatitles':'','sbteam':'','ucllost':'','sblost':'','nbalost':'','concacaf':'','mex':'','bra':'','fees':'In millions of euros','wcteamgoals':'Men’s World Cups','wcteam':'Men’s World Cups','wcteamwins':'Men’s World Cups','wcgoals':'Men’s World Cups','wkmrow':'Men','nflpow':'Quarterbacks','hwdef':'Heavyweights','ucltitles':'Including the Champions League','el':'Including the UEFA Cup','nbastl':'Regular season, since 1973','nbablk':'Regular season, since 1973','nba1game':'The best game of each player'}.get(k);LISTS[k]=(HEAD.get(k) or 'Most '+(('NBA ' if r[1]=='nba' else 'NFL ')+lab if us and not re.search('NBA|NFL|Super',lab) else lab),sb if sb is not None else cap(sc(r[10])) if k not in('stad','uclseason','mlsseason','uclnation','ballonc','nbamvp','nflmvp','plhatclub') else '',lambda k=k:named(T.rows(k),k),r[1],'eur' if k=='fees' else 'n')
        for k in T.NT:
            c=C.N[k][2] if k in C.N else None
            if c: LISTS[k+'.Goals']=(f'Most goals for {the(c)}','Men, all time',lambda k=k:named(T.nation(k,'Goals'),k),'soccer','n');LISTS[k+'.Caps']=(f'Most games for {the(c)}','Men, all time',lambda k=k:named(T.nation(k,'Caps'),k),'soccer','n')
        for k,h,b,D,q in(('eurofinals','Most European Cup finals','Finals played, won or lost',C.C,'uf'),('clubwins','Most wins in the Champions League','Games won, the European Cup included',C.C,'uw'),('nationfinals','Most World Cup finals','Finals played, won or lost',C.N,'wf'),('nbafinals','Most NBA Finals by a team','Finals played, won or lost',{k:1 for k in C.F if C.F[k][4]=='nba'},'fi')): LISTS[k]=(h,b,lambda D=D,q=q:sorted([(C.look(x)['n'],stats(x)[q],C.look(x)['kit'],x) for x in D if stats(x).get(q)],key=lambda x:-x[1]),'nba' if k=='nbafinals' else 'soccer','n')
    return LISTS
LISTS={}
def named(R,i):
    """[(name on the plate, value, kit, our key)]"""
    P1={(P.FULL.get(k) if k not in('r9',) else None) or re.sub(r'\s*\(.*','',P.P[k][2]):k for k in P.P};P1['Luis Suárez']='suarez';U1={U.look(k)['full']:k for k in U.P};o=[];typ=T.L[i][2] if i in T.L else 'p';sp=T.L[i][1] if i in T.L else 'soccer'
    for n,v in R:
        k=None
        if typ=='p': k=(P1 if sp=='soccer' else U1).get(n) or ('r9' if n=='Ronaldo' and sp=='soccer' else None)
        elif typ!='s': k=next((x for D in(C.C,C.N,C.F) for x,r in D.items() if n in(r[2],r[3],r[2].replace('the ','')) or D is not C.N and re.fullmatch(r[6],n)),None)
        d=(look(k)['n'] if typ=='p' else C.look(k)['n']) if k else n.upper() if len(n)<=17 or typ!='p' else ' '.join(n.split()[1:]).upper()
        kt=(look(k) if typ=='p' else C.look(k))['kit'] if k else None;o.append((d,v,kt,k,n))
    return o
GOODR=lambda i:not re.search(r'^(fees|stad|uclnation|ballonc|ucllost|nbalost|sblost)$',i)
men=lambda k:not lady(k);done=lambda k:(off(k).get('born') or [2000])[0]<=1996
GROUP={} # "five of ours, ranked": says itself that it is a choice
def groups():
    if GROUP: return GROUP
    for cc in ('br','gb-eng','de','es','fr','nl','ar','it','us'):
        for s,l in(('ag','career goals'),('ig',f'goals for {the(P.COUNTRY[cc])}'),('ic',f'games for {the(P.COUNTRY[cc])}')):
            for w in(0,1):
                K=[k for k in sorted(P.P,key=lambda k:(-fame(k),k)) if done(k) and P.P[k][3]==cc and lady(k)==bool(w) and (s=='ic' or P.P[k][12] in'fm')]
                if len(K)>=5: GROUP[f'{cc}.{s}'+('.w' if w else '')]=(f'Five {"women" if w else "legends"} of {the(P.COUNTRY[cc])}, by {l}','League and national team goals' if s=='ag' else '',K[:5] if s!='ig' else [k for k in K if P.P[k][12]=='f'][:5],s,'soccer')
    era={d:[k for k in sorted(P.P,key=lambda k:(-fame(k),k)) if men(k) and P.P[k][10]==d and P.P[k][12] in'fm'] for d in('1970','1980','1990','2000','2010','2020')}
    for d,K in era.items():
        for s,l in(('ag','career goals'),('ig','goals for their country'),('lg','league titles')):
            if d=='2020' and s=='lg': continue
            if len(K)>=5: GROUP[f'{d}.{s}']=(f'Five stars of the {d}s, by {l}','League and national team goals' if s=='ag' else '',K[:5],s,'soccer')
    for sp,L in dict(nba=('pts','st','ch','mvp','reb','ast'),nfl=('ptd','pyd','ryd','cyd','ctd','st'),boxing=('ko','wn','kop','fi'),tennis=('gs','wk','ti','wi','uo')).items():
        for w in(0,1):
            for s in L:
                for part in(0,1):
                    K=[k for k in sorted(U.P,key=lambda k:(-fame(k),k)) if done(k) and sport(k)==sp and lady(k)==bool(w)];K=[k for k in K if off(k).get(s) is not None and (off(k)[s] or 0)>0]
                    if s in('ptd','pyd','ryd','cyd','ctd'): K=[k for k in K if off(k)[s]>=dict(ptd=100,pyd=20000,ryd=6000,cyd=6000,ctd=50)[s]]
                    K=K[part*5:part*5+5]
                    if len(K)==5: GROUP[f'{sp}.{s}'+('.w' if w else '')+('.2' if part else '')]=(f'Five {"more " if part else ""}{dict(nba="NBA legends" if not w else "WNBA stars",nfl="NFL greats",boxing="great boxers",tennis="tennis greats")[sp]}, by {ST[sp][s][1].replace("percent of {h} wins by knockout","share of wins by knockout")}','',K,s,sp)
    return GROUP
def off(k):
    """the saved reading, for planning only"""
    b=S.box('players' if IN(k) else 'us').get(k);return b['v'] if b else {}
nameof=lambda x:sn(x[3]) if x[3] in P.P or x[3] in U.P else clname(x[3]) if x[3] else x[4]
val=lambda v,f:f'€{v:g}M' if f=='eur' else fnum(v,f)
def pl_t(t):
    i=t.split(':',1)[1];own=i in groups()
    if not own: head,sub,f,sp,fm=lists()[i];L=[x for x in f() if x[1]]
    else: head,sub,K,s,sp=groups()[i];fm=ST[sp][s][2];L=[(look(k)['n'],stats(k)[s],look(k)['kit'],k,nm(k)) for k in K if stats(k).get(s)];sub='Our choice of five'+(', '+sub[0].lower()+sub[1:] if sub else '')
    L.sort(key=lambda x:-x[1]);R=L[:5]
    if len(R)<5 or not R[-1][1]: raise ValueError('list too short')
    more=[x for x in L[5:] if x[1]==R[-1][1]];sub=(sub+'. ' if sub and more else sub)+(f'{len(more)} more with {val(R[-1][1],fm)}.' if more and len(L)<14 else 'Others have as many as number five.' if more else '')
    k=R[0][3];who=k if k in P.P or k in U.P else None;cloth=all(x[2] for x in R);lay=pick((['ribbons','ribbons'] if cloth else [])+['stack','stack','table'],t)
    rs=[[x[0],val(x[1],fm)]+([float(x[1]),x[2]] if lay=='ribbons' else []) for x in R];a=act(who,t,1) if who else {}
    return [Q(lay=lay,head=head,sub=sub,rows=rs,who=[look(who)] if who else [],prop={'nba':'basketball','nfl':'gridball'}.get(sp,'cup') if not who else None,**a)],post(head+(f' ({sub.split(",")[0].split(".")[0].lower()})' if re.match('(Wom|M)en',sub) else ''),f'{head}.\n\n'+'\n'.join(f'{j+1}. {cap(nameof(x))} {val(x[1],fm)}' for j,x in enumerate(R))+('' if not own else '\n\nOur choice of five, ranked by one number.')+f'\n\n{"Which name surprised you?" if not own else "Who is missing from this page?"}\n\n{SRC}',tags([x[3] for x in R if x[3]],sp))
def pl_r(t):
    i=t.split(':')[1];head,sub,f,sp,fm=lists()[i];L=sorted([x for x in f() if x[1]],key=lambda x:-x[1]);a,b=L[0],L[1]
    if not GOODR(i) or a[1]<b[1]*1.08 or not head.startswith('Most '): raise ValueError('no lonely record')
    k=a[3];who=k if k in P.P or k in U.P else None;u=re.sub(r'^Most ','',head);yr=next((x[1] for x in re.finditer(r'(?i)(since \d+|men|women)',sub)),'')
    return [Q(lay='record',head=f'{cap(nameof(a))}. Nobody has more.',big=val(a[1],fm),unit=(u+(f', {yr}' if yr and yr.lower() not in u.lower() else '')).upper(),line=f'Next is {nameof(b)} with {val(b[1],fm)}.',who=[look(who)] if who else [],prop='cup' if not who else None,**(act(who,t,1) if who else {}))],post(f'{head}: {nameof(a)}',f'{head}: {nameof(a)} with {val(a[1],fm)}. Next is {nameof(b)} with {val(b[1],fm)}.\n\nDoes this record ever fall?\n\n{SRC}',tags([k] if k else [],sp))
# ---------- one fact, only when the numbers prove it
def facts(k,q):
    """{key: (headline, line)} from one reading. The same rules plan the year (saved reading) and make the plate (live reading)"""
    o={};sp=sport(k);H,h=he(k),his(k);n=sn(k);f=nm(k);pa=[[re.sub(r'\s*\(.*','',x[0]),*x[1:]] for x in q.get('path') or [] if not x[3]];y=q.get('born');names=[x[0] for x in pa];end=pa[-1][2] if pa else None
    if sp=='soccer':
        if len(set(names))==1 and pa[0][2] and pa[0][2]-pa[0][1]>=10: o['one']=(f'{pa[0][2]-pa[0][1]} years. One club.',f'{f} played league soccer only for {names[0]}, {pa[0][1]} to {pa[0][2]}'+(f', {q["ca"]} games.' if q.get('ca') else '.'))
        if len(set(names))>=8: o['many']=(f'{len(set(names))} clubs. One career.',f'{f} played for {names[0]} first and {names[-1]} last.')
        if pa and y and pa[0][1]-y[0]<=16 and fame(k)>=8: o['kid']=(f'In a first team the year {H.lower()} turned {pa[0][1]-y[0]}.',f'{f}, born in {y[0]}, joined the first team of {names[0]} in {pa[0][1]}.')
        if pa and end and 20<=end-pa[0][1]<=30: o['long']=(f'{end-pa[0][1]} years between the first season and the last.',f'{f} started at {names[0]} in {pa[0][1]} and stopped in {end}.')
        if q.get('ht') and q['ht']<=1.702 and q.get('ig') is not None and fame(k)>=8: o['small']=(f'{feet(q["ht"])[1]}. A giant anyway.',f'{f} scored {q["cg"]+q["ig"]} goals for club and country.' if q.get('cg') and q['cg']+q['ig']>80 else f'{f} played {q["ic"]} games for {the(COUNTRY(k))}.')
        if q.get('ht') and q['ht']>=1.93: o['tall']=(f'{feet(q["ht"])[1]} tall.',f'{f} played {q["ic"]} games for {the(COUNTRY(k))}'+(f' and scored {q["ig"]} goals.' if q.get('ig') else '.'))
        if q.get('wc')==0 and fame(k)>=8.8 and not lady(k) and end and y[0]<1988: o['nocup']=(f'{n} never won a World Cup.',f'{H} still scored {q["cg"]+q["ig"]} goals for club and country.' if q.get('cg') and P.P[k][12]=='f' else f'{H} still played {q["ic"]} games for {the(COUNTRY(k))}.')
        if P.P[k][12]=='d' and q.get('cg') and q['cg']+q['ig']>=60: o['back']=(f'A defender with {q["cg"]+q["ig"]} goals.',f'{f}, {q["cg"]} in league games and {q["ig"]} for {the(COUNTRY(k))}.')
        if q.get('ic',0)>=150: o['caps']=(f'{q["ic"]} games for one country.',f'{f} played them all for {the(COUNTRY(k))}.')
        if lady(k) and q.get('ig',0)>=80: o['her']=(f'{q["ig"]} goals for {the(COUNTRY(k))}.',f'{f} scored them in {q["ic"]} games.')
        L=[c for c in dict.fromkeys(names)]
        if q.get('cg') and pa and len(L)>1:
            top=max(pa,key=lambda x:x[5])
            if top[5]>=150: o['home']=(f'{top[5]} league goals for one club.',f'{f} scored them for {top[0]} in {top[4]} games, from {top[1]}'+(f' to {top[2]}.' if top[2] else ' on.'))
    if sp in('nba','nfl'):
        if q.get('pick') and q['pick']>=9 and sp=='nba' or q.get('pick') and q['pick']>=30: v=int(q['pick'])-1;o['late']=(f'{v} players were picked before {n}.',f'{f} was number {v+1} in the draft'+(f' and won {["","a title","two titles","three titles","four titles","five titles","six titles","seven titles"][q["ch"]]}.' if q.get('ch') else f' and became an All-Star.' if sp=='nba' and q.get('st') else '.'))
        if len(set(names))==1 and pa[0][2] and pa[0][2]-pa[0][1]>=10: o['one']=(f'{pa[0][2]-pa[0][1]} years. One team.',f'{f} played only for the {names[0]}, {pa[0][1]} to {pa[0][2]}.')
        if q.get('ht') and sp=='nba' and not lady(k) and q['ht']<=1.88: o['small']=(f'{feet(q["ht"])[1]} in a league of giants.',f'{f}, {q["st"]} times an All-Star.')
        if q.get('ht') and sp=='nba' and q['ht']>=2.13: o['tall']=(f'{feet(q["ht"])[1]} tall.',f'{f}, {q["st"]} times an All-Star.')
        if q.get('ch',1)==0 and fame(k)>=8.5 and end: o['noring']=(f'{n} never won a ring.',f'{H} still made {q["st"]} '+('All-Star' if sp=='nba' else 'Pro Bowl')+' teams.')
        if q.get('ch',0)>=4: o['rings']=(f'{q["ch"]} rings.',f'{f} won {q["ch"]} '+('NBA titles.' if sp=='nba' else 'Super Bowls.'))
    if sp=='boxing':
        if q.get('lo')==0 and q.get('fi'): o['zero']=(f'{int(q["fi"])} fights. No losses.',f'{f} won {int(q["wn"])} of them, {int(q["ko"])} by knockout.')
        if q.get('fi') and q['fi']>=68: o['many']=(f'{int(q["fi"])} professional fights.',f'{f} won {int(q["wn"])} of them.')
        if q.get('ko') and q['ko']>=40: o['ko']=(f'{int(q["ko"])} knockouts.',f'{f} fought {int(q["fi"])} times and won {int(q["wn"])}.')
    if sp=='tennis':
        if q.get('pro') and y and q['pro']-y[0]<=15: o['kid']=(f'A pro in the year {H.lower()} turned {int(q["pro"])-y[0]}.',f'{f} went on to win {q["gs"]} Grand Slam singles titles.')
        m=max((q.get(s) or 0,l) for s,l in(('ao','Australian Open'),('fo','French Open'),('wi','Wimbledon'),('uo','US Open')))
        if m[0]>=5: o['home']=(f'{m[0]} times champion at the {m[1]}.' if m[1]!='Wimbledon' else f'{m[0]} times champion at Wimbledon.',f'{f} won {q["gs"]} Grand Slam singles titles in all.')
        if q.get('ti') and q['ti']>=60: o['many']=(f'{int(q["ti"])} singles titles.',f'{f}, {q["gs"]} of them at Grand Slams.')
    return o
def pl_f(t):
    _,k,x=t.split(':');a,b=facts(k,stats(k))[x];return [Q(lay='fact',v=seed(t)%2,who=[look(k)],head=a,line=b,**act(k,t,1+seed(t)%2))],post(a if sn(k) in a else f'{sn(k)}: {a}',f'{a} {b}\n\n{pick(["What do you remember first?","Did you know that?","Who comes close today?"],t)}\n\n{SRC}',tags([k],sport(k)))
# ---------- on this day: finals and birthdays. Dates are kept here for planning, everything else is read live and the date must agree
MO='January February March April May June July August September October November December'.split()
YR=lambda s:[tuple(x.split(':')) for x in s.split()]
def rom(n):
    o=''
    for v,s in((50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')):
        while n>=v: o+=s;n-=v
    return o
DAY={}
def days():
    if DAY: return DAY
    A=lambda pat,s:DAY.update({pat.format(y):(int(y),int(d[:-2]),int(d[-2:])) for y,d in YR(s)})
    A('{} FIFA World Cup final','1930:730 1934:610 1938:619 1954:704 1958:629 1962:617 1966:730 1970:621 1974:707 1978:625 1982:711 1986:629 1990:708 1994:717 1998:712 2002:630 2006:709 2010:711 2014:713 2018:715 2022:1218 2026:719')
    A('{} European Cup final','1956:613 1957:530 1958:528 1959:603 1960:518 1961:531 1962:502 1963:522 1964:527 1965:527 1966:511 1967:525 1968:529 1969:528 1970:506 1971:602 1972:531 1973:530 1975:528 1976:512 1977:525 1978:510 1979:530 1980:528 1981:527 1982:526 1983:525 1984:530 1986:507 1987:527 1988:525 1989:524 1990:523 1991:529 1992:520') # not 1985: people died at that game
    A('{} UEFA Champions League final','1993:526 1994:518 1995:524 1996:522 1997:528 1998:520 1999:526 2000:524 2001:523 2002:515 2003:528 2004:526 2005:525 2006:517 2007:523 2008:521 2009:527 2010:522 2011:528 2012:519 2013:525 2014:524 2015:606 2016:528 2017:603 2018:526 2019:601 2020:823 2021:529 2022:528 2023:610 2024:601 2025:531 2026:530')
    A('UEFA Euro {} final','1972:618 1976:620 1980:622 1984:627 1988:625 1992:626 1996:630 2000:702 2004:704 2008:629 2012:701 2016:710 2024:714');DAY['UEFA Euro 2020 final']=(2021,7,11)
    A("{} FIFA Women's World Cup final",'1991:1130 1995:618 1999:710 2003:1012 2007:930 2011:717 2015:705 2019:707 2023:820');A('{} Copa América final','2004:725 2007:715 2011:724 2015:704 2016:626 2019:707 2021:710 2024:714')
    for n,d in enumerate('0115 0114 0112 0111 0117 0116 0114 0113 0112 0118 0109 0115 0121 0120 0125 0124 0130 0122 0120 0126 0125 0131 0122 0128 0127 0126 0131 0130 0129 0128 0126 0125 0131 0130 0128 0203 0126 0201 0206 0205 0204 0203 0201 0207 0206 0205 0203 0202 0201 0207 0205 0204 0203 0202 0207 0213 0212 0211 0209 0208'.split(),1): DAY['Super Bowl '+(rom(n) if n!=50 else '50')]=(1966+n,int(d[:2]),int(d[2:]))
    return DAY
def match(w):
    w=re.sub(r'&nbsp;',' ',P.clean(w));b={}
    i=w.lower().find('{{infobox')
    for m in re.finditer(r'^\s*\|\s*([\w ]+?)\s*=[ \t]*(.*?)\s*(?=^\s*\||^\}\})',w[i:i+9000],re.M|re.S): b.setdefault(m[1].lower().replace('_',''),P.flat(re.sub(r'<br ?/?>',' ',m[2])).replace("'''",'').replace("''",'').strip())
    d=b.get('date','');D=None;m=re.search(r'\{\{\s*start date(?: and age)?[^|]*\|(?:df=\w+\|)?(\d{4})\|(\d+)\|(\d+)',d,re.I);j='|'.join(MO);x=re.search(rf"(\d+) ({j}) (\d{{4}})",d);y=re.search(rf"({j}) (\d+), (\d{{4}})",d)
    if m: D=[int(m[1]),int(m[2]),int(m[3])]
    elif x: D=[int(x[3]),MO.index(x[2])+1,int(x[1])]
    elif y: D=[int(y[3]),MO.index(y[1])+1,int(y[2])]
    c=lambda s:re.sub(r'\s+',' ',re.sub(r'\{\{[^{}]*\}\}','',s or '')).strip();nb=lambda s:(lambda x:int(x[0].replace(',','')) if x else None)(re.search(r'\d[\d,]*',c(s)))
    if 'visitor' in b: t=[c(b['visitor']),c(b['home'])];s=[sum(nb(b.get(f'{x}qtr{k}')) or 0 for k in range(1,8)) for x in('visitor','home')]
    else: t=[c(b.get('team1')),c(b.get('team2'))];s=[nb(b.get('team1score')),nb(b.get('team2score'))]
    if not D or None in s or '' in t: raise ValueError('match page not readable')
    return dict(d=D,t=t,s=s,at=nb(b.get('attendance')),ci=c(b.get('city')).split(',')[0],x=c(b.get('details')))
OLD={'West Germany':'Germany','Milan':'AC Milan','Oakland Raiders':'Las Vegas Raiders','Los Angeles Raiders':'Las Vegas Raiders','St. Louis Rams':'Los Angeles Rams','Washington Redskins':'Washington Commanders','China PR':'China'}
def team(n):
    """name for a sentence, kit"""
    m=OLD.get(n,n);k=next((k for D in(C.C,C.N,C.F) for k,r in D.items() if m in(r[2],r[3],r[2].replace('the ',''))),None);s={'Washington Redskins':'Washington','China PR':'China','Milan':'AC Milan'}.get(n,n)
    return s,C.look(k)['kit'] if k else None,k
def pl_o(t):
    if t.startswith('o:b:'):
        k=t.split(':')[2];q=stats(k);y,m,d=q['born'];b=best(k)
        if (m,d)!=tuple((off(k).get('born') or [0,m,d])[1:]): raise ValueError('birthday changed')
        J=[x for x in ranked(k) if x!='gpg'][:3];W=[f'{fnum(q[x],ST[sport(k)][x][2])} {words(k,x)}' for x in J];l=f'{nm(k)}. '+(', '.join(W[:-1])+' and '+W[-1] if len(W)>1 else W[0])+'.';h=f'{sn(k)} was born on this day.' ;return [Q(lay='date',day=str(d),month=MO[m-1].upper(),year=str(y),who=[look(k)],head=h,line=l,**act(k,t))],post(f'{MO[m-1]} {d}, {y}: {sn(k)}',f'On this day in {y}, {nm(k)} was born. The number that stands out today: {fnum(q[b],ST[sport(k)][b][2])} {words(k,b)}.\n\nWhat was the best moment?\n\n{SRC}',tags([k],sport(k),['#onthisday']))
    p=t[2:].replace('_',' ').replace('~',"'").replace('Copa America','Copa América');D=days()[p];v=S.saved('matches',p,lambda:match(S.read('w',p)),lambda o,n,a:(n,n));y,m,d=v['d'];sb=p.startswith('Super')
    if (y,m,d)!=tuple(D): raise ValueError('the date does not agree '+p)
    (a,b),(x,z)=v['t'],v['s'];w=re.search(r'(\S.*?) won (\d+[–-]\d+) on penalties',re.sub(r'^After [\w ]*?extra time\s*','',v['x']))
    if x==z and not w: raise ValueError('no winner '+p)
    if x!=z: W,L=(a,b) if x>z else (b,a)
    else: W=w[1].strip();L=b if W==a else a
    if W not in(a,b): raise ValueError('winner not readable '+p)
    (wn,wk,wi),(ln,lk,_)=team(W),team(L);A,B=max(x,z),min(x,z);th='the ' if sb and wn!='Washington' else '';et='extra time' in v['x']
    name=re.sub(r'^\d+ | final$|^UEFA | \d+ final$','',re.sub(r'^\d+ (FIFA |UEFA )?','',p)) if not sb else p;name={'Euro 2020':'Euro 2020'}.get(name,name);name=re.sub(r' final$','',name)
    if p.startswith('UEFA Euro'): name=p[5:-6]
    nick=lambda n:n.split()[-1] if sb and n!='Washington' else the(n)
    if x==z: h=f'{cap(the(wn))} win it on penalties.';ln2=f'{name} final in {v["ci"]}: {A}–{B} against {the(ln)}, then {w[2]} in the shootout.'
    elif sb: h=f'{wn} {"win" if wn=="Washington" else "win"} {name}.' if wn=='Washington' else f'The {nick(wn)} win {name}.';ln2=f'{A}–{B} against {"the " if ln!="Washington" else ""}{ln}.'+(f' {v["at"]:,} people watched it in {v["ci"]}.' if v['at'] and v['ci'] else '')
    else: h=f'{cap(the(wn))} beat {the(ln)} {A}–{B}.';ln2=f'{name} final, {v["ci"]}'+(', after extra time.' if et else '.')+(f' {v["at"]:,} people were in the stadium.' if v['at'] and v['at']>9999 else '')
    return [Q(lay='date',day=str(d),month=MO[m-1].upper(),year=str(y),kit=wk,head=h,line=ln2,prop='cup' if not sb else 'gridball')],post(f'{MO[m-1]} {d}, {y}: {h}',f'On this day in {y}: {h} {ln2}\n\nWhere does this final rank for you?\n\n{SRC}',(['#onthisday']+(['#'+re.sub(r'\W','',re.sub('^the ','',clname(wi)))] if wi else [])+SPT['nfl' if sb else 'soccer']+['#sportshistory'])[:5])
def pl_x(t):
    """the verdict of a reel of the last days, told by its own film file"""
    r=t[2:];n='x'+hashlib.md5(r.encode()).hexdigest()[:8]
    subprocess.run([sys.executable,'topics.py','make',r,n],check=True,cwd=HERE,timeout=600,stdout=subprocess.DEVNULL);f=f'{HERE}/out/{n}.json';o=json.load(open(f));os.remove(f)
    v=next(b for b in o['beats'] if b['kind']=='verdict');D=[b for b in o['beats'] if b['kind']=='duel']
    if o['format']!='duel' or not v.get('win') or len(D)<4: raise ValueError('no verdict to tell')
    W,L=[o['who'][k] for k in([v['win']]+[k for k in o['who'] if k!=v['win']])][:2];s=sorted(v['score'],reverse=True);wn=[b['label'].title().replace("D'O","d’O") for b in D if b[b['win']]['k']==v['win']] if all(b['win'] in 'ab' for b in D) else []
    return [Q(lay='result',who=[W,L],score=s,line='Lines won: '+', '.join(wn[:3])+'.' if wn else v.get('line',''),act='celebrate',t=1.4)],post(f'{W["full"]} takes it {s[0]}–{s[1]}',f'You saw the reel, here is the entry: {W["full"]} {s[0]}, {L["full"]} {s[1]}.\n\nIs the Ledger right this time?\n\n{SRC}',[TAG(W['full']),TAG(L['full'])]+SPT[o.get('sport','soccer')]+['#sportshistory'])
MAKE=dict(n=pl_n,d=pl_d,g=pl_g,t=pl_t,c=pl_c,k=pl_k,f=pl_f,r=pl_r,o=pl_o,x=pl_x)
# ---------- the year
def plan():
    """every topic whose saved numbers carry it: [{t, kind, sport, who, w}], best first. No network"""
    global MEMO
    keep,off0,MEMO=MEMO,S.OFF,{};S.OFF='1';o=[]
    with contextlib.redirect_stdout(open(os.devnull,'w')): return plan1(o,keep,off0)
def plan1(o,keep,off0):
    global MEMO
    def add(t,who,w,sp=None):
        try: MAKE[t[0]](t)
        except (ValueError,KeyError,S.Offline,TypeError,IndexError,AttributeError,ZeroDivisionError): return False
        o.append(dict(t=t,kind=t[0],sport=sp or sport(who[0]),who=who,w=round(w,2)));return True
    try:
        A=[k for k in [*P.P,*U.P] if k in S.box('players') or k in S.box('us')];A.sort(key=lambda k:(-fame(k),k))
        for k in A:
            if fame(k)<7.5: continue
            sp=sport(k);n=0
            for s in sorted(ST[sp],key=lambda s:-ST[sp][s][3]*(1 if s!='gpg' else .8)):
                if n<3 and s!='lo' and stats(k).get(s) and add(f'n:{k}:{s}',[k],fame(k)+ST[sp][s][3]/1.8-1-n*.8): n+=1
            for i,x in enumerate(facts(k,stats(k))):
                if i<4: add(f'f:{k}:{x}',[k],fame(k)+.8-i*.6)
            add(f'g:{k}',[k],fame(k)+.6)
        for K,L in((dict(),160),):
            c=[]
            for a,b in itertools.combinations(A,2):
                if sport(a)!=sport(b) or lady(a)!=lady(b) or min(fame(a),fame(b))<8: continue
                s=fame(a)+fame(b)-.6*abs(fame(a)-fame(b))
                if IN(a): s+=1.2*(P.P[a][12]==P.P[b][12])+.7*(P.P[a][3]==P.P[b][3])-.25*abs(int(P.P[a][10])-int(P.P[b][10]))/10+.5*(P.P[a][4]==P.P[b][4]);s-=3*((P.P[a][12]=='g')!=(P.P[b][12]=='g'))
                else:
                    va,vb=[{x for x,v in stats(k).items() if v and x in ST[sport(k)]} for k in(a,b)];s+=1.4*len(va&vb)/max(1,len(va|vb))-1
                c.append((s+(seed(a+b)%100)/160,a,b))
            c.sort(reverse=True);cnt={};n={0:0,1:0}
            for s,a,b in c:
                u=int(not IN(a))
                if cnt.get(a,0)>=5 or cnt.get(b,0)>=5 or n[u]>=(60 if u else 120): continue
                R=rows(a,b,5,f'd:{a}:{b}');z=min(sum(q[3]==w for q in R) for w in'ab')
                if z and add(f'd:{a}:{b}',[a,b],s/2-.4+.4*z): cnt[a]=cnt.get(a,0)+1;cnt[b]=cnt.get(b,0)+1;n[u]+=1
        E_=[*C.DERBY,('manutd','real'),('barca','bayern'),('ajax','milan'),('juve','real'),('chelsea','mancity'),('boca','river'),('liverpool','milan'),('n_ar','n_br'),('n_br','n_de'),('n_es','n_it'),('n_en','n_fr'),('n_ar','n_uy'),('n_mx','n_us'),('n_de','n_it'),('n_nl','n_pt'),('celtics','lakers'),('bulls','warriors'),('heat','knicks'),('sanant','bulls'),('cowboys','niners'),('steelers','patriots'),('chiefs','packers'),('giants','eagles'),('america','chivas'),('miami','galaxy')]
        for a,b in dict.fromkeys(tuple(x) for x in E_): add(f'd:{a}:{b}',[a,b],(C.fame(a)+C.fame(b))/2+.3,'soccer' if a not in C.F else C.F[a][4])
        for k in [*C.C,*C.N,*C.F]: add(f'c:{k}',[k],C.fame(k),C.F[k][4] if k in C.F else 'soccer')
        for i,l in lists().items():
            w=C.fame(i.split('.')[0])-1.1 if '.' in i else 9.6-.4*(i in('por','ned','arg','bra','fra','pokal','copa','hwdef','plpens'));add(f't:{i}',[],w,l[3]);add(f'r:{i}',[],w-.1,l[3])
        for i,g in groups().items(): add(f't:{i}',[],8.2-.4*i.endswith('.2'),g[4])
        c=[]
        for x in itertools.combinations([k for k in A if fame(k)>=8.3 and not(IN(k) and P.P[k][12]=='g')],3):
            if len({sport(k) for k in x})>1 or len({lady(k) for k in x})>1: continue
            if IN(x[0]):
                D=[int(P.P[k][10]) for k in x]
                if len({P.P[k][12] for k in x})>1 or max(D)-min(D)>10: continue
                s=2*(len({P.P[k][3] for k in x})==1)+.4*(len({P.P[k][3] for k in x})==3)-.04*(max(D)-min(D))
            else: s=.6
            c.append((sum(map(fame,x))/3+s*.4+(seed(''.join(x))%100)/140,x))
        c.sort(reverse=True);cnt={};n={0:0,1:0}
        for s,x in c:
            u=int(not IN(x[0]))
            if max(cnt.get(k,0) for k in x)>=4 or n[u]>=(34 if u else 75): continue
            x=sorted(x,key=lambda k:seed(k+x[0]))
            if add('k:'+':'.join(x),x,s):
                n[u]+=1
                for k in x: cnt[k]=cnt.get(k,0)+1
        for p,(y,m,d) in days().items():
            if y<datetime.date.today().year or datetime.date(y,m,d)<datetime.date.today(): o.append(dict(t='o:'+p.replace(' ','_').replace("'",'~').replace('é','e'),kind='o',sport='nfl' if p[:5]=='Super' else 'soccer',who=[],w=9 if 'World Cup' in p else 8.7 if 'Super' in p else 8.6 if 'Champions' in p else 8.2,date=[m,d]))
        for k in A:
            b=off(k).get('born')
            if b and fame(k)>=8.4 and add(f'o:b:{k}',[k],fame(k)-.6): o[-1]['date']=b[1:]
    finally: MEMO,S.OFF=keep,off0
    o.sort(key=lambda x:(-x['w'],x['t']));return o
SHARE=dict(n=17,d=13,g=12,t=11,c=11,k=11,f=15,r=2,o=7,x=2)
def choose(used,recent,today=None):
    """what to print next, best first: every kind gets its share, one plate in four is about US sports, nobody comes back within two weeks"""
    today=today or datetime.date.today();U_=set(used);L=[x for x in plan() if x['t'] not in U_];by=lambda t:'soccer' if re.search(r':n_',t) or len(t.split(':'))<2 or not any(k in U.P or k in C.F for k in re.split(r'[:.]',t)) and not re.search('nba|nfl|superbowl|Super_Bowl|boxing|tennis',t) else 'us'
    N=len(used);cnt={k:sum(t[0]==k for t in used) for k in SHARE};us=sum(by(t)=='us' for t in used)*4<=N-2 and N>1;last=[t[0] for t in used[-2:]];seen={k for t in used[-26:] for k in t.split(':')[1:]};reel={k for t in recent[:8] for k in re.split(r'[^a-z0-9_]+',str(t).lower())};O=[]
    if recent and cnt['x']*50<=N*SHARE['x'] and N>8: O=[dict(t='x:'+r,kind='x',sport='soccer',who=[],w=9) for r in recent[1:7] if 'x:'+r not in U_ and re.search('duel',str(r))]
    def val(x):
        if x['kind']=='o':
            if x['date']!=[today.month,today.day]: return -99
            if any(t[0]=='o' for t in used[-7:]) and not 'FIFA_World_Cup' in x['t'] or 'o' in last: return -50   # a calendar gets boring
            return 60+x['w'] if x['w']>=8.6 else 8+x['w']
        lack=(N+6)*SHARE[x['kind']]/sum(SHARE.values())-cnt[x['kind']]
        return x['w']*1.5+2.2*lack-14*(x['kind'] in last)-9*len(set(x['who'])&seen)-4*len(set(x['who'])&reel)-7*((x['sport']!='soccer')!=us)+(seed(x['t']+str(today))%100)/60
    L=[x for x in L if val(x)>-40];L.sort(key=lambda x:-val(x));return (O[:2] if cnt['x']==0 or 'x' not in last else [])+L
def make(t,i,no=1):
    pics,cap_=MAKE[t[0]](t);cap_={k:re.sub(r'\.\.(?!\.)','.',v) for k,v in cap_.items()};cap_['title']=cap(cap_['title'])
    for j,p in enumerate(pics): p.update(seed=(seed(t)+j*13)%9999,plate=no)
    os.makedirs(f'{HERE}/out',exist_ok=True);json.dump(pics,open(f'{HERE}/out/{i}.pics.json','w'),ensure_ascii=False)
    subprocess.run(['node','scripts/brand.mjs','card',i],check=True,cwd=HERE,timeout=1500)
    F=[f'out/{i}_{j+1}.jpg' for j in range(len(pics))] if len(pics)>1 else [f'out/{i}.jpg']
    for f in F:
        b=open(f'{HERE}/{f}','rb').read();m=re.search(rb'\xff[\xc0\xc2]\x00\x11\x08(..)(..)',b,re.S)
        if len(b)<60000 or not m or (int.from_bytes(m[1],'big'),int.from_bytes(m[2],'big'))!=(1350,1080): raise ValueError('picture not right '+f)
    json.dump(Q(topic=t,kind=t[0],caption=cap_,files=F,src=S.links()),open(f'{HERE}/out/{i}.card.json','w'),ensure_ascii=False,indent=1);S.store();return F
def main(a):
    if a[:1]==['plan']: print(json.dumps(plan(),ensure_ascii=False));return 0
    if len(a)!=3 or a[0]!='make': print(__doc__);return 2
    used,recent=[json.loads(os.environ.get(v) or '[]') for v in('CARD_USED','CARD_RECENT')];no=int(os.environ.get('CARD_NO') or len(used)+1)
    if a[1]!='auto': make(a[1],a[2],no);return 0
    for n,x in enumerate(choose(used,recent)[:14]):
        try: make(x['t'],a[2],no);print('card',x['t']);return 0
        except Exception as e: MEMO.clear();print('  not this one:',x['t'],repr(e)[:160],flush=True)
    return 1
if __name__=='__main__': sys.exit(main(sys.argv[1:]))

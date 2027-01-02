"""New films every day, about what America looks up right now. `python3 topics.py fresh` once a morning:
Wikipedia's page views, the sports news of its current events page and birthdays give the subjects; a language model invents a film for each one from numbered
sentences of the fetched pages; everything it says is checked against these sentences, by rules and by a second, sceptical pass. What fails twice is dropped.
snap/fresh.json = today's films (valid 48 h), snap/fresh_used.json = memory of all earlier reels. No key, no network, no luck: the year plan fills in."""
import datetime as D,difflib,json,os,re,time,unicodedata,urllib.parse
import sources as S,check,words as W,numcheck,jury
import topics as Q
try:
    from zoneinfo import ZoneInfo;NY=ZoneInfo('America/New_York')
except Exception: NY=D.timezone(D.timedelta(hours=-5))
WANT,TRIES,HOURS=3,7,48
F1,F2=Q.HERE+'/snap/fresh.json',Q.HERE+'/snap/fresh_used.json'
def load(f,e): 
    try: return json.load(open(f))
    except Exception: return e
def dump(f,x): os.makedirs(os.path.dirname(f),exist_ok=True);json.dump(x,open(f+'.new','w'),ensure_ascii=False,indent=0);os.replace(f+'.new',f)
now=lambda:D.datetime.now(NY)
# ---------- memory: what was already told, so that nothing sounds the same twice
norm=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower());like=lambda a,b:difflib.SequenceMatcher(None,norm(a),norm(b)).ratio()
def shape(f): return ' '.join(b['kind'] for b in f['beats'])
def remember(f):
    """called for every film that is made, planned or fresh"""
    M=load(F2,[]);M=[m for m in M if m['t']!=f['topic']];M.append(dict(t=f['topic'],who=list(f['clubs'] or f['who'])[:5],hook=f['hook'],first=f['beats'][0]['say'],last=f['beats'][-1]['say'],shape=shape(f)));dump(F2,M[-900:])
def worn(f,strict=True):
    """what in this film was heard before: list of complaints"""
    M=[m for m in load(F2,[]) if m['t']!=f['topic']];e=[];first,last=f['beats'][0]['say'],f['beats'][-1]['say']
    if any(like(f['hook'],m['hook'])>(.72 if strict else .97) for m in M[-(300 if strict else 12):]): e.append(f"the hook '{f['hook']}' was used before")
    if any(like(first,m['first'])>(.62 if strict else .85) for m in M[-(300 if strict else 40):]): e.append(f"the opening line '{first}' sounds like an earlier reel")
    if any(like(last,m['last'])>(.8 if strict else .97) for m in M[-(25 if strict else 4):]): e.append(f"the closing question '{last}' was used recently")
    if strict and any(shape(f)==m['shape'] for m in M[-40:]): e.append('the order of beats is the same as in an earlier reel: '+shape(f))
    return e
WORN=r"you won.t believe|let that sink in|game.?changer|buckle up|mind.?blowing|in the world of|here.s the thing|goosebumps|fasten your|little did|the rest is history|stay tuned|what a story|defied the odds|against all odds|cemented|testament to|not all heroes|ladies and gentlemen|did you know that"
WHEN=r'\b(today|yesterday|tonight|last night|tomorrow|this morning|this evening|just now|hours ago)\b'
BAN=r"\b(died|dies|death|dead|killed|killing|murder\w*|funeral|suicid\w*|cancer|tumou?r|illness|disease|injur\w*|surgery|hospital\w*|concussion|arrest\w*|police|jail|prison|convict\w*|lawsuit|sued|court case|accus\w*|alleg\w*|rape\w*|assault\w*|abuse\w*|harass\w*|racis\w*|doping|steroid\w*|drugs?|cocaine|betting|gambl\w*|odds|bookmaker\w*|scandal\w*|divorc\w*|wife|husband|girlfriend|boyfriend|married|marriage|pregnan\w*|dating|sexual\w*|gay|lesbian|muslim|christian|religio\w*|war|military|shooting|gun|politic\w*|president|trump|biden|immigra\w*|crash|coma)\b"
# ---------- what is hot
UAPI='https://wikimedia.org/api/rest_v1/metrics/pageviews/'
def views(day): return {a['article'].replace('_',' '):a['views'] for a in json.loads(S.get(UAPI+f'top/en.wikipedia/all-access/{day:%Y/%m/%d}'))['items'][0]['articles']}
def jump(t,day):
    """how many times more than usual: yesterday against the 30 days before"""
    a,b=day-D.timedelta(days=32),day;L=[x['views'] for x in json.loads(S.get(UAPI+f"per-article/en.wikipedia/all-access/user/{urllib.parse.quote(t.replace(' ','_'),safe='')}/daily/{a:%Y%m%d}/{b:%Y%m%d}"))['items']]
    return L[-1],L[-1]/max(1,sorted(L[:-3])[len(L[:-3])//2]) if len(L)>8 else 1
SPORT=[('nfl',r'american football|\bNFL\b|super bowl'),('nba',r'basketball|\bW?NBA\b'),('soccer',r'footballer|soccer|association football|football club|fifa|uefa|premier league|la liga|champions league|football (match|team|tournament|competition|season)|major league soccer'),('tennis',r'tennis|wimbledon'),('boxing',r'\bboxer\b|\bboxing (match|bout|event|champion)|heavyweight')]
OUT=r'wrestl|cricket|rugby|gaelic|australian rules|canadian football|college|darts|esports|manga|film|series|actor|actress|singer|musician|politic|businessm|journalist|broadcaster|commentator|referee|murder|sexual|abuse|disaster|kickbox|mixed martial|video game|stadium disaster|television|streamer|youtuber|influencer|list of'
def kind(desc,title):
    s=desc+' '+title
    if re.search(OUT,s,re.I): return None
    m=re.search(r'\((\d{4})\s*[–-]\s*(\d{4})\)',desc)
    if m and int(m[2])-int(m[1])<60: return None   # somebody who died young is not a subject for us
    return next((k for k,r in SPORT if re.search(r,s,re.I)),None)
def describe(T):
    """short description of many pages, 50 per request"""
    o={}
    for i in range(0,len(T),50):
        q=json.loads(S.get(S.API+'action=query&prop=description&redirects=1&titles='+urllib.parse.quote('|'.join(T[i:i+50]))))['query'];r={x['from']:x['to'] for x in q.get('normalized',[])+q.get('redirects',[])};d={p['title']:p.get('description','') for p in q['pages']}
        for t in T[i:i+50]:
            u=r.get(t,t);u=r.get(u,u);o[t]=(u,d.get(u,''))
    return o
def news(day):
    """[(sentence, linked titles)] from the sports part of the current events page"""
    try: w=S.page('w',f'Portal:Current events/{day.year} {day:%B} {day.day}')[1]
    except Exception: return []
    o=[];on=False
    for l in w.split('\n'):
        if l.startswith("'''") or l.startswith(';'): on='sport' in l.lower()
        elif on and l.startswith('*'):
            t=re.sub(r'\[https?:[^\]]*\]','',Q.K.flat(re.sub(r"''+",'',l))).strip('* ').strip()
            if len(t)>40: o.append((t,[x.split('|')[0] for x in re.findall(r'\[\[([^\]]+)\]\]',l)]))
    return o
def hot(n=12):
    t0=now().date();got={};days=0;last=None
    for k in range(1,5):
        d=t0-D.timedelta(days=k)
        try: V=views(d)
        except Exception as e: print('  no page views for',d,repr(e)[:60]);continue
        last=last or d;days+=1
        for a,v in V.items(): got[a]=got.get(a,0)+v*(1 if days==1 else .35)
        if days==3: break
    if not got: raise RuntimeError('no page views')
    T=[a for a in sorted(got,key=lambda a:-got[a]) if ':' not in a[:14] and not a.startswith(('.','List of'))][:700];I=describe(T);C={}
    for a in T:
        u,desc=I[a];s=kind(desc,u)
        if s and u not in C: C[u]=dict(title=u,sport=s,desc=desc,v=got[a],news=[])
    for k in range(0,3):
        for s,L in news(t0-D.timedelta(days=k)):
            for u in L:
                if u in C: C[u]['news'].append(s);C[u]['v']*=1.5
    H=sorted(C.values(),key=lambda x:-x['v'])[:26]
    watch=[(p[2],'soccer') for k,p in Q.P.P.items() if Q.fame(k)>=9 and int(p[10])>=2010]+[(r[3],'soccer') for k,r in Q.K.C.items() if Q.fame(k)>=9]+[(t,'soccer') for t in(f'{t0.year-(t0.month<7)}–{str(t0.year+(t0.month>=7))[2:]} {c}' for c in('Premier League','La Liga','UEFA Champions League'))]
    H+=[dict(title=t,sport=s,desc='soccer',v=0,news=[],watch=1) for t,s in watch if t not in C]   # soccer rarely gets into the top thousand of America
    for x in H:
        try: x['views'],x['jump']=jump(x['title'],last)
        except Exception: x['views'],x['jump']=int(x['v']),1
        x['heat']=x['views']**.5*min(8,x['jump'])**.8*(1.5 if x['sport']=='soccer' else 1)
    for box,PP in(('players',Q.P.P),('us',Q.U.P)):   # birthdays of the people we know
        for k,p in PP.items():
            b=((S.box(box).get(k) or {}).get('v') or {}).get('born')
            if b and (b[1],b[2])==((t0+D.timedelta(days=0)).month,t0.day) and Q.fame(k)>=8:
                y=next((x for x in H if x['title']==p[2]),None) or dict(title=p[2],sport=Q.sport(k),desc='birthday',views=0,jump=1,heat=600,news=[]);y['birthday']=f"{Q.full(k)} was born on {D.date(*b):%B} {b[2]}, {b[0]}.";y['heat']*=1.4
                if y not in H: H.append(y)
    M=load(F2,[])[-40:];old={m['t'].split(':')[2] for m in M if m['t'].startswith('fresh:')}
    H=[x for x in sorted(H,key=lambda x:-x['heat']) if slug(x['title']) not in old];o=[]   # not the same subject again within some two weeks
    for x in H:
        if len(o)<n and sum(y['sport']==x['sport'] for y in o)<(n*2//3 if x['sport']=='soccer' else 4): o.append(x)
    return o
slug=lambda t:re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',t.lower().replace('ø','o').replace('ł','l').replace('đ','d')).encode('ascii','ignore').decode()).strip('-')[:40]
# ---------- the sentences a film may use
def prose(w):
    w=Q.P.clean(w);w=re.sub(r'\{\{(?:convert|cvt)\|([\d.,]+)\|(\w+)[^{}]*\}\}',r'\1 \2',w);w=re.sub(r'\{\{(?:nowrap|small|lang\|\w+)\|([^{}]*)\}\}',r'\1',w)
    for _ in range(6): w=re.sub(r'\{\{[^{}]*\}\}','',w)
    w=re.sub(r'\{\|.*?\n\|\}','',w,flags=re.S);w=re.sub(r'\[\[(?:File|Image|Category):(?:[^\[\]]|\[\[[^\]]*\]\])*\]\]','',w);w=re.split(r'\n==+\s*(?:References|External links|Notes|See also|Further reading|Filmography|Personal life|Controvers\w+|Legal\w*|Politic\w*|Discography)[^\n]*',w)[0]
    o=[]
    for p in w.split('\n'):
        p=re.sub(r'\s+',' ',re.sub(r"''+",'',re.sub(r'<[^>]+>','',Q.K.flat(p)))).replace('’',"'").replace('&nbsp;',' ').strip()
        if len(p)<40 or p[0] in '|!{}=*#:;[': continue
        for s in re.split(r'(?<=[a-z0-9)\]"\'][.!?])\s+(?=[A-Z"\'])',p):
            if 35<=len(s)<=420 and s.count('|')==0: o.append(s)
    return o
TEXT={}
def fetch(T):
    """the pages as they stand now (news needs the newest text), a few per request"""
    T=[t for t in T if t not in TEXT]
    for i in range(0,len(T),8):
        c=''
        while 1:
            j=json.loads(S.get(S.API+'action=query&prop=revisions&rvprop=content&rvslots=main&titles='+urllib.parse.quote('|'.join(T[i:i+8]))+c));N={z['to']:z['from'] for z in j['query'].get('normalized',[])}
            for p in j['query']['pages']:
                if 'revisions' in p: TEXT[N.get(p['title'],p['title'])]=p['revisions'][0]['slots']['main']['content']
            if 'continue' not in j: break
            c=''.join(f'&{a}={urllib.parse.quote(str(b))}' for a,b in j['continue'].items())
def dossier(x):
    """numbered sentences about a subject; None when the news about it is nothing to make a film of"""
    fetch([x['title']]);w=TEXT[x['title']];L=prose(w);t=now().date();mon=[f'{(t-D.timedelta(days=k)):%B %Y}' for k in(0,20)]+[f'{(t-D.timedelta(days=k)):%B}' for k in(0,20)];sea=[f'{t.year}',f'{t.year-(t.month<7)}–{str(t.year+(t.month>=7))[2:]}']
    new=[s for s in L if any(m in s for m in mon[:2])];recent=new+[s for s in L if s not in new and any(q in s for q in sea)][-22:]
    if any(re.search(BAN,s,re.I) for s in new) or re.search(r'death_date\s*=\s*\{\{[^}]*'+str(t.year),w): return None
    rec=[s for s in L[8:] if re.search(r'\b(record|first|youngest|oldest|most|only|since|consecutive|never|fastest)\b',s) and re.search(r'\d',s)][:26]
    keep=[s for s in dict.fromkeys(L[:9]+rec+recent) if not re.search(BAN+r'|poverty|biological|shelter|orphan|homeless|grandmother|foster',s,re.I)][:62]
    if len(keep)<8: return None
    out=[(f'S{i+1}',s,x['title']) for i,s in enumerate(keep)]
    for i,s in enumerate(x.get('news',[])[:3]+([x['birthday']] if x.get('birthday') else [])): 
        if not re.search(BAN,s,re.I): out.append((f'N{i+1}',s,'Portal:Current events' if s in x.get('news',[]) else x['title']))
    return out
def book(sport,extra=()):
    """our own checked numbers as sentences: legends to compare with, and record lists"""
    o=[];K_=[k for k in(Q.P.P if sport=='soccer' else Q.U.P) if (sport=='soccer' or Q.sport(k)==sport)];K_=list(dict.fromkeys([*extra,*sorted(K_,key=lambda k:-Q.fame(k))[:14]]));off,S.OFF=S.OFF,'1'
    try:
        for k in K_:
            try:
                d=Q.dom(k);q=Q.values(k,d);v=[f"{Q.lowc(m[0])}{' ('+m[1].lower()+')' if m[1] and d not in('nba','wnba') else ''} {W.shown(q[t],m[2])}" for t,m in Q.M[d].items() if q.get(t) is not None]
                o.append((f'D{len(o)+1}',f'{Q.full(k)} [{k}]: '+'; '.join(v)+'.',Q.pages('guess:'+k)[0]))
            except Exception: pass
        import tops
        for i,r in tops.L.items():
            if r[1]!=sport or f'{i}' not in S.box('tops') or i in('wtransfer',): continue
            L=S.box('tops')[i]['v'];o.append((f'D{len(o)+1}',f"Record list, {Q.lowc(r[9])} ({r[10].lower()}): "+', '.join(f'{n+1}. {a} {b:,}' for n,(a,b) in enumerate(L[:8]))+'.',r[3].replace('LBA+',tops.LBA).replace('NFLC+',tops.NFLC)))
    finally: S.OFF=off
    return o[:46]
# ---------- the language model
MOCK=os.environ.get('FRESH_MOCK');QUICK=os.environ.get('FRESH_QUICK');CALLS=[0]
def ask(prompt,ok,temp=.9,schema=None,patient=150,small=False,best=False):
    """tests: FRESH_MOCK = a file with a list of answers, used one after the other"""
    CALLS[0]+=1
    if MOCK:
        L=json.load(open(MOCK));a=L[CALLS[0]-1] if CALLS[0]<=len(L) else None;return ok(a) if a is not None else None
    import speech;time.sleep(5);return speech.ask(prompt,ok,120 if QUICK else 300,temp,schema,0 if small else min(patient,45) if QUICK else patient,small,best)
KEYS=lambda sp:', '.join(sorted((k for k in(Q.P.P if sp=='soccer' else Q.U.P) if sp=='soccer' or Q.sport(k)==sp),key=lambda k:-Q.fame(k))[:90])
SCHEMA='''BEATS you can combine in any order and number (8 to 13 in one film). Every beat: {"kind":…, "say":"spoken line", "cite":["S3","D1"], …data}
hook   {"who":[keys] or "clubs":[keys], "text"}      always first: the conflict in one glance. text = max 5 words, 26 letters, CAPITALS
intro  {"who":key,"line"}                            one person rises, line max 22 letters
scene  {"place","who":[{"k":key,"act","kid":true for childhood}],"prop"?,"text"?}   a picture that shows a moment. place: stadium training street dressing tunnel home rain snow airport podium court ring gridiron. act: stand walk run kick header save jump celebrate kneel sit sad point lift carry hug shake juggle dribble dunk throw punch serve sign. prop: ball basketball gridball glove racket cup crown goldbar goal bench cone hoop lamp door bed house plane suitcase radio cornerflag quill coin. text max 22 letters
count  {"label","sub","k":key,"v":number}            one number grows huge. label max 22 letters, sub max 24
duel   {"label","sub","a":{"k":key,"v":number},"b":{"k":key,"v":number}}   two numbers race each other
rank   {"label","sub","rows":[{"k":key or "n":"NAME","v":number}]}         2 to 6 rows
race   {"use":"race:<what>:key-key-key"}             career race by age from our own data. what: cg club goals, ig country goals, pts NBA points, ptd touchdown passes, gs Grand Slams, ko knockouts. No cite needed
clue   {"type":"club|year|country|number|trophy|text","text","sub"}  +  wait {"text","sec":3}  +  reveal {"k":key,"line"}    a riddle: 3 to 6 clues, wait, reveal
verdict{"win":key or null,"line"}                    a name is written into the golden record book. line max 26 letters
ask    {"text"}                                      always last: a real question. text max 30 letters, ends with ?'''
RULES='''RULES
- Only facts from the numbered sentences. Every number, name, date and claim in "say", "text", "label", "line" must be in the sentences you cite in that beat. A sum or difference is allowed if you add "calc":"146-126=20".
- Never: deaths, injuries, illness, crime, scandals, betting, politics, religion, private life, family, insults, "better" without a number. Respect everybody.
- The film goes out within two days: never say today, yesterday, tonight. "This week" is fine.
- Voice: an excited friend who knows everything. American English, short, warm, a little funny, never like an ad. 8 to 22 words per line, 130 to 160 words in total. Say soccer, not football. Numbers in "say" as words.
- The first line must open a question that hurts not to know. The payoff comes in the last two beats before the ask. Something changes in every beat.
- The subject himself (or the club) is on screen: in the hook, in most scenes and in the verdict. Every scene has at least one person in "who". Nobody appears who is not talked about.
- A number needs its unit and meaning on screen: label + sub answer "how many of what, for whom", e.g. "YEARS OLD" + "LIVERPOOL'S YOUNGEST IN EUROPE". Pick numbers that make a jaw drop. No money amounts with decimals, no day counts.
- An age belongs to its moment: "at seventeen" or "back then". Never call somebody by an age he no longer has. Keep every limit of a record ("for his club", "in the FA Cup").
- No worn-out phrases (you won't believe, let that sink in, game changer, buckle up, the rest is history, against all odds, …).
- people: use the known keys if they exist. Somebody else gets a short key and an entry in "cast": {"key":"…","full":"Full Name","no":"9","kit":["#shirt","#second","#shorts","#socks"],"hair":"crop|side|quiff|curly|curlymop|afro|dreads|shoulder|long70|ponytail|bun|mohawk|bald|receding|slick|wavy|shaggy|wedge|braids","hc":"black|brown|blond|ginger|grey","beard":""|"stubble"|"goatee"|"full"|"moustache","sk":0-5,"f":"m"|"w"}. Same for clubs in "clubs": {"key":"…","full":"Name","kit":[…]}. Plain colours, no logos.'''
_s,_n,_a={'type':'string'},{'type':'number'},lambda z,**k:dict(type='array',items=z,**k)
def _o(need,**p): return dict(type='object',properties=p,required=need.split())
_v=_o('k v',k=_s,v=_n)
IDEAS=_o('ideas',ideas=_a(_o('n angle structure legends look',n=dict(type='integer'),angle=_s,structure=_s,legends=_a(_s),look=_s)))
FILM=_o('title hook ask cast clubs beats caption look',title=_s,hook=_s,ask=_s,cast=_a(_o('key full',key=_s,full=_s,no=_s,kit=_a(_s),hair=_s,hc=_s,beard=_s,sk=dict(type='integer'),f=_s)),clubs=_a(_o('key full',key=_s,full=_s,kit=_a(_s))),
    beats=_a(_o('kind say cite',kind=dict(type='string',enum='hook intro scene count duel rank race clue wait reveal verdict ask'.split()),say=_s,cite=_a(_s),who=_a(_o('k',k=_s,act=_s,kid=dict(type='boolean'))),clubs=_a(_s),text=_s,line=_s,place=_s,prop=_s,label=_s,sub=_s,k=_s,v=_n,calc=_s,a=_v,b=_v,rows=_a(_o('v',k=_s,n=_s,v=_n)),use=_s,type=_s,win=_s)),
    caption=_o('title text',title=_s,text=_s),look=_s)
WRONG=_o('wrong',wrong=_a(_o('line fact why',line=dict(type='integer'),fact=dict(type='boolean'),why=_s)))
SHOW='''AN EXAMPLE OF THE FORM (another subject, do not copy its words, structure or sentence numbers):
[{"kind":"hook","who":["q"],"text":"FIRST GOAL OF THE CUP","say":"A whole World Cup is waiting, and one man gets to go first. Who?","cite":["S17"]},
{"kind":"scene","place":"street","who":[{"k":"q","act":"dribble"}],"text":"BORN IN COLOMBIA","say":"He was born in Colombia, and he even played for its youth teams.","cite":["S2","S11"]},
{"kind":"count","label":"LEAGUE GOALS","sub":"SAUDI PRO LEAGUE","k":"q","v":33,"say":"Thirty-three league goals in one season. He passed Ivan Toney at the very end.","cite":["S14"]},
{"kind":"verdict","win":"q","line":"THE OPENING GOAL","say":"Every World Cup has one first goal. This one has his name on it.","cite":["S17"]},
{"kind":"ask","text":"WHICH SHIRT WOULD YOU PICK?","say":"Two countries want you. How do you choose?","cite":[]}]'''
PROP=set('ball basketball gridball glove racket cup crown goldbar goal bench cone hoop lamp door bed house plane suitcase radio cornerflag quill coin'.split())
def tidy(a):
    """lists of people and clubs become tables, empty fields go"""
    if isinstance(a,dict):
        for k in('cast','clubs'):
            if isinstance(a.get(k),list): a[k]={str(z['key']):{q:v for q,v in z.items() if q!='key'} for z in a[k] if isinstance(z,dict) and z.get('key')}
        for b in a.get('beats') or []:
            if isinstance(b,dict):
                for k in [k for k in b if b[k] in(None,'',[]) and k not in('cite','say')]: del b[k]
                b.pop('txt',None);w=b.get('who')   # the one form for people of the schema becomes the form each beat wants
                if isinstance(w,list) and b.get('kind') in('hook','intro'): w=[str(z.get('k')) if isinstance(z,dict) else str(z) for z in w];b['who']=w if b['kind']=='hook' else w[0]
                if b.get('kind')=='scene':
                    b['who']=[z if isinstance(z,dict) else dict(k=str(z)) for z in (w if isinstance(w,list) else [w] if w else [])];b['place']=b.get('place') if b.get('place') in check.PLACE else 'stadium'
                    for z in b['who']: z['act']=z['act'] if z.get('act') in check.ACT else {'score':'kick','shoot':'dunk' if b['place']=='court' else 'kick','pass':'kick','cheer':'celebrate','block':'jump','fight':'punch','dance':'celebrate'}.get(str(z.get('act')),'stand')
                    if b.get('prop') not in PROP: b.pop('prop',None)
        # a picture without anybody in it: the subject of the film stands there
        L=[b for b in a.get('beats') or [] if isinstance(b,dict)];me=next((str(w[0]) for b in L for w in [b.get('who')] if b.get('kind')=='hook' and isinstance(w,list) and w),None) or next((str(b['who']) for b in L if b.get('kind')=='intro' and isinstance(b.get('who'),str)),None)
        for b in L:
            if me and b.get('kind')=='scene' and not b.get('who'): b['who']=[dict(k=me,act='stand')]
    return a
def head(): return f'You are the head writer of The GOAT Ledger, a premium page with short 3D films about soccer (3 of 4) and US sports, for viewers in the United States. Date: {now():%A, %B} {now().day}, {now().year}.\n'
def ideas(H):
    """one call: what is the best new film for each hot subject"""
    M=load(F2,[])[-25:];T=''
    for n,x in enumerate(H,1): T+=f"\n#{n} {x['title']} ({x['sport']}, {x['desc']}; {x['views']:,} readers, {x['jump']:.1f} times the usual)\n"+'\n'.join('  '+s[:230] for _,s,_ in ([z for z in x['dos'] if z[0][0]=='N']+x['dos'][:3]+x['dos'][-7:]))
    p=head()+f'''These athletes, teams and events are looked up most right now.\n{T}\n\nInvent {TRIES} films, each about a different one of them, best first. Not a list of stats and not the usual comparison: a question nobody asked, a surprising link between somebody in the news and a legend, the last time this happened, one match in thirty seconds, a whole career in one number, a what-if with true numbers, a riddle that ends in the news … Every film needs its own structure. Only ideas that the facts above, the person's Wikipedia page or basic career numbers can carry. No deaths, injuries, crime, scandals, betting, private life. Skip a subject if the reason for the interest is sad or ugly.
Lately told (do not repeat subject, angle or structure):\n'''+'\n'.join(f"- {m['hook']} | {m['first'][:80]} | {m['shape']}" for m in M)+'''\n\nAnswer only with JSON: {"ideas":[{"n":number of the subject,"angle":"the question and the twist in one or two sentences","structure":"how the film is built, beat by beat, one sentence","legends":["known names it needs numbers of"],"look":"rain|snow|court|gridiron|ring|street|training|tunnel|podium|home|airport or empty"}]}'''
    def ok(a):
        L=[i for i in a.get('ideas',[]) if isinstance(i,dict) and str(i.get('n','')).isdigit() and 1<=int(i['n'])<=len(H) and i.get('angle')];return L or None
    return ask(p,ok,.9,IDEAS,240,best=True) or []
def write(x,i,A,complaints=None,old=None):
    M=load(F2,[]);p=head()+f'''Write one film of 50 to 60 seconds.\n{jury.CHAIN}\nSUBJECT: {x['title']} ({x['desc']})\nIDEA: {i['angle']}\nSTRUCTURE: {i.get('structure','')}\n\nSENTENCES YOU MAY USE\n'''+'\n'.join(f'{a} {s}' for a,s,_ in A)+f'''\n\nKNOWN KEYS: {KEYS(x['sport'])}\n\n{SCHEMA}\n\n{SHOW}\n\n{RULES}\n- These hooks and first lines are used up: '''+' / '.join([m['hook']+': '+m['first'] for m in M[-14:]])+'''\n\nAnswer only with JSON: {"title":"max 26 letters, CAPITALS","hook":"same as the text of the hook beat","ask":"same as the text of the ask beat","cast":[people without a known key, each with "key"],"clubs":[clubs without a known key, each with "key"],"beats":[…],"caption":{"title":"a line people would search for, max 90 letters","text":"two or three sentences with the key fact and a real question, no engagement bait"},"look":"place that fits the subject or empty"}'''
    if complaints: p+='\n\nYOUR LAST TRY\n'+json.dumps(old,ensure_ascii=False)+'\n\nWAS REJECTED. Repair exactly these points and keep the rest:\n- '+'\n- '.join(complaints[:14])
    return ask(p,lambda a:a if isinstance(tidy(a),dict) and isinstance(a.get('beats'),list) and len(a['beats'])>5 and all(isinstance(b,dict) for b in a['beats']) and isinstance(a.get('cast') or {},dict) and isinstance(a.get('clubs') or {},dict) else None,.6 if complaints else .95,FILM,240,best=True)
def sceptic(f,cites,small=False):
    """a second reader who tries to prove the film wrong"""
    L=[f"{n}. SAYS: {b.get('say','')} | SHOWS: "+' / '.join(str(b[k]) for k in('text','label','sub','txt','line') if b.get(k))+' | SOURCE: '+(' '.join(c) or '-') for n,(b,c) in enumerate(zip(f['beats'],cites),1) if b['kind'] not in('wait',)]
    p=f'Today is {now():%B} {now().day}, {now().year}. '+'You check a short sports video before it is published. Compare every line with its SOURCE sentences. Report a line only when it contains a checkable FACT (number, name, club, date, order of events, record, "first", "only", "most", who did what) that the SOURCE contradicts or does not contain, that is about somebody else, or that is out of date today (an age or a club of back then told as if it were now); when a limit that matters was dropped ("the youngest player of his club in Europe" became "the youngest in Europe"); or when the line hints at death, injury, crime, betting, politics or private life. Excitement, adjectives, comparisons for fun, mood, questions, common knowledge about how the sport works and simple rewording are fine: do not report them. A fact proved by the SOURCE of another line is fine too.\n\n'+'\n'.join(L)+'\n\nAnswer only with JSON: {"wrong":[{"line":number,"fact":true if a checkable fact is wrong or missing, false if it is only a matter of tone,"why":"short"}]}. Nothing to report: {"wrong":[]}'
    def ok(a): a={'wrong':a} if isinstance(a,list) else a;return a if isinstance(a,dict) and isinstance(a.get('wrong'),list) else None
    a=ask(p,ok,.1,WRONG,200,small,not small)
    return None if a is None else [(w.get('line'),str(w.get('why'))) for w in a['wrong'] if isinstance(w,dict) and w.get('fact',True) is not False]
# ---------- from the answer to a film, and every check a machine can do
HEX=lambda c:c if re.fullmatch(r'#[0-9a-fA-F]{6}',str(c)) else None
def person(k,c,sp):
    full=str(c.get('full') or k);z=Q.person(full)
    if z: return Q.look(z)
    kt=[HEX(x) for x in (c.get('kit') or [])[:4]];kt=kt if len(kt)==4 and all(kt) else ['#f4f4f0','#1c2c5e','#1c2c5e','#f4f4f0'];pickv=lambda v,ok,d:v if v in ok else d
    try: sk=min(5,max(0,int(c.get('sk',2))))
    except (TypeError,ValueError): sk=2
    return dict(n=Q.tiny(full),full=full,no=re.sub(r'\D','',str(c.get('no') or ''))[:2],kit=dict(a=kt[0],b=kt[1],s=kt[2],k=kt[3],p='plain'),sk=sk,hair=pickv(c.get('hair'),check.HAIR,'crop'),hc=pickv(c.get('hc'),('black','brown','blond','ginger','grey'),'black'),beard=pickv(c.get('beard'),('stubble','goatee','full','moustache'),''),sport=sp,build='lean',role='f',f='w' if c.get('f')=='w' else 'm')
def film(a,x,A,tid):
    """-> film, sentences behind each beat, faults"""
    sp=x['sport'];e=[];T={i:(s,p) for i,s,p in A};who={};clubs={};B=[];C=[];pages=[x['title']];cast=a.get('cast') or {};cl=a.get('clubs') or {}
    al={}
    def see(k):
        k=str(k);k=al.get(k,k)
        if k in who or k in clubs: return k
        z=cast.get(k) or cl.get(k)
        if isinstance(z,dict) and z.get('full') and not(Q.isP(k) or Q.isU(k) or Q.isC(k)):   # his name is his key, so that the calendar knows him
            q=Q.person(str(z['full'])) if k in cast else None;q=q if q and q not in Q.X else slug(str(z['full'])).replace('-','')[:18] or k;al[k]=q
            if k in cast and not Q.isP(q) and not Q.isU(q): cast[q]=cast[k]
            elif k in cl: cl[q]=cl[k]
            k=q
        if Q.isP(k) or Q.isU(k): who[k]=Q.look(k)
        elif Q.isC(k): clubs[k]=Q.look(k)
        elif k in cl:
            z=Q.clubkey(str(cl[k].get('full','')),sp) if sp in('soccer','nba','nfl') else None;kt=[HEX(q) for q in (cl[k].get('kit') or [])[:4]];clubs[k]=Q.look(z) if z else dict(n=Q.tiny(str(cl[k].get('full') or k),'c'),kit=dict(zip('absk',kt),p='plain') if len(kt)==4 and all(kt) else dict(a='#f4f4f0',b='#1c2c5e',s='#1c2c5e',k='#f4f4f0',p='plain'),since=None,**{'from':str(cl[k].get('full') or k)})
        elif k in cast: who[k]=person(k,cast[k],sp)
        elif k.lower() in norm(re.sub(r'\s*\(.*','',x['title'])).split() and not re.search(r'club|team|award|match|cup|season|final',x['desc']+' '+x['title'],re.I): who[k]=person(k,dict(full=re.sub(r'\s*\(.*','',x['title'])),sp)
        else: e.append(f'"{k}" is no known key and not in cast')
        return k
    sc=[0,0]
    for b in a['beats']:
        k=b.get('kind');say=str(b.get('say') or '');cite=[str(c) for c in b.get('cite') or []];bad=[c for c in cite if c not in T]
        if bad: e.append(f'{k}: no such sentence {bad}')
        src=[T[c][0] for c in cite if c in T];pages+=[T[c][1] for c in cite if c in T]
        if b.get('calc'):
            m=re.fullmatch(r'\s*([\d,.]+)\s*([-+*/x])\s*([\d,.]+)\s*=\s*([\d,.]+)\s*',str(b['calc']));f_=lambda s:float(s.replace(',',''))
            vals={z[0] for s in src for z in numcheck.read(s)}
            if m and {f_(m[1]),f_(m[3])}<=vals and abs({'-':f_(m[1])-f_(m[3]),'+':f_(m[1])+f_(m[3]),'*':f_(m[1])*f_(m[3]),'x':f_(m[1])*f_(m[3]),'/':f_(m[1])/max(1e-9,f_(m[3]))}[m[2]]-f_(m[4]))<.06: src.append(f'{m[4]}')
        n=dict(kind=k)
        try:
            if k=='hook': n.update({('clubs' if b.get('clubs') else 'who'):[see(z) for z in (b.get('clubs') or b.get('who') or [])[:5]]},text=str(b['text']).upper())
            elif k=='intro': n.update(who=see(b['who'] if isinstance(b['who'],str) else b['who'][0]),line=str(b.get('line','')).upper())
            elif k=='scene': n.update(place=b.get('place','stadium'),who=[dict(k=see(z['k']),act=z.get('act','stand'),**({'kid':True} if z.get('kid') else {})) for z in (b.get('who') or [])[:3]],**({'prop':b['prop']} if b.get('prop') else {}),**({'text':str(b['text']).upper()} if b.get('text') else {}))
            elif k=='count': n.update(label=str(b['label']).upper(),sub=str(b.get('sub') or '').upper(),k=see(b['k']),v=b['v'],txt=str(b.get('txt') or W.shown(b['v'])))
            elif k=='duel':
                x1,y1=b['a'],b['b'];w='tie' if x1['v']==y1['v'] else 'a' if x1['v']>y1['v'] else 'b';sc[0]+=w=='a';sc[1]+=w=='b';n.update(label=str(b['label']).upper(),sub=str(b.get('sub') or '').upper(),a=dict(k=see(x1['k']),v=x1['v'],txt=W.shown(x1['v'])),b=dict(k=see(y1['k']),v=y1['v'],txt=W.shown(y1['v'])),win=w,score=list(sc))
            elif k=='rank': n.update(label=str(b['label']).upper(),sub=str(b.get('sub') or '').upper(),rows=sorted([dict(**({'k':see(z['k'])} if z.get('k') else {}),n=(who.get(al.get(z.get('k'),z.get('k'))) or clubs.get(al.get(z.get('k'),z.get('k'))) or {}).get('n') or Q.tiny(str(z.get('n'))),v=z['v'],txt=W.shown(z['v'])) for z in b['rows']],key=lambda z:z['v']))
            elif k=='race':
                r=Q.build(str(b['use']));who.update(r['who']);z=[q for q in r['beats'] if q['kind']=='race'];o1,o2=z[0],z[-1];n.update(label=o1['label'],sub=o1['sub'],times=o1['times']+o2['times'][1:],series={q:o1['series'][q]+o2['series'][q][1:] for q in o1['series']},txt=o2['txt']);src.append('Ages '+' '.join(map(str,n['times']))+'. '+'; '.join(f"{r['who'][q]['full']}: "+' '.join(map(str,v)) for q,v in n['series'].items())+f". {n['label']}, by age, {len(r['who'])} players.");pages+=[p for p in Q.pages(str(b['use']))]
            elif k=='clue': n.update(n=1+sum(q['kind']=='clue' for q in B),type=b.get('type','text'),text=str(b['text']).upper(),sub=str(b.get('sub') or '').upper())
            elif k=='wait': n.update(text=str(b.get('text') or 'LAST CHANCE').upper(),sec=3);say=say or 'Three. Two. One.'
            elif k=='reveal': n.update(k=see(b['k']),line=str(b.get('line') or '').upper())
            elif k=='verdict': n.update(win=see(b['win']) if b.get('win') else None,score=list(sc) if sum(sc) else [1,0],line=str(b.get('line') or '').upper())
            elif k=='ask': n.update(text=str(b['text']).upper())
            else: e.append('unknown beat '+str(k));continue
        except (KeyError,TypeError,ValueError,Q.Drop,S.Offline) as z: e.append(f'{k}: data missing or wrong ({z!r})'[:120]);continue
        n['say']=Q.up(say) if say else '';B.append(n);C.append(src)
    KD={b['kind'] for b in B};fmt='story' if sum(b['kind']=='scene' for b in B)*2>=len(B) else 'guess' if 'reveal' in KD else 'duel' if 'duel' in KD else 'goatrace' if 'race' in KD else 'top' if 'rank' in KD else 'number'
    cp=a.get('caption') or {};hk=next((b['text'] for b in B if b['kind']=='hook'),'');ak=next((b['text'] for b in B if b['kind']=='ask'),'');nm=[W.name(l['n']) for l in list(who.values() or clubs.values())[:2]]
    text=str(cp.get('text','')).strip();f=dict(id='',seed=Q.zlib.crc32(tid.encode())%10**6,no=0,topic=tid,format=fmt,sport=sp,title=str(a.get('title') or hk).upper()[:40],hook=hk,ask=ak,who=who,clubs=clubs,beats=B,caption=dict(title=str(cp.get('title') or x['title'])[:95],text=f"{str(cp.get('title') or x['title'])[:95]}\n\n{text}\n\nNumbers: Wikipedia, {now():%B %Y}.",tags=Q.tags(sp,nm)),src=[S.link(p) for p in dict.fromkeys(pages)][:12],facts=[dict(b=i,s=s) for i,s in enumerate(C)])
    lk=str(a.get('look') or '')
    if lk in check.PLACE and lk not in('stadium','hospital'): f['look']=dict(place=lk)
    return f,C,e
COMMON=set("meet welcome stop picture forget say take give go see call add count try ask then from until every since enter i you he she it we they the a an and or but so now then one two three yes no oh wow this that these those his her their its who what when where why how which here there not never always only just even still again after before first second last next more most less least all every nobody everybody somebody in on at by for from with of to as if is are was were do does did have has had can could will would should look listen think guess remember imagine watch wait hold okay well right big small new old same another every both back up down out over under january february march april may june july august september october november december monday tuesday wednesday thursday friday saturday sunday america american americans usa us world cup cups league leagues finals final soccer basketball ledger book page goat nba nfl mvp mvps ballon super bowl grand slam english european".split())
D9='one|two|three|four|five|six|seven|eight|nine'
def plain(s):
    """for the number check: a five-one win is 5 and 1, and a lonely "one" is no number"""
    s=re.sub(rf'\b({D9})[- ](nil|zero|{D9})\b(?![- ]*(?:hundred|thousand))',r'\1 . \2',s.replace("’","'"),flags=re.I)
    return re.sub(r"'s\b|(?<![a-z]-)(?<!twenty )(?<!thirty )(?<!forty )(?<!fifty )(?<!sixty )(?<!seventy )(?<!eighty )(?<!ninety )\bone\b(?![\s-]+(?:hundred|thousand|million|billion|point))",' ',s,flags=re.I)
def rules(f,C,A,x):
    """numbers, names, forbidden themes, lengths, repetition"""
    e=[z for z in check.film(f)];allt=norm(' '.join(s for _,s,_ in A)+' '+x['title']+' '+' '.join(l.get('full') or l.get('from') or '' for l in [*f['who'].values(),*f['clubs'].values()])+' '+' '.join(l['n'] for l in [*f['who'].values(),*f['clubs'].values()]));words=set(allt.split())
    me=norm(re.sub(r'\s*\(.*','',x['title']));names=[norm(str(l.get('full') or l.get('from') or l.get('n') or '')) for l in [*f['who'].values(),*f['clubs'].values()]]
    if me and me in norm(' '.join(str(b.get('say','')) for b in f['beats'])+' '+f['title']+' '+f['caption']['title']+' '+f['caption']['text']) and not any(n and (n in me or me in n or n.split()[-1]==me.split()[-1]) for n in names): e.append(f"{x['title']} is talked about but not on screen: put him in the cast, the hook, the scenes and the verdict")
    for b in f['beats']:
        if b['kind']=='scene' and not b.get('who'): e.append(f"scene \"{b.get('say','')[:40]}\": nobody in it")
        if b['kind']=='count' and isinstance(b.get('v'),float) and b['v']!=int(b['v']) and x['sport']=='soccer': e.append(f"count {b['v']}: a number with decimals is weak, choose another")
    if len({(b.get('label'),b.get('v')) for b in f['beats'] if b['kind']=='count'})<sum(b['kind']=='count' for b in f['beats']): e.append('the same number twice')
    for b,src in zip(f['beats'],C):
        say=b.get('say','');shown=[str(b[k]) for k in('text','label','sub','line') if b.get(k)];full=' '.join([say,*shown]);facts=' . '.join(src);k=b['kind']
        for r,w in((BAN,'forbidden theme'),(WHEN,'time word that is wrong after a day'),(WORN,'worn-out phrase'),(r'\bfootball(er)?s?\b(?!.*american)','say soccer, not football')):
            m=re.search(r,full,re.I)
            if m: e.append(f'{k}: {w} "{m[0]}"')
        if k=='wait': continue
        vals={round(z[0],2) for z in numcheck.read(facts)}|{round(float(z.replace(',','')),2) for z in re.findall(r'\d[\d,]*(?:\.\d+)?',facts)};vals|={v%100 for v in vals if 1900<=v<2100}|({3} if re.search(r'hat.?trick',facts,re.I) else set())|({2} if re.search(r'\b(twice|brace|second|doubles?)\b',facts,re.I) else set())
        need=[b['v']] if k=='count' else [b['a']['v'],b['b']['v']] if k=='duel' else [r_['v'] for r_ in b['rows']] if k=='rank' else []
        for v in need:
            if not isinstance(v,(int,float)) or round(float(v),2) not in vals: e.append(f'{k}: the number {v} is not in the cited sentences')
        if k=='count' and re.sub(r'[^\d.]','',b['txt']).strip('.') not in(re.sub(r'[^\d.]','',W.shown(b['v'])),): e.append(f"count: txt {b['txt']} is not {b['v']}")
        fine={0,1}|({2,3} if k=='ask' or k=='hook' else set())|({len(b['rows'])} if k=='rank' else set())|({len(f['who'])} if k=='hook' else set())|vals
        for part in [say,*shown]:
            for v,scale,near,_ in numcheck.read(plain(part)):
                if round(v,2) in fine or scale and any(z*.93<=v<=z*1.07 for z in vals if z>=1000): continue
                e.append(f'{k}: the number {v:g} in "{part[:70]}" is not in the cited sentences')
        for part in [say,*([] if k in('hook','ask','verdict') else shown[:1])]:
            for m in re.finditer(r"[A-ZÀ-Ž][\w'’À-ž-]+",part if part==say else part.title()):
                t=norm(re.sub(r"['’]s$",'',m[0]))
                if numcheck.read(m[0]): continue
                if not t or t in COMMON or t in words or all(z in words or z in COMMON for z in norm(m[0].replace('-',' ')).split()): continue
                if t+'s' in words or t.rstrip('s') in words: continue
                i=m.start();rest=part[m.end():]
                if part!=say or (i==0 or re.search(r'[.!?:]\s*"?$',part[:i])) and not re.match(r'\s+[A-ZÀ-Ž]',rest): continue   # an ordinary word at the start of a sentence; a name there is left to the fact checker
                e.append(f'{k}: the name "{m[0]}" is not in the sentences')
        if re.search(r'\d|\b(first|only|most|youngest|oldest|record)\b',full) and k in('count','duel','rank','scene','intro','clue') and not src: e.append(f'{k}: a claim without a cited sentence')
    if re.search(BAN,f['caption']['text']+f['title'],re.I): e.append('caption: forbidden theme')
    cv={round(z[0],2) for s in C for q in s for z in numcheck.read(q)}|{0,1}|set(range(1900,2028))
    for v,scale,*_ in numcheck.read(f['caption']['text'].split('\n\nNumbers')[0]):
        if round(v,2) not in cv and not(scale and any(z*.93<=v<=z*1.07 for z in cv if z>=1000)): e.append(f'caption: the number {v:g} is not in the cited sentences')
    return list(dict.fromkeys(e+worn(f)))
def one(x,i,n):
    """idea -> checked film, or None"""
    extra=[k for l in i.get('legends') or [] for k in [Q.person(str(l))] if k and k not in Q.X];me=Q.person(re.sub(r'\s*\(.*','',x['title']));A=x['dos']+book(x['sport'],[k for k in [me,*extra] if k and Q.sport(k)==x['sport']])
    A+=[(f'E{j+1}',s,p) for j,(_,s,p) in enumerate(z for k in extra if Q.sport(k)!=x['sport'] for z in book(Q.sport(k),[k])[:1])]
    tid=f"fresh:{now():%y%m%d}:{slug(x['title'])}";a=write(x,i,A)
    cut=lambda a,bad:dict(a,beats=[b for n,b in enumerate(a['beats'],1) if n not in bad]);soft={'intro','scene','count','duel','rank'}
    for turn in range(5):
        if a is None: return None,['the model gave no usable answer']
        f,C,e=film(a,x,A,tid);same=len(f['beats'])==len(a['beats'])
        if not e: e=rules(f,C,A,x)
        if not e:
            w=sceptic(f,C,True)
            if w==[]: w=sceptic(f,C)   # the last word has the best reader who is free
            if w is None: return None,['no second opinion']
            if not w: return f,[]
            e=[f'beat {n}: {y}' for n,y in w];bad={n for n,_ in w}
            if same and turn and len(bad)<3 and len(a['beats'])-len(bad)>6 and all(isinstance(n,int) and 0<n<=len(a['beats']) and a['beats'][n-1]['kind'] in soft for n in bad): print('   cut out:',' | '.join(e)[:200]);a=cut(a,bad);continue
        if turn>3 or turn==3 and len(e)>5: break
        print('   repair:',' | '.join(e)[:300]);a=write(x,i,A,e,a)
    return None,e
def main(force=False):
    J=load(F1,{});day=str(now().date())
    if J.get('day')==day and (J.get('tries',0)>=8 or len([m for m in J.get('films',[]) if m['day']==day])>=2) and not force: print('fresh films for',day,'are there already');return
    keep=[m for m in J.get('films',[]) if alive(m)];tries=J.get('tries',0)+1 if J.get('day')==day else 1;out=J.get('out',[]) if J.get('day')==day else [];J=dict(day=day,tries=tries,films=keep,out=out);dump(F1,J)
    if not MOCK and not os.environ.get('GEMINI_API_KEY','').strip(): print('no key, the year plan fills in');return
    t0=time.time();H=[]
    L=[x for x in hot(16+len(out)) if x['title'] not in out and not any(m['day']==day and slug(x['title']) in m['t'] for m in keep)];fetch([x['title'] for x in L])
    for x in L:
        try: x['dos']=dossier(x)
        except Exception as e: print('  left out',x['title'],repr(e)[:70]);continue
        if x['dos']: H.append(x)
        else: print('  nothing to tell about',x['title'])
        if len(H)>=11: break
    print('hot:',', '.join(f"{x['title']} x{x['jump']:.1f}" for x in H));I=ideas(H);made=len([m for m in keep if m['day']==day]);seen=set();us=0;away=0;long=600 if QUICK else 2700
    for n,i in enumerate(I[:TRIES]):
        x=H[int(i['n'])-1]
        if made>=WANT or time.time()-t0>long or CALLS[0]>40: break
        if x['title'] in seen or x['sport']!='soccer' and us>=2: continue
        seen.add(x['title'])
        try: f,e=one(x,i,n)
        except Exception as z: f,e=None,[repr(z)[:120]]
        if not f and e and ('usable' in e[0] or 'opinion' in e[0]): away+=1;print('  no writer free for',x['title'])
        if away>2: break
        if not f:
            print('  dropped:',x['title'],'|',' | '.join(e)[:260])
            if len(e)>1 or 'usable' not in e[0] and 'opinion' not in e[0]: out.append(x['title']);dump(F1,J)   # not again today; when only the model was away, it may come back
            continue
        made+=1;us+=x['sport']!='soccer';J['films'].append(dict(day=day,at=now().isoformat(timespec='minutes'),t=f['topic'],shape=f"new-{'-'.join(dict.fromkeys(b['kind'] for b in f['beats'] if b['kind'] not in('hook','ask','verdict','intro','wait')))}"[:40],pitch=i['angle'][:220],film=f));dump(F1,J);print('  new film:',f['topic'],'|',f['hook'],'|',shape(f))
    print(f'{made} fresh films, {CALLS[0]} questions to the model')
def alive(m): return now()-D.datetime.fromisoformat(m['at'])<D.timedelta(hours=HOURS)
def listing():
    """for topics.py list: today's films, newest first"""
    return [dict(t=m['t'],format=m['shape'],sport=m['film']['sport'],who=[k for k in list(m['film']['clubs'] or m['film']['who'])][:5],text=f"{m['film']['caption']['title']} Hook: {m['film']['hook'].capitalize()} {m['pitch']}"[:300],fresh=True) for m in reversed(load(F1,{}).get('films',[])) if alive(m)]
def get(t):
    m=next((m for m in load(F1,{}).get('films',[]) if m['t']==t and alive(m)),None)
    if not m: raise Q.Drop('no such fresh film, or older than two days')
    return json.loads(json.dumps(m['film']))

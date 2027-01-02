"""The robot behind The GOAT Ledger: decides what is due, has it made, checks it, waits for the exact minute, posts it, remembers it.
python3 run.py check               is something due? (GitHub asks every 20 minutes) Also tidies up after a crash or a slow Instagram
python3 run.py prepare             pick the best topic, collect the facts, record the voice      -> out/<id>.json, out/<id>.wav
python3 run.py finish <id> <n>     join the n drawn stretches, check the film, wait for its time, post it
python3 run.py card                make and post the picture that is due
python3 run.py key                 does the Facebook key still work?
Add --dry [topic] to prepare, finish or card to make it and post nothing."""
import datetime as D,json,os,random,re,shutil,subprocess,sys,time
from zoneinfo import ZoneInfo
import graph as G
from graph import say,clean
import jury
CFG=json.load(open('config.json'));TZ=ZoneInfo(CFG['timezone']);ST='state.json';mins=lambda n:D.timedelta(minutes=n)
GAP,LEAD,CLEAD=mins(CFG['gap_minutes']),mins(CFG['reel_lead_minutes']),mins(CFG['card_lead_minutes'])
GIT=bool(os.environ.get('GITHUB_ACTIONS'))
now=lambda:D.datetime.now(TZ)
sleep=time.sleep
def fresh_state(): return dict(start=None,no=0,cards=0,posts={},bad={},tries={},sending=None,pause=None)
def load(): S.clear();S.update(fresh_state());S.update(json.load(open(ST)) if os.path.exists(ST) else {});return S
S={}
stamp=lambda t:t.isoformat(timespec='seconds')
when=lambda s:D.datetime.fromisoformat(s)
def out(**k):
    for a,b in k.items(): say(f'{a}: {b}');open(os.environ.get('GITHUB_OUTPUT') or os.devnull,'a').write(f'{a}={b}\n')
def do(cmd,t,**env): subprocess.run(cmd,check=True,timeout=t,env={**os.environ,**env})
# ---- memory: state.json in the repository
def git(*a,i=None): return subprocess.run(['git','-c','user.name=goat-ledger-bot','-c','user.email=bot@users.noreply.github.com',*a],input=i,capture_output=True,text=True)
def store(msg,*files):
    """commit these files on top of whatever is on GitHub now, so another save in the same second is no problem"""
    if not GIT: return
    for n in range(8):
        if git('fetch','-q','origin','main').returncode==0:
            git('reset','-q','FETCH_HEAD');git('add','--',*[f for f in files if os.path.exists(f)])
            if git('diff','--cached','--quiet').returncode==0: return
            git('commit','-qm',msg)
            if git('push','-q','origin','HEAD:refs/heads/main').returncode==0: return
        sleep(2+4*n+random.random()*3)
    raise SystemExit('Could not save to GitHub. Stopping here, so nothing is ever posted twice.')
def save(msg,*more):
    json.dump(S,open(ST+'.new','w'),ensure_ascii=False,indent=0);os.replace(ST+'.new',ST);store(msg,ST,*more)
def on_github():
    if not GIT: return S
    for n in range(4):
        if git('fetch','-q','origin','main').returncode==0: r=git('show','FETCH_HEAD:'+ST);return json.loads(r.stdout) if r.returncode==0 else fresh_state()
        sleep(10*(n+1))
    raise SystemExit('GitHub cannot be reached. Nothing was posted.')
def public(*files):
    """Instagram fetches covers and pictures from a web address: they stand alone on the branch "media" """
    names=[f'{n}{os.path.splitext(f)[1]}' for n,f in enumerate(files,1)];t=git('mktree',i=''.join(f"100644 blob {git('hash-object','-w',f).stdout.strip()}\t{n}\n" for f,n in zip(files,names))).stdout.strip();k=git('commit-tree',t,'-m','file for Instagram').stdout.strip()
    for n in range(3):
        if k and git('push','-q','-f','origin',f'{k}:refs/heads/media').returncode==0: return [f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/{k}/{n}" for n in names]
        sleep(5)
    raise RuntimeError('no public address')
# ---- the timetable
class Slot:
    def __init__(s,kind,day,i,h): s.kind,s.day=kind,day;s.key=f'{day}-{kind}{i}';s.at=D.datetime.combine(day,D.time(*map(int,h.split(':'))),TZ)
def slots(day): c=CFG['weekend' if day.weekday()>4 else 'weekday'];return sorted([Slot(k,day,i,h) for k,L in(('r',c['reels']),('c',c['cards'])) for i,h in enumerate(L,1)],key=lambda s:s.at)
def slot(key):   # r0: the one a day that is sent by hand, at once
    m=re.fullmatch(r'(\d{4}-\d\d-\d\d)-([rc]\d)',key or '')
    if m and m[2]=='r0': return Slot('r',D.date.fromisoformat(m[1]),0,'00:00')
    return next((s for s in slots(D.date.fromisoformat(m[1])) if s.key==key),None) if m else None
LONG_AGO=D.datetime(2020,1,1,tzinfo=TZ)
def last(f): return max((when(p[f]) for p in S['posts'].values() if p.get(f)),default=LONG_AGO)   # f: 'at' Facebook, 'igat' Instagram
def night(day): return D.datetime.combine(day,D.time(23,45),TZ)
def due(t):
    """The one thing to make now. A late reel goes before a picture, the rest follows with two hours between, never in a burst. What did not fit into its day is let go."""
    L=[s for s in slots(t.date()) if s.key not in S['posts']];begin=when(S['start']);free=last('at')+GAP
    old=[s for s in L if s.at<begin];L=[s for s in L if s not in old]+[s for s in old if s.kind=='r'][-1:]   # on the first day only the newest missed reel is made up
    late=sorted([s for s in L if s.kind=='r' and s.at-LEAD<=t],key=lambda s:s.at)
    for s in late:
        if max(s.at,free,t+mins(25 if s.at<t+mins(25) else 0))<=night(t.date()): return s if free<=t+LEAD else None
    if late: return
    for s in L:
        if s.kind=='c' and s.at-CLEAD<=t<=s.at+mins(30):
            goal=max(s.at,free,t+mins(4));n=next((x for x in slots(t.date()) if x.kind=='r' and x.at>s.at),None)
            if goal<=s.at+mins(35) and not(n and goal+GAP>n.at+mins(3)): return s
def hold(t):
    """everything is ready: wait for the exact time"""
    if t>now(): say(f'ready, waiting until {t:%H:%M} New York time')
    while(w:=(t-now()).total_seconds())>0: sleep(min(w,600))
# ---- choosing: the best one that keeps the page varied
def topics():
    r=subprocess.run([sys.executable,'topics.py','list'],capture_output=True,text=True,timeout=300)
    L=json.loads(r.stdout);return [x for x in L if re.fullmatch(r'[A-Za-z0-9_.:-]{1,80}',str(x.get('t',''))) and x.get('format') and x.get('sport')]
us=lambda s:s!='soccer'
def reels(): return [S['posts'][k] for k in sorted(S['posts']) if slot(k) and slot(k).kind=='r' and S['posts'][k].get('t')]
def choose(L,day,worth):
    """Hard wishes first: about one in four from US sports, no format twice a day, nobody two days running. Then the highest score."""
    R={k:p for k,p in S['posts'].items() if '-r' in k and p.get('t')};used={p['t'] for p in R.values()}|{(S['sending'] or {}).get('rec',{}).get('t')}
    back=S.get('judge',{});ok=lambda x:back.get(x['t'],{}).get('tries',0)<3 and ((b:=S['bad'].get(x['t'])) is None or b[0]<3 and b[1]<=str(day-D.timedelta(days=3)))
    C=[x for x in L if x['t'] not in used and ok(x)]
    if not C: # the bank is empty: what is longest ago comes back with fresh numbers
        ago={p['t']:k for k,p in sorted(R.items())};C=sorted([x for x in L if ok(x) and ago.get(x['t'],'')<str(day-D.timedelta(days=120))],key=lambda x:ago.get(x['t'],''))[:40]
    H=[R[k] for k in sorted(R)];today=[p for k,p in R.items() if k[:10]==str(day)];y=str(day-D.timedelta(days=1));near={w for k,p in R.items() if k[:10] in(y,str(day)) for w in p.get('w',[])}
    form={p.get('f') for p in today};yform={p.get('f') for k,p in R.items() if k[:10]==y};want=len(H)>2 and not any(us(p.get('s')) for p in H[-3:])
    week={w for k,p in R.items() if k[:10]>str(day-D.timedelta(days=7)) for w in p.get('w',[])}
    news=sum(bool(p.get('n')) for p in today)
    def rank(x):
        w=set(x.get('who') or []);broken=4*bool(w&near)+2*(x['format'] in form)+(us(x['sport'])!=want)-3*bool(x.get('fresh') and news<2)   # two of the day's reels are about today
        return broken,-(worth(x)-5*(x['format'] in yform)-6*bool(w&week)),x['t']
    return sorted([x for x in C if x['t'] in back],key=lambda x:-back[x['t']]['score'])[:2]+[x for x in sorted(C,key=rank) if x['t'] not in back]   # first what the judge sent back, made by his commands
def scorer(L):
    """viral score from the judge, moved by what our own viewers and the big sports accounts showed"""
    import viral,learn,scout
    V=viral.load();day=now().date();n=(day-when(S['start']).date()).days+1 if S['start'] else 1;A,B=learn.adjust(),scout.adjust()
    try:
        if viral.rate([(x['t'],x.get('text') or x['t']) for x in L],V,'\n'.join(filter(None,(learn.table(L),scout.table())))): viral.store(V)
    except Exception as e: say('no new viral scores:',repr(e)[:100])
    return lambda x:viral.score(V,x['t'])+A(x)+B(x)+(6 if x.get('d') and -3<=x['d']-n<=14 else 0)
def changed():
    """files the makers keep up to date themselves (the last good numbers)"""
    return (git('diff','--name-only',BASE,'--','snap').stdout+git('ls-files','--others','--exclude-standard','--','snap').stdout).split() if GIT else []
def prepare(dry=False,topic=None):
    os.makedirs('out',exist_ok=True);t=now();s=None if dry else slot(os.environ.get('KEY'))
    if not dry and(not s or s.kind!='r' or s.key in S['posts']): say('Nothing to make.');return
    if not dry:
        import learn
        try: learn.refresh(2)
        except Exception as e: say('learning skipped:',repr(e)[:100])
        try: do([sys.executable,'topics.py','fresh'],900,FRESH_QUICK='1')   # normally the early shift (fresh.yml) has done this already
        except Exception as e: say('fresh films skipped:',repr(e)[:100])
        t=now()
    L=topics()
    if topic and topic!='auto': C=[x for x in L if x['t']==topic]
    else: C=choose(L,s.day if s else t.date(),scorer(L))
    i=f"t{t:%d%H%M}" if dry else f"e{S['no']+1:04d}";fail=[]
    if len(C)>12: C=C[:4]+random.Random(str(t)).sample(C[4:120],min(6,len(C)-4))   # never the same few again and again on a day when the best have no data
    for x in C[:10]:
        if now()-t>mins(40): break
        try:
            for f in os.listdir('out'):
                if f.startswith(i+'.'): os.remove('out/'+f)
            do([sys.executable,'topics.py','make',x['t'],i],600,ENTRY_NO=str(S['no']+1))
            if 1:   # the chain of questions goes through every film; what the judge sent back follows his commands too
                try: do([sys.executable,'orders.py',i],900)
                except Exception as e: say('not written again:',repr(e)[:120])
            do([sys.executable,'say.py',i],1500)
            if json.load(open(f'out/{i}.json')).get('voiced')=='none': raise RuntimeError('no voice was recorded')
            J=json.load(open(f'out/{i}.json'));a,b=CFG['seconds'];c=J['caption']
            if not a<=J['dur']<=b: raise RuntimeError(f"{J['dur']:.1f} s long")
            if not(c['title'] and c['text'] and len(c['tags'].split())<=5 and os.path.exists(f'out/{i}.wav')): raise RuntimeError('caption or sound missing')
        except Exception as e: say('topic left out:',x['t'],repr(e)[:200]);fail.append(x['t']);continue
        json.dump(dict(key=s and s.key,t=x['t'],f=x['format'],s=x['sport'],w=x.get('who') or [],**({'n':1} if x.get('fresh') else {})),open(f'out/{i}.slot.json','w'))
        for q in fail: S['bad'][q]=[S['bad'].get(q,[0])[0]+1,str(t.date())]   # only counted when another one worked, otherwise the internet was to blame
        if not dry: save(f"Entry {S['no']+1}: {x['t']} is being made",'viral.json','learn.json',*changed())
        say('chosen:',x['t']);out(id=i);return i
    raise SystemExit('No topic could be made this time. The next check tries again.')
# ---- the film
def by_hand(run):
    """a film that a test made and a person has seen goes out now"""
    i=[f[:-4] for f in os.listdir('out') if f.endswith('.mp4') and os.path.exists('out/'+f[:-4]+'.json')][0];J=json.load(open(f'out/{i}.json'))
    if any(p.get('t')==J['topic'] for p in S['posts'].values()): say('That one is out already.');return
    if not S['start']: S['start']=stamp(now())
    json.dump(dict(key=f'{now().date()}-r0',t=J['topic'],f=J['format'],s=J['sport'],w=list(J.get('who') or [])),open(f'out/{i}.slot.json','w'));finish(i,0)
def film(i,n):
    """join it, then look at it: size, speed, length, picture and sound"""
    if not n: J=json.load(open(f'out/{i}.json'));look(f'out/{i}.mp4',J['dur']);return f'out/{i}.mp4',f'out/{i}.jpg',J['caption']
    have=len([f for f in os.listdir('out') if re.fullmatch(re.escape(i)+r'\.part\d+\.mp4',f)])
    if have!=n: raise RuntimeError(f'only {have} of {n} stretches arrived')
    do(['node','render.mjs',i,'join'],900);J=json.load(open(f'out/{i}.json'));look(f'out/{i}.mp4',J['dur']);jpg=f'out/{i}.jpg'
    return f'out/{i}.mp4',jpg if os.path.exists(jpg) and os.path.getsize(jpg)>20000 else None,J['caption']
def look(f,want):
    P=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,avg_frame_rate:format=duration','-of','json',f],capture_output=True,text=True).stdout)
    v=next(x for x in P['streams'] if x['codec_type']=='video');d=float(P['format']['duration']);a,b=map(int,v['avg_frame_rate'].split('/'));mb=os.path.getsize(f)/1e6;lo,hi=CFG['seconds'];say(f"film {v['width']}x{v['height']} {a/b:.1f} fps {d:.1f} s {mb:.0f} MB")
    if (v['width'],v['height'])!=(1080,1920) or abs(a/b-60)>.5: raise RuntimeError('wrong format')
    if not lo<=d<=hi or abs(d-want)>1: raise RuntimeError(f'wrong length {d:.1f}, wanted {want:.1f}')
    if not 2<mb<280: raise RuntimeError(f'strange size {mb:.1f} MB')
    if not any(x['codec_type']=='audio' for x in P['streams']): raise RuntimeError('no sound')
    q=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','fps=1,scale=36:64,format=gray','-f','rawvideo','-'],capture_output=True).stdout;F=[q[k:k+2304] for k in range(0,len(q)-2303,2304)]
    dark=sum(max(x)<40 or max(x)-min(x)<12 for x in F);still=sum(sum(abs(m-o) for m,o in zip(x,y))/2304<.25 for x,y in zip(F,F[1:]))
    if len(F)<lo-2 or dark>.12*len(F): raise RuntimeError(f'{dark} of {len(F)} seconds are black')
    if still>.4*len(F): raise RuntimeError(f'{still} seconds stand still')
    m=re.search(r'mean_volume: (-?[\d.]+)',subprocess.run(['ffmpeg','-v','info','-i',f,'-vn','-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr)
    if not m or float(m[1])<-35: raise RuntimeError('silent')
def failed(key,why,topic=None):
    """three tries for a place in the timetable, then it is let go"""
    say(why);n=S['tries'][key]=S['tries'].get(key,0)+1
    if topic: S['bad'][topic]=[S['bad'].get(topic,[0])[0]+1,str(now().date())]
    if n>=3: S['posts'][key]=dict(lost=1);S['tries'].pop(key)
    save(f'{key} did not work, try {n}');raise SystemExit(f'{key}: {clean(why)}')
class Boxes:
    """Instagram sometimes hangs on a film for hours. So it gets the film long before its time, and when that takes too long a second and a third copy, each made or sent another way.
    The first one ready is published, the others expire unseen. Few questions, because Instagram counts them."""
    def __init__(s,ig,mp4,jpg,cap): s.ig,s.mp4,s.cap,s.jpg,s.box,s.sent,s.next,s.asked,s.cover=ig,mp4,cap,jpg,[],0,now(),0,None
    def copy(s,small):
        f=s.mp4[:-4]+('.small.mp4' if small else '.same.mp4');v=['-c:v','libx264','-preset','medium','-crf','20','-maxrate','8M','-bufsize','16M','-profile:v','high','-level','4.2','-pix_fmt','yuv420p','-bf','2','-g','120','-flags','+cgop'] if small else ['-c:v','copy']
        try:
            if not os.path.exists(f): do(['ffmpeg','-y','-v','error','-i',s.mp4,*v,'-c:a','aac','-b:a','128k','-ar','48000','-use_editlist','0','-movflags','+faststart',f],1500)
            return G.bare.bare(f)
        except Exception as e: say('  copy as it is:',repr(e)[:100]);return s.mp4
    def push(s):
        n=s.sent;s.sent+=1;s.next=now()+mins((6,9,9)[n]);f=s.copy(n!=1)
        if s.jpg and not s.cover:
            try: s.cover=public(s.jpg)[0]
            except Exception as e: say('  no cover address:',repr(e)[:100])
        try:
            if n==2:
                try: s.box.append(G.ig_reel(s.ig,s.cap,link=public(f)[0]))
                except (G.Refused,RuntimeError) as e:
                    if G.stop(e): raise
                    s.box.append(G.ig_reel(s.ig,s.cap,f=f))
            else: s.box.append(G.ig_reel(s.ig,s.cap,f=f,cover=None if n else s.cover))
            say('  instagram copy',n+1,'sent')
        except (G.Refused,G.Lost) as e:
            say('  instagram copy',n+1,'not taken:',e);s.next=now()+mins(15 if G.stop(e) else 1)
    def ready(s,until):
        while True:
            if s.sent<3 and now()>=s.next and(not s.sent or until-now()>mins(5)): s.push()   # never so late that it delays the post
            for b in list(s.box) if s.asked%4==3 else s.box[-1:]:
                try: x=G.ig_state(b)
                except (G.Refused,G.Lost) as e: say('  no answer:',e);sleep(max(1,min(240 if G.stop(e) else 5,(until-now()).total_seconds())));continue
                if x=='FINISHED': return b
                if x in('ERROR','EXPIRED'): say('  instagram refused a copy');s.box.remove(b);s.next=min(s.next,now())
            s.asked+=1;left=(until-now()).total_seconds()
            if left<=0 or(s.sent==3 and not s.box): return
            sleep(min(left,20 if s.asked<8 else 60 if s.sent<3 else 240))
def ready_to_send(key,rec,**more):
    """Written down on GitHub BEFORE anything goes out, with the numbers of the uploads. A crash can then be cleared up exactly."""
    r=on_github()
    if key in r['posts'] or r.get('sending'): raise SystemExit('Another run was faster. Nothing was posted.')
    S['sending']=dict(key=key,rec=rec,at=stamp(now()),**more);save(f'{key} is going out')
def pause(e,hours=12):
    if getattr(e,'code',None) in G.FATAL: S['pause']=[stamp(now()+mins(60*hours)),e.code]
def link_id():
    try: return G.retry(G.ig_id)
    except (G.Refused,G.Lost) as e: say('Instagram link not readable, Facebook goes on alone:',e);return ''
jury_ready=lambda:bool(os.environ.get('GEMINI_API_KEY'))
def judged(i,t,mp4,jpg,c,at=None):
    """search words into the caption, then the judge: under 90 the film stays here and is made again by his commands"""
    import learn
    J=json.load(open(f'out/{i}.json'))
    try: proof=learn.table([])
    except Exception: proof=''
    m=dict(page='The GOAT Ledger',niche='animated soccer and US sports comparisons, records and debates',title=c['title'],caption=c['text'],tags=c['tags'],script=' '.join(b.get('say') or '' for b in J.get('beats',[])),min=46,max=62,proof=proof)
    try: v,k=jury.one(mp4,m,jpg)
    except jury.NoVerdict as e: say('no verdict, nothing goes out without one:',e);return None,c
    say(jury.show(v));c=dict(c,text=m['caption'],tags=m['tags'] if isinstance(m['tags'],str) else ' '.join(m['tags']));B=S.setdefault('judge',{})
    if jury.ok(v,at,now()):
        if not v['passed']: say(f"its time has come: the best there is goes out with {v['score']}")
        B.pop(t,None);return v['score'],c
    q=B.setdefault(t,dict(tries=0));q.update(tries=q['tries']+1,score=v['score'],leaves=v['leaves_at'],commands=v['commands'],new=v['new']);[B.pop(x) for x in list(B)[:-60]];return False,c
def finish(i,n,dry=False):
    W=json.load(open(f'out/{i}.slot.json'));key=W.pop('key')
    if dry:
        mp4,jpg,c=film(i,n)
        if jury_ready(): g,c=judged(i,W['t'],mp4,jpg,c);say('would go out:',g);say(c['text']+'\n\n'+c['tags'])
        say('Test only, nothing was posted.');return
    s=slot(key);t=now()
    if not s or key in S['posts'] or S['sending']: say('Already done.');return
    try: mp4,jpg,c=film(i,n)
    except Exception as e: failed(key,f'film failed: {clean(repr(e))[:200]}',W['t'])
    good,c=('by hand',c) if key.endswith('-r0') else judged(i,W['t'],mp4,jpg,c,max(s.at,last('at')+GAP))   # by hand: a person has seen it
    if not good: save(f"{W['t']}: "+('the judge had no time' if good is None else f"judge {S['judge'][W['t']]['score']}, sent back"));return
    goal=max(s.at,last('at')+GAP)
    if max(goal,t).date()!=s.day: say('Its day is over, it is let go.');return
    ig=link_id();rec=dict(W,no=S['no']+1,judge=good);v=None;err=[];B=Boxes(ig,mp4,jpg,(c['text']+'\n\n'+c['tags'])[:2150]) if ig else None;boxed=stamp(now())
    while not v: # when Facebook is away for a while, the finished film waits here for up to an hour
        try: v=G.fb_upload(mp4);err=[]
        except (G.Refused,G.Lost) as e:
            err=[e];pause(e)
            if S['pause'] or now()>goal+mins(60): break
            sleep(300)
    box=B and B.ready(max(goal-mins(1),now()));hold(goal)
    if now().date()!=s.day: say('Its day is over, it is let go.');return
    if not v and not(B and B.box): failed(key,f'neither Facebook nor Instagram took the film: {err}')
    ready_to_send(key,rec,cap=c,v=v,box=B.box if B else [],boxed=boxed)
    try:
        if v: at=stamp(now());G.fb_publish(v,c);rec.update(fb=v,at=at);say('on Facebook')
    except (G.Refused,G.Lost) as e: err.append(e);pause(e)
    if ig is None: rec['noig']=1   # not linked yet: these are not made up for later
    if B: rec.update(igbox=B.box,boxed=boxed)
    if not rec.get('fb') and not(B and B.box): S['sending']=None;failed(key,f'Facebook refused: {err}')
    S['posts'][key]=rec;S['no']+=1;S['sending']=None;S['tries'].pop(key,None);save(f"Entry {rec['no']} is out: {rec['t']}")
    if rec.get('fb') and jpg: rec['cover']=G.fb_cover(v,jpg) or 0
    if B: insta(key,rec,ig,box or B.ready(now()+mins(15)),B.box)
    if rec.get('fb') and jpg and not rec['cover']: rec['cover']=G.fb_cover(v,jpg,3) or 0
    save(f"Entry {rec['no']}: done")
    if err: raise SystemExit('Facebook: '+clean(err))
def insta(key,rec,ig,box,boxes,wait=30):
    """publish a finished box, or leave it to a later check. Boxes are saved first, so a crash cannot make a second one"""
    goal=last('igat')+GAP
    if set(boxes)!=set(rec.get('igbox',[])): rec['igbox']=list(boxes);save(f'{key}: on its way to Instagram')
    if not boxes: rec.pop('igbox',None);say('Instagram took no copy.');return
    if not box or goal>now()+mins(wait): say('Instagram: a later check publishes it.');return
    hold(goal)
    try: rec['ig']=G.ig_publish(ig,box);rec['igat']=stamp(now());rec.pop('igbox',None);rec.pop('boxed',None);say('on Instagram')
    except (G.Refused,G.Lost) as e: say('Instagram: not published yet:',e);return
    save(f'{key} is on Instagram');return True
# ---- a slow Instagram and crashes
def settle(place=False):
    """Films Instagram was still preparing. place: one that is ready takes the picture's place there. Otherwise only in the middle of a long gap."""
    t=now();ready=None;goal=max(t,last('igat')+GAP);n=next(s.at for d in(0,1) for s in slots(t.date()+D.timedelta(days=d)) if s.at>t and s.key not in S['posts'])
    free=place or goal<=t+mins(25) and goal+GAP<=n and 8<=goal.hour<=23 and goal<=night(t.date())
    for k,p in S['posts'].items():
        if not p.get('igbox') or not free and t-when(p.get('at') or p['boxed'])>mins(90): continue   # nothing could go out now, so do not ask
        keep=[]
        for b in list(p['igbox']):
            try: x=G.ig_state(b)
            except (G.Refused,G.Lost) as e:
                keep.append(b)
                if G.stop(e): say('Instagram wants a break:',e);return
                continue
            if x=='PUBLISHED': p.update(ig='published',igat=p.get('igat') or p.get('at') or p.get('boxed'));keep=[];break   # it went out just before a crash
            if x=='FINISHED' and not(place and '-c' in k): ready=ready or(k,p,b)
            if x in('IN_PROGRESS','FINISHED'): keep.append(b)
        old=t-when(p.get('boxed') or stamp(t))>mins(60*23.4 if '-r' in k else 200)
        if p.get('ig') or old or not keep: p.pop('igbox',None);p.pop('boxed',None);ready=None if ready and ready[0]==k else ready;save(f'{k}: Instagram settled')
        elif keep!=p['igbox']: p['igbox']=keep;save(f'{k}: Instagram settled')
    if not ready: return
    k,p,b=ready
    return free and insta(k,p,link_id(),b,p['igbox'],40) and k
def again():
    """a reel of the last day that Instagram never finished gets one more try, in place of a picture; Facebook has the film"""
    t=now();k=next((k for k in sorted(S['posts'],reverse=True) if '-r' in k for p in[S['posts'][k]] if p.get('fb') and p.get('at') and not any(p.get(q) for q in('ig','igbox','noig','again')) and mins(180)<t-when(p['at'])<mins(26*60)),None)
    if not k: return
    p=S['posts'][k];p['again']=1;save(f'{k}: one more try on Instagram')
    try:
        j=G.get(p['fb'],fields='source,description');f='out/again.mp4';subprocess.run(['curl','-sS','-f','-m','600','-o',f,j['source']],check=True,capture_output=True);B=Boxes(link_id(),f,None,j['description'][:2150]);B.sent=1;B.box=[G.ig_reel(B.ig,B.cap,f=f)];B.next=now()+mins(60)
    except Exception as e: say('one more try did not work:',repr(e)[:160]);return
    p['boxed']=stamp(now());return insta(k,p,B.ig,B.ready(now()+mins(10)),B.box) and k
def recover():
    """A run died while something was going out. The upload has a number, so Facebook and Instagram can say what really happened."""
    q=S['sending']
    if not q: return
    k,rec,t=q['key'],q['rec'],now();age=t-when(q['at']);say('clearing up after a crash:',k)
    if q.get('text'): f=G.fb_find(q['text'])
    else: f=G.fb_out(q['v']) if q.get('v') else False
    if f is None and age<mins(180): say('Facebook does not answer yet.');return True
    if f is not False: rec.update(fb=q.get('v') or f or 'unknown',at=q['at'])
    elif q.get('v') and age<mins(180) and k[:10]==str(t.date()) and last('at')+GAP<=t:
        try: at=stamp(now());rec.update(fb=G.fb_publish(q['v'],q['cap']),at=at)
        except (G.Refused,G.Lost) as e: say(e)
    if q.get('box'): rec.update(igbox=q['box'],boxed=q.get('boxed') or q['at'])
    if not rec.get('fb') and not rec.get('igbox'): rec['lost']=1
    S['posts'][k]=rec;S['no' if '-r' in k else 'cards']+=1;S['sending']=None;save(f'{k}: cleared up after a crash')
def check():
    if not(G.PAGE and G.TOK): say('Not connected yet. Nothing to do.');out(do='');return
    if not S['start']: S['start']=stamp(now());save('The first day')
    if S['pause'] and when(S['pause'][0])>now():
        try:
            if S['pause'][1]==368: raise RuntimeError('Facebook asked for a break')
            G.get(G.PAGE,fields='id')   # a new key ends the rest at once
        except RuntimeError as e: say('Resting:',e);out(do='');return
    S['pause']=None
    try: busy=recover()
    except (G.Refused,G.Lost) as e: say('clearing up later:',e);busy=True
    s=None if busy else due(now())
    if s:
        try: G.get(G.PAGE,fields='id')
        except G.Lost: pass
        except G.Refused as e:
            if e.code in G.FATAL: pause(e);save('Facebook key refused');out(do='');raise SystemExit(f'{e}\nThe Facebook key does not work any more: open "Connect The GOAT Ledger" on the Mac once.')   # one alarm every twelve hours
    elif not busy: settle()
    out(do={'r':'reel','c':'card'}[s.kind] if s else '',key=s.key if s else '')
# ---- pictures
def picture(i,topic,skip=()):
    day=str((now()-mins(7*24*60)).date())
    do([sys.executable,'cards.py','make',topic,i],900,CARD_USED=json.dumps([p['t'] for k,p in S['posts'].items() if '-c' in k and p.get('t')]+list(skip)),CARD_RECENT=json.dumps([S['posts'][k]['t'] for k in sorted(S['posts'],reverse=True) if '-r' in k and k[:10]>=day and S['posts'][k].get('t')]))
    J=json.load(open(f'out/{i}.card.json'))
    if not J['caption']['text'] or not 1<=len(J['files'])<=10: raise RuntimeError('caption or picture missing')
    for f in J['files']:
        q=subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height,codec_name','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip()
        if q!='mjpeg,1080,1350' or not 40e3<os.path.getsize(f)<8e6: raise RuntimeError(f'bad picture {f} {q}')
    return J
def card(dry=False,topic=None):
    os.makedirs('out',exist_ok=True);s=None if dry else slot(os.environ.get('KEY'))
    if dry: J=picture(f'k{now():%d%H%M}',topic or 'auto');say(J['caption']['text']+'\n\n'+J['caption']['tags']);return
    if not s or s.kind!='c' or s.key in S['posts'] or S['sending']: say('Nothing to make.');return
    i=f"c{S['cards']+1:04d}"
    for n in range(2):
        try: J=picture(i,'auto');break
        except Exception as e: err=clean(repr(e))[:200];say('picture failed:',err)
    else: failed(s.key,'no picture: '+err)
    c=J['caption'];text=c['text']+'\n\n'+c['tags'];rec=dict(t=J.get('topic') or i);goal=max(s.at,last('at')+GAP)
    if now()>s.at+mins(60): say('Too late for this picture, it is let go.');return
    try: ids=G.fb_photos(J['files'])
    except (G.Refused,G.Lost) as e: pause(e);failed(s.key,f'Facebook did not take the picture: {e}')
    hold(goal);ready_to_send(s.key,rec,text=text)
    try: at=stamp(now());rec.update(fb=G.fb_post(ids,text),at=at)
    except (G.Refused,G.Lost) as e: pause(e);S['sending']=None;failed(s.key,f'Facebook refused the picture: {e}')
    S['posts'][s.key]=rec;S['cards']+=1;S['sending']=None;S['tries'].pop(s.key,None);save(f'{s.key} is out',*changed());say('on Facebook')
    ig=link_id()
    if not ig: return
    k=settle(True) or again()
    if k: say('Instagram: the reel',k,'took the place of the picture');return
    if last('igat')+GAP>now()+mins(40): return
    try:
        try: box=G.ig_pictures(ig,text[:2150],public(*J['files']))
        except (G.Refused,RuntimeError) as e:
            if G.stop(e): raise
            say('  by the Facebook copy:',e);box=G.ig_pictures(ig,text[:2150],[G.get(p,fields='images')['images'][0]['source'] for p in ids])
        rec['boxed']=stamp(now());x=''
        for _ in range(20):
            x=G.ig_state(box)
            if x!='IN_PROGRESS': break
            sleep(10)
        if x!='ERROR': insta(s.key,rec,ig,box if x=='FINISHED' else None,[box])
    except (G.Refused,G.Lost,RuntimeError) as e: say('Instagram did not take the picture:',e)
def key():
    if G.BAD: raise SystemExit(f'The Facebook key does not work: {G.BAD}')
    if not(G.PAGE and G.TOK): say('Not connected yet.');return
    d=G.call('GET','debug_token',dict(input_token=G.USER or G.TOK)).get('data',{});e,a=d.get('expires_at'),d.get('data_access_expires_at') or 0;f=lambda x:time.strftime('%Y-%m-%d',time.gmtime(x))
    say('key works:',d.get('is_valid'),'| runs out:','never' if not e else f(e),'| data access until:',f(a) if a else 'not said')
    if not d.get('is_valid') or min([x for x in(e,a) if x],default=9e12)-time.time()<12*86400: raise SystemExit('The Facebook key needs renewing soon: open "Connect The GOAT Ledger" on the Mac once.')
def main(a):
    load();dry='--dry' in a;topic=a[a.index('--dry')+1] if dry and a.index('--dry')+1<len(a) else None
    if a[0]=='check': check()
    elif a[0]=='prepare': prepare(dry,topic)
    elif a[0]=='finish': finish(a[1],int(a[2]),dry)
    elif a[0]=='card': card(dry,topic)
    elif a[0]=='key': key()
    elif a[0]=='fresh': do([sys.executable,'topics.py','fresh'],2700);store('New films about today',*changed())
    elif a[0]=='now': by_hand(a[1:])
    else: raise SystemExit(__doc__)
load();BASE=git('rev-parse','HEAD').stdout.strip() if GIT else ''
if __name__=='__main__':
    if len(sys.argv)<2: raise SystemExit(__doc__)
    main(sys.argv[1:])

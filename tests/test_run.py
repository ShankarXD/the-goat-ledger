"""Three weeks of The GOAT Ledger in about a minute, offline: a made-up Facebook and Instagram, a made-up clock, a real git repository.
python3 tests/test_run.py        (nothing is sent anywhere, nothing outside a temporary folder is touched)"""
import base64,collections,contextlib,datetime as D,io,json,os,random,re,shutil,subprocess,sys,tempfile,http.server,threading,urllib.parse
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));TMP=tempfile.mkdtemp(prefix='gl-test-');WORK=TMP+'/work'
TOKEN='EAAtestTESTtestTESTtestTESTtestTEST0123456789abcdefghij';os.environ.update(GITHUB_ACTIONS='1',GITHUB_REPOSITORY='someone/somewhere',FB_PAGE_ID='1000',FB_PAGE_TOKEN=TOKEN,GEMINI_API_KEY='',GIT_CONFIG_GLOBAL=TMP+'/gitconfig')
open(TMP+'/gitconfig','w').write('[user]\nname=t\nemail=t@example.com\n[init]\ndefaultBranch=main\n[advice]\ndetachedHead=false\n')
sh=lambda *a,**k:subprocess.run(a,check=True,capture_output=True,text=True,**k).stdout
R=random.Random(5);PEOPLE=[f'p{i}' for i in range(90)];FORMATS='duel clubwar goatrace guess story top number'.split()
BANK=[dict(t=f'{f}:{n}',format=f,sport=R.choice(['nba','nfl','boxing','tennis','mixed']) if R.random()<.3 else 'soccer',who=R.sample(PEOPLE,2 if f in('duel','clubwar') else 3 if f=='goatrace' else 1),text=f'pitch {n}') for n in range(700) for f in[R.choice(FORMATS)]]
sh('git','init','-q','--bare',TMP+'/origin.git');os.makedirs(WORK);os.chdir(WORK);sh('git','init','-q');sh('git','remote','add','origin',TMP+'/origin.git')
for f in('run.py','graph.py','bare.py','viral.py','learn.py','scout.py','jury.py','config.json'): shutil.copy(f'{HERE}/{f}',WORK)
open('topics.py','w').write('import json,sys\nprint(json.dumps(json.load(open("bank.json"))))\n');json.dump(BANK,open('bank.json','w'));json.dump({x['t']:[R.randint(20,95),'2099-01-01'] for x in BANK},open('viral.json','w'));open('.gitignore','w').write('out/\n__pycache__/\n*.new\n')
sh('git','add','.');sh('git','commit','-qm','start');sh('git','push','-q','origin','HEAD:refs/heads/main')
sh('ffmpeg','-y','-v','error','-f','lavfi','-i','testsrc2=s=1080x1350','-vf','noise=alls=30:allf=t','-frames:v','1','-q:v','4',TMP+'/card.jpg')
sys.path.insert(0,WORK);import graph as G,run,learn,scout
REAL_SEND,REAL_LOOK=G.send,run.look
NY=run.TZ;T=[D.datetime(2026,12,30,9,20,tzinfo=NY)]
def forward(s): T[0]=(T[0].astimezone(D.timezone.utc)+D.timedelta(seconds=s)).astimezone(NY)
run.now=lambda:T[0];run.sleep=G.sleep=forward
class Crash(BaseException): pass
class Meta:
    """behaves like Facebook and Instagram, writes down what the public would see"""
    def __init__(s): s.fb=[];s.ig=[];s.vid={};s.box={};s.linked=True;s.n=5000;s.hang=lambda t:0;s.once={};s.down=lambda t:False;s.broken=False;s.calls=collections.Counter()
    def new(s): s.n+=1;return str(s.n)
    def hit(s,name): f=s.once.get(name,0);s.once[name]=max(0,f-1);return f>0
    def __call__(s,method,url,data,headers,file,form,t):
        assert TOKEN not in url,'key in an address';s.calls[T[0].date()]+=1;forward(1)
        if s.down(T[0]): return 'no answer 28 timeout'
        a=s.answer(method,url,data,headers,file,form);return a if isinstance(a,str) else json.dumps(a)
    def answer(s,method,url,d,headers,file,form):
        no=lambda m,c=100:dict(error=dict(message=m,code=c))
        if url.startswith(G.RUP): assert file and os.path.exists(file) and any('OAuth '+TOKEN in h for h in headers);forward(20);return dict(success=True)
        assert url.startswith(G.API) and d['access_token']==TOKEN;p=url[len(G.API):];f=d.get('fields','')
        if p=='1000': return dict(id='1000',**(dict(instagram_business_account=dict(id='77')) if s.linked and 'instagram' in f else {}))
        if p=='1000/video_reels':
            if d['upload_phase']=='start': v=s.new();s.vid[v]=None;return dict(video_id=v)
            v=d['video_id'];assert d['is_ai_generated']=='true' and d['video_state']=='PUBLISHED'
            if s.hit('refuse finish'): return no('try later',1)
            if not s.vid[v]: s.vid[v]=d['description'];s.fb.append((T[0],'reel',d['description']))   # the same upload never goes out twice
            if s.hit('crash after facebook'): raise Crash
            if s.hit('lose answer'): return 'no answer 52 empty reply'
            return dict(success=True)
        if p=='1000/photos': assert form;v=s.new();return dict(id=v)
        if p=='1000/feed':
            s.fb.append((T[0],'card',d['message']))
            if s.hit('crash after card'): raise Crash
            if s.hit('lose card answer'): return ''
            return dict(id='1000_'+s.new())
        if p=='1000/published_posts': return dict(data=[dict(id='1000_x',message=m) for _,k,m in s.fb[::-1][:6]])
        if p=='77/media' and method=='POST':
            if d.get('is_carousel_item'): b=s.new();s.box[b]=dict(at=T[0],cap='',kid=1,ready=T[0]);return dict(id=b)
            assert len(re.findall('#',d['caption']))<=5;reel=d.get('media_type')=='REELS';assert not reel or d['is_ai_generated']=='true' and d['share_to_feed']=='true' and('cover_url' in d or 'thumb_offset' in d)
            if s.broken and reel: return no('media refused')
            b=s.new();s.box[b]=dict(at=T[0],cap=d['caption'],kind='reel' if reel else 'card',ready=T[0]+D.timedelta(minutes=s.hang(T[0]) if reel and s.hang(T[0]) else 3 if reel else .2));return dict(id=b)
        if p=='77/media_publish':
            b=s.box[d['creation_id']]
            if b.get('out') or T[0]<b['ready']: return no('not available',9007)
            b['out']=1;s.ig.append((T[0],b['kind'],b['cap']))
            if s.hit('crash after instagram'): raise Crash
            if s.hit('lose instagram answer'): return ''
            return dict(id='ig'+s.new())
        if p=='77/media': return dict(data=[dict(id='ignew')])
        if p in s.box: b=s.box[p];return dict(status_code='PUBLISHED' if b.get('out') else 'EXPIRED' if T[0]-b['at']>D.timedelta(hours=24) else 'FINISHED' if T[0]>=b['ready'] else 'IN_PROGRESS')
        if p in s.vid:
            if 'status' in f: return dict(status=dict(publishing_phase=dict(status='complete',publish_status='published') if s.vid[p] else dict(status='not_started')))
            if 'source' in f: return dict(source='file://'+TMP+'/card.jpg',description=s.vid[p])
            if 'views' in f: return dict(views=SECRETVIEWS+int(p))
        if p.endswith('/thumbnails'): assert form;return dict(success=not s.hit('cover'))
        if p.endswith('/insights'): return dict(data=[dict(name=k,values=[dict(value=SECRETVIEWS+7)]) for k in d['metric'].split(',')])
        raise AssertionError(p)
SECRETVIEWS=73190000
M=Meta();G.send=M;BROKEN=set();CARDS=dict(ok=True,n=0)
def fake_do(cmd,t,**env):
    """instead of the makers: writes the files they would write"""
    if 'topics.py' in cmd:
        x=next(b for b in BANK if b['t']==cmd[3]);forward(60)
        if x['t'] in BROKEN: raise subprocess.CalledProcessError(1,cmd)
        assert env['ENTRY_NO'].isdigit();json.dump(dict(id=cmd[4],caption=dict(title=x['t'],text=f"[{x['t']}] who?",tags='#a #b #c #d #e')),open(f'out/{cmd[4]}.json','w'))
    elif 'orders.py' in cmd: REMADE.append(json.load(open(f'out/{cmd[2]}.json'))['caption']['title'])
    elif 'say.py' in cmd: os.makedirs('snap',exist_ok=True);open('snap/good.json','a').write(cmd[2]+' ');f=f'out/{cmd[2]}.json';J=json.load(open(f));J['dur']=52.;json.dump(J,open(f,'w'));open(f[:-4]+'wav','w').write('x');forward(200)
    elif 'cards.py' in cmd:
        forward(60)
        if not CARDS['ok']: raise subprocess.CalledProcessError(1,cmd)
        used=json.loads(env['CARD_USED']);json.loads(env['CARD_RECENT']);CARDS['n']+=1;t=f"card:{CARDS['n']}";assert t not in used;n=CARDS['n']%3+1;F=[f'out/{cmd[4]}_{i}.jpg' for i in range(n)]
        for f in F: shutil.copy(TMP+'/card.jpg',f)
        json.dump(dict(topic=t,caption=dict(title='x',text=f'[{t}] picture',tags='#a #b'),files=F),open(f'out/{cmd[4]}.card.json','w'))
    elif 'join' in cmd:
        open(f'out/{cmd[2]}.mp4','w').write('film');shutil.copy(TMP+'/card.jpg',f'out/{cmd[2]}.jpg');forward(20)
    elif cmd[0]=='ffmpeg': open(cmd[-1],'w').write('copy');forward(80)
    else: raise AssertionError(cmd)
LOG=io.StringIO();RACE=[0,0]
real_git=run.git
def racing_git(*a,i=None):
    if a[0]=='push' and 'HEAD:refs/heads/main' in a:
        if RACE[1]: RACE[1]-=1;return subprocess.CompletedProcess(a,1,'','denied')
        if RACE[0]: # somebody else saves in the same second
            RACE[0]-=1;o=TMP+'/other';shutil.rmtree(o,ignore_errors=True);sh('git','clone','-q',TMP+'/origin.git','-b','main',o);open(o+'/learned.txt','a').write('x\n');sh('git','-C',o,'add','.');sh('git','-C',o,'commit','-qm','somebody else');sh('git','-C',o,'push','-q')
    return real_git(*a,i=i)
def job(f,*a,key=None,keep=False):
    """one machine: a fresh copy of the repository, its own output file"""
    if not keep: sh('git','fetch','-q','origin','main');sh('git','reset','-q','--hard','FETCH_HEAD');sh('git','clean','-fdq')
    o=TMP+'/output';open(o,'w').close();os.environ['GITHUB_OUTPUT']=o;os.environ['KEY']=key or '';run.load();run.BASE=real_git('rev-parse','HEAD').stdout.strip()
    with contextlib.redirect_stdout(LOG),contextlib.redirect_stderr(LOG):
        try: f(*a)
        except (Crash,SystemExit) as e: print('ended:',repr(e));DIED.append((T[0],repr(e)[:90]))
    return dict(l.strip().split('=',1) for l in open(o) if '=' in l)
DIED=[];LOSE=[0];REMADE=[];SEEN=collections.Counter();BACK=[];STRICT=[0]
def fake_judge(f,m,jpg=None):
    """about every fourth film comes back once, some never get there, and now and then there is no free question left"""
    forward(90);t=m['title'];SEEN[t]+=1;h=sum(map(ord,t))%16 if STRICT[0] else 9
    if h==5 and SEEN[t]==1: raise run.jury.NoVerdict('quota')
    ok=not(h<4 and SEEN[t]<2 or h==4);k=dict(main='x',more=[],tags=['#a','#b'],line='',about='');m.update(tags=k['tags'])
    if not ok: BACK.append(t)
    return dict(score=93 if ok else 84 if h==4 else 70,passed=ok,leaves_at='3',commands=['faster'],new={},why={},parts={},broken=[],facts={},judges=[]),k
run.jury.one=fake_judge;run.jury.show=lambda v:f"JUDGE {v['score']}"
def one_run():
    forward(60);shutil.rmtree('out',ignore_errors=True);r=job(run.check);k=r.get('key')
    if r.get('do')=='reel':
        i=job(run.prepare,key=k,keep=True).get('id')
        if not i: return
        forward(R.randint(9,16)*60);n=8
        if LOSE[0]: LOSE[0]-=1;n=7
        for q in range(n): open(f'out/{i}.part{q:02d}.mp4','w').write('x')
        job(run.finish,i,8)
    elif r.get('do')=='card': forward(60);job(run.card,key=k)
def simulate(start,days,events,seed=1):
    """wakes the robot every 20 to 26 minutes; events: {(day, 'HH:MM'): function}"""
    T[0]=start;E=sorted((D.datetime.combine(start.date()+D.timedelta(days=d),D.time(*map(int,h.split(':'))),NY),f) for (d,h),f in events.items());end=D.datetime.combine(start.date()+D.timedelta(days=days),D.time(0,1),NY);wake=start
    while T[0]<end:
        while E and E[0][0]<=T[0]: E.pop(0)[1]()
        one_run();wake+=D.timedelta(minutes=R.randint(20,26))
        while wake<=T[0]: wake+=D.timedelta(minutes=R.randint(20,26))
        T[0]=wake
topic=lambda c:re.match(r'\[(.*?)\]',c)[1]
# ------------------------------------------------------------------ the tests
def test_three_weeks():
    run.do,run.git,run.look=fake_do,racing_git,lambda f,want:None;start=T[0]
    def later(h): return lambda:forward(h*3600)
    def once(k,n=1): return lambda:M.once.__setitem__(k,n)
    def put(o,k,v): return lambda:setattr(o,k,v)
    def slow(h): return lambda:setattr(M,'hang',lambda t:h*60)
    def item(o,k,v): return lambda:o.__setitem__(k,v)
    best=lambda:BROKEN.update(x['t'] for x in sorted(BANK,key=lambda x:-V[x['t']][0])[:60]);V=json.load(open('viral.json'))
    def hand():
        shutil.rmtree('out',ignore_errors=True)
        def go(): os.makedirs('out',exist_ok=True);J=dict(topic='hand:one',format='story',sport='soccer',who={'pele':{}},dur=30,caption=dict(title='By hand',text='[hand:one] By hand',tags='#soccer'));json.dump(J,open('out/h1.json','w'));[open('out/h1.'+x,'w').write('x') for x in('mp4','jpg')];run.by_hand([]);run.by_hand([])
        job(go);assert run.S['posts'][f'{run.now().date()}-r0'].get('fb'),run.S['posts'];print('by hand ok')
    M.linked=False;EV={(4,'04:10'):hand,(2,'00:30'):put(M,'linked',True),                          # Instagram is linked on the third day
        (5,'00:30'):slow(4),(6,'00:30'):slow(0),                                  # Instagram hangs for four hours, all day (Monday)
        (6,'10:30'):once('crash after facebook'),(6,'19:30'):once('crash after instagram'),
        (7,'10:30'):item(RACE,0,3),                                               # three rejected pushes in a row
        (8,'00:30'):best,(9,'00:30'):BROKEN.clear,                                # the sixty best topics have no data for a day
        (9,'10:00'):later(5),                                                     # nothing runs from 10:00 to 15:00: the reel of 12:00 is three hours late
        (10,'05:00'):item(CARDS,'ok',False),(11,'00:30'):item(CARDS,'ok',True),
        (11,'08:30'):item(LOSE,0,1),                                              # one drawn stretch is missing (Sunday)
        (12,'07:00'):once('crash after card'),(12,'13:00'):once('lose card answer'),(12,'15:30'):once('lose answer'),(12,'19:30'):once('lose instagram answer'),
        (13,'10:00'):put(M,'broken',True),(13,'12:40'):put(M,'broken',False),     # Instagram refuses every copy of one reel
        (14,'00:30'):put(M,'down',lambda t:day(t)==14 and(t.hour==11 or t.hour==12 and t.minute<50)),       # Facebook and Instagram away for two hours
        (15,'10:30'):item(RACE,1,10),                                             # GitHub takes no save at all, then recovers
        (17,'00:30'):slow(5),(18,'00:30'):slow(0),                                # a whole Saturday of hanging
        (18,'09:00'):once('refuse finish',2)}
    day=lambda t:(t.date()-start.date()).days;simulate(start,21,EV)
    odd={0,2,5,6,8,9,10,11,12,13,14,15,17,18}
    reels=[(t,topic(c)) for t,k,c in M.fb if k=='reel'];cards=[(t,topic(c)) for t,k,c in M.fb if k=='card'];ir=[(t,topic(c)) for t,k,c in M.ig if k=='reel'];ic=[(t,topic(c)) for t,k,c in M.ig if k=='card']
    if os.environ.get('SHOW'):
        for n in range(21): print(n,*[f"\n   {name} "+' '.join(f'{t:%H:%M}{k[0]}' for t,k,_ in L if day(t)==n) for name,L in(('fb',M.fb),('ig',M.ig))],'\n   died',[(f'{t:%H:%M}',w) for t,w in DIED if day(t)==n])
    # 1. nothing twice, anywhere
    for L in(reels,cards,ir,ic): assert len({c for _,c in L})==len(L),[c for c,n in collections.Counter(c for _,c in L).items() if n>1]
    # 2. at least 115 minutes between two posts, on each network
    for name,L in(('facebook',M.fb),('instagram',M.ig)):
        g=[((b[0]-a[0]).total_seconds()/60,b[0]) for a,b in zip(L,L[1:])];assert min(g)[0]>=114.9,(name,min(g))
    # 3. number and time
    miss=[];byday=collections.defaultdict(list)
    for t,_ in reels: byday[day(t)].append(t)
    for n in range(21):
        S=[s for s in run.slots(start.date()+D.timedelta(days=n))];want=[s.at for s in S if s.kind=='r'];cw=[s.at for s in S if s.kind=='c'];got=byday[n];gc=[t for t,_ in cards if day(t)==n]
        if n not in odd|{0}:
            got=got[n==4:];assert len(got)==len(want) and len(gc)==len(cw),(n,got,gc)
            for a,b in zip(got+gc,want+cw): assert -5<=(a-b).total_seconds()<=180,(n,str(a),str(b))
        elif len(got)<len(want) or len(gc)<len(cw): miss.append(f'day {n}: {len(got)}/{len(want)} reels, {len(gc)}/{len(cw)} pictures')
        assert len(got)<=len(want) and len(gc)<=len(cw) and len(got)>=(2 if n in(0,14,15) else len(want)-(n==0)),(n,got)
        for t in got+gc: assert 7<=t.hour<=23
    # 4. variety
    B={'hand:one':dict(t='hand:one',sport='soccer',format='hand',who=['pele']),**{x['t']:x for x in BANK}};H=[(t,B[c]) for t,c in reels];share=sum(x['sport']!='soccer' for _,x in H)/len(H)
    assert .2<=share<=.3,share
    off=[i for i in range(1,len(H)-3) if sum(x['sport']!='soccer' for _,x in H[i:i+4])!=1];assert len(off)<=4,off   # a reel that was late can change the order a little
    for n in range(21):
        f=[x['format'] for t,x in H if day(t)==n];assert len(set(f))==len(f),(n,f)
        a={w for t,x in H if day(t)==n for w in x['who']};b={w for t,x in H if day(t)==n+1 for w in x['who']};assert not a&b,(n,a&b)
    # 5. what the robot remembers is what the public saw
    sh('git','fetch','-q','origin','main');S=json.loads(sh('git','show','FETCH_HEAD:state.json'));P=S['posts'];assert S['sending'] is None
    assert {p['t'] for k,p in P.items() if '-r' in k and p.get('fb')}=={c for _,c in reels} and {p['t'] for k,p in P.items() if '-c' in k and p.get('fb')}=={c for _,c in cards}
    assert {p['t'] for k,p in P.items() if '-r' in k and p.get('ig')}=={c for _,c in ir}
    nos=[p['no'] for k,p in P.items() if p.get('no')];assert len(set(nos))==len(nos)
    late=[c for t,c in reels if day(t)>=2 and c not in {c for _,c in ir}];assert len(late)<=3,('never on Instagram',late)   # two days in this test Instagram hangs for hours
    assert not [1 for t,_,_ in M.ig if day(t)<2]
    assert not {c for t,c in reels if day(t)==8}&{x['t'] for x in sorted(BANK,key=lambda x:-V[x['t']][0])[:60]}
    assert len(sh('git','show','FETCH_HEAD:snap/good.json').split())>=len(reels)
    # 6. nothing secret in the log or in the repository
    log=LOG.getvalue();repo=''.join(sh('git','show',f'FETCH_HEAD:{f}') for f in sh('git','ls-tree','-r','--name-only','FETCH_HEAD').split())+sh('git','log','--format=%B%an%ae','FETCH_HEAD')
    for x in(TOKEN,TOKEN[:20],urllib.parse.quote(TOKEN),str(SECRETVIEWS)[:4]): assert x not in log and x not in repo,x
    marks=json.loads(sh('git','show','FETCH_HEAD:learn.json'));assert len(marks['marks'])>30 and {tuple(sorted(m)) for m in marks['marks'].values()}=={('f','m','s','w')} and {m['m'] for m in marks['marks'].values()}=={1,2,3,4,5}
    assert max(M.calls.values())<700,M.calls
    assert all(p.get('judge') in(93,'by hand') for k,p in P.items() if '-r' in k and p.get('fb')),P
    print(f'three weeks: {len(reels)} reels and {len(cards)} pictures on Facebook, {len(ir)} and {len(ic)} on Instagram, {share:.0%} US sports, {sorted(M.calls.values())[len(M.calls)//2]} to {max(M.calls.values())} questions to Meta a day, {len(DIED)} runs that ended badly on purpose');print('  let go:','; '.join(miss) or 'nothing')
def test_no_key():
    p,G.PAGE=G.PAGE,'';b=io.StringIO()
    try:
        r=job(run.check);assert r['do']=='' and 'Not connected yet' in LOG.getvalue()
        with contextlib.redirect_stdout(b): scout.main();run.key()
        n=len(DIED);assert learn.refresh() is False;assert b.getvalue().count('Not connected yet')==2
    finally: G.PAGE=p
def test_dead_key():
    """one alarm, then twelve quiet hours"""
    old=G.send;G.send=lambda *a:json.dumps(dict(error=dict(message='Session has expired '+TOKEN,code=190)))
    try:
        T[0]=D.datetime(2027,2,3,11,0,tzinfo=NY);n=len(DIED);job(run.check);assert len(DIED)==n+1 and 'Connect The GOAT Ledger' in LOG.getvalue();forward(1500);job(run.check);assert len(DIED)==n+1
    finally: G.send=old
    forward(1500);q=job(run.check);assert q['do']=='reel' and run.S['pause'] is None,q   # connected again: work goes on at once
    assert TOKEN not in LOG.getvalue()
def test_timetable():
    for d,h in(('2027-03-14',['07:30','10:00','13:00','16:00','19:00','22:00']),('2027-03-15',['07:30','10:00','13:00','16:00','19:00','22:00'])): # also when summer time starts
        S=run.slots(D.date.fromisoformat(d));assert [f'{s.at:%H:%M}' for s in S]==h and all(run.slot(s.key).at==s.at for s in S)
    assert run.slot('2027-01-01-x1') is None and run.slot('$(id)') is None
def test_empty_bank():
    run.S.clear();run.S.update(run.fresh_state());day=D.date(2027,12,1);L=[dict(t=f'a{i}',format=FORMATS[i%7],sport='soccer',who=[f'w{i}']) for i in range(300)]
    run.S['posts']={f'{day-D.timedelta(days=300-i)}-r1':dict(t=f'a{i}',f=FORMATS[i%7],s='soccer',w=[f'w{i}']) for i in range(300)};C=run.choose(L,day,lambda x:0);assert C and all(int(x['t'][1:])<181 for x in C)
def test_scout():
    N=dict(messi={' messi ',' lionel messi '},son={' heungmin son '});post=lambda c,l:dict(caption=c,like_count=l,comments_count=0)
    A=[('a',[post('Quiet day',100)]*8+[post('MESSI vs Ronaldo?',500),post('Leo Messi: the record',400),post('What a season',90)]),('b',[post('ok',10)]*8+[post('messi versus Mbappé',30)]*3),('c',[])]
    r=scout.study(A,N);assert r['people']=={'messi':3.0} and 'son' not in r['people'],r
    json.dump(dict(day=str(run.now().date()),**r),open('scout.json','w'));f=scout.adjust();assert f(dict(format='story',who=['messi']))>9 and f(dict(format='story',who=['x']))==0 and 'messi' in scout.table();os.remove('scout.json')
    assert 'Quiet' not in json.dumps(r)
def test_real_curl():
    """what really goes over the wire, against a little server on this machine"""
    got=[]
    class H(http.server.BaseHTTPRequestHandler):
        def do_POST(s): got.append((s.path,dict(s.headers),s.rfile.read(int(s.headers['Content-Length']))));s.send_response(200);s.end_headers();s.wfile.write(b'{"id":"1"}')
        def do_GET(s): got.append((s.path,{},b''));s.send_response(400);s.end_headers();s.wfile.write(json.dumps(dict(error=dict(message='bad '+TOKEN,code=100))).encode())
        def log_message(*a): pass
    w=http.server.HTTPServer(('127.0.0.1',0),H);threading.Thread(target=w.serve_forever,daemon=True).start();u=f'http://127.0.0.1:{w.server_port}/';send=REAL_SEND;text='Pelé "10" said:\n50% & more \\ #one'
    os.environ['no_proxy']='127.0.0.1';send('POST',u+'a',dict(caption=text,access_token=TOKEN),[],None,None,20);assert urllib.parse.parse_qs(got[-1][2].decode())['caption']==[text]
    open('x "1".bin','wb').write(bytes(range(256))*9);send('POST',u+'b',{},['offset: 0','Authorization: OAuth '+TOKEN,'Content-Type: application/octet-stream'],'x "1".bin',None,20);assert got[-1][2]==bytes(range(256))*9 and got[-1][1]['offset']=='0'
    send('POST',u+'c',dict(published='false',access_token=TOKEN),[],None,TMP+'/card.jpg',20);assert b'name="source"' in got[-1][2] and b'image/jpeg' in got[-1][2] and open(TMP+'/card.jpg','rb').read() in got[-1][2]
    old,G.send,api=G.send,send,G.API;G.API=u
    try: G.get('x',fields='a{b}');assert 0
    except G.Refused as e: assert e.code==100 and TOKEN not in str(e) and 'a%7bb%7d' in got[-1][0].lower()
    finally: G.send,G.API=old,api
    w.shutdown()
def test_film_check():
    """real films: a good one passes, black, silent, short, slow and still ones do not"""
    def make(n,src,snd='sine=f=300',d=50,fps=60,size='1080x1920'): f=f'{TMP}/{n}.mp4';sh('ffmpeg','-y','-v','error','-f','lavfi','-i',f'{src}{"" if src.endswith("=") else ":"}s={size}:r={fps}:d={d}','-f','lavfi','-i',f'{snd}{":" if "=" in snd else "="}d={d}','-c:v','libx264','-preset','ultrafast','-b:v','3M','-minrate','3M','-maxrate','3M','-bufsize','3M','-x264-params','nal-hrd=cbr','-pix_fmt','yuv420p','-shortest',f);return f
    REAL_LOOK(make('good','testsrc2='),50)
    for n,why,a in(('black','black',dict(src='color=c=0x080a08')),('still','stand still',dict(src='smptebars=')),('silent','silent',dict(src='testsrc2=',snd='anullsrc')),('short','length',dict(src='testsrc2=',d=12)),('slow','format',dict(src='testsrc2=',fps=30)),('wide','format',dict(src='testsrc2=',size='1920x1080'))):
        try: REAL_LOOK(make(n,**a),a.get('d',50))
        except RuntimeError as e: assert why in str(e),(n,e)
        else: raise AssertionError(n+' was accepted')
def test_zz_judge():
    """ten days with a strict judge: under 90 only the best of its time goes out, nothing twice, the gaps stay, hardly a place stays empty"""
    STRICT[0]=1;run.do,run.git,run.look=fake_do,racing_git,lambda f,want:None;T[0]=D.datetime(2027,3,1,0,5,tzinfo=NY);a=T[0];simulate(a,10,{});STRICT[0]=0
    F=[(t,k,topic(c)) for t,k,c in M.fb if t>=a];Q=[c for _,k,c in F if k=='reel'];want=sum(s.kind=='r' for n in range(10) for s in run.slots(a.date()+D.timedelta(days=n)))
    assert len(set(Q))==len(Q) and min((y[0]-x[0]).total_seconds() for x,y in zip(F,F[1:]))>=114.9*60 and BACK and REMADE
    assert all(p['judge'] in(93,84) for k,p in run.S['posts'].items() if k>='2027-03' and '-r' in k and p.get('fb')) and not set(Q)&{x for x in BACK if SEEN[x]<2 and sum(map(ord,x))%16<4}
    print(f'judge: {len(Q)} of {want} places filled, {len(BACK)} sent back, {len(set(REMADE))} made again, {len(set(REMADE)&set(Q))} of them out, {sum(k=="card" for _,k,_ in F)} pictures');assert len(Q)>=want*.95
if __name__=='__main__':
    try:
        with contextlib.redirect_stderr(sys.stderr):
            for n,f in list(globals().items()):
                if n.startswith('test_') and(len(sys.argv)<2 or sys.argv[1] in n): f();print('ok',n,flush=True)
    except BaseException: open('/tmp/gl-test.log','w').write(LOG.getvalue());print('log: /tmp/gl-test.log');raise
    finally: os.chdir('/');shutil.rmtree(TMP,ignore_errors=True)

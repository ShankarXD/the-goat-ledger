"""Everything that talks to Facebook and Instagram, through their official Graph API. Knows nothing about times or topics.
A reel is always uploaded first and published by its number afterwards, so asking twice can never post it twice."""
import json,os,re,subprocess,time,urllib.parse
VER=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'config.json')))['graph_version']
API=f'https://graph.facebook.com/{VER}/';RUP='https://rupload.facebook.com/'
PAGE,TOK=os.environ.get('FB_PAGE_ID','').strip(),os.environ.get('FB_PAGE_TOKEN','').strip()
sleep=time.sleep
def clean(s):
    """nothing secret may reach the public log"""
    s=str(s)
    for k in(TOK,globals().get('USER') or '',os.environ.get('GEMINI_API_KEY','').strip()): s=s.replace(k,'***').replace(urllib.parse.quote(k),'***') if k else s
    return re.sub(r'EAA[A-Za-z0-9]{12,}|AIza[\w-]{20,}|(?<=access_token=)[^&\s"]+','***',s)
def say(*a): print(*[clean(x) for x in a],flush=True)
class Refused(RuntimeError):
    """a clear no from Meta"""
    def __init__(s,e): s.code=e.get('code');super().__init__(clean(f"Meta says {s.code}/{e.get('error_subcode','')}: {e.get('error_user_msg') or e.get('message','')}"[:300]))
class Lost(RuntimeError):
    """no readable answer: it may or may not have worked"""
FATAL={190,368,102};LIMIT={4,17,32,613,80002,80001}
def send(method,url,data,headers,file,form,t):
    """one request with curl. Everything goes in through its standard input, so no key shows in the list of running programs"""
    q=lambda s:str(s).replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
    L=[f'url = "{q(url)}"',f'request = "{method}"']+['get']*(method=='GET')+[f'header = "{q(h)}"' for h in headers]
    if form: L+=[f'form-string = "{q(k)}={q(v)}"' for k,v in data.items()]+[f'form = "source=@{q(form)};type=image/jpeg"']
    else: L+=[f'data = "{k}={urllib.parse.quote(str(v),safe="")}"' for k,v in data.items()]
    if file: L.append(f'data-binary = "@{q(file)}"')
    r=subprocess.run(['curl','-sS','-m',str(t),'-K','-'],input='\n'.join(L),capture_output=True,text=True);return r.stdout or f'no answer {r.returncode} {r.stderr[:160]}'
def call(method,path,data=None,headers=(),file=None,form=None,t=300):
    web=path.startswith('http');d=dict(data or {})
    if not web: d['access_token']=TOK
    a=send(method,path if web else API+path,d,headers,file,form,t)
    try: j=json.loads(a)
    except ValueError: raise Lost(clean(f'unreadable answer: {a[:160]!r}'))
    if isinstance(j,dict) and j.get('error'): raise Refused(j['error'] if isinstance(j['error'],dict) else dict(message=j['error']))
    if isinstance(j,dict) and j.get('debug_info'): raise Refused(dict(message=str(j['debug_info'])[:200],code=j['debug_info'].get('type') if isinstance(j['debug_info'],dict) else None))
    return j
get=lambda path,**d:call('GET',path,d,t=60)
USER=BAD=None
def login():
    """connected from a phone: only one key was saved, the person's own. The Page's key is asked for with it, each time, and never stored or shown"""
    global PAGE,TOK,USER,BAD
    if PAGE or not TOK: return
    USER=TOK
    try: P=[p for p in get('me/accounts',limit=100,fields='id,name,access_token').get('data',[]) if p.get('name','').strip().lower()==json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'config.json')))['page'].lower()]
    except (Refused,Lost) as e: BAD=e;say('The key was not accepted:',e);return
    if len(P)==1: PAGE,TOK=P[0]['id'],P[0]['access_token']
    else: BAD=Refused(dict(message='the key does not show the Page, tick it when making the key'));say(BAD)
login()
def stop(e): return getattr(e,'code',None) in FATAL|LIMIT
def retry(f,n=3,wait=20):
    for i in range(n):
        try: return f()
        except (Refused,Lost) as e:
            say('  attempt',i+1,'failed:',e)
            if i==n-1 or stop(e): raise
            sleep(wait*(i+1))
import bare
def put(url,f):
    if f.endswith('.mp4'): bare.bare(f)   # no metadata leaves the house
    return call('POST',url,headers=[f'Authorization: OAuth {TOK}','offset: 0',f'file_size: {os.path.getsize(f)}','Content-Type: application/octet-stream'],file=f,t=900)
# ---- Facebook
def fb_upload(mp4):
    def up():
        v=call('POST',f'{PAGE}/video_reels',dict(upload_phase='start'))['video_id'];put(f'{RUP}video-upload/{VER}/{v}',mp4);return v
    return retry(up)
def fb_out(v):
    """did this reel go out? True or False, None when Facebook does not say"""
    try: p=(get(v,fields='status').get('status') or {}).get('publishing_phase') or {}
    except (Refused,Lost): return None
    return p.get('publish_status')=='published' or p.get('status') in('complete','in_progress')
def fb_publish(v,c):
    d=dict(upload_phase='finish',video_id=v,video_state='PUBLISHED',title=c['title'][:90],description=c['text']+'\n\n'+c['tags'],is_ai_generated='true')
    for n in range(4):
        try: call('POST',f'{PAGE}/video_reels',d);return v
        except (Refused,Lost) as e:
            say('  publish:',e)
            if stop(e): raise
            sleep(15*(n+1))
            if fb_out(v): return v      # only the answer was lost
            if n==3: raise
def fb_cover(v,jpg,n=1):
    for i in range(n):
        try:
            if call('POST',f'{v}/thumbnails',dict(is_preferred='true'),form=jpg,t=120).get('success'): return 1
        except (Refused,Lost) as e: say('  cover:',e)
        if i<n-1: sleep(25*(i+1))
def fb_photos(files): return [retry(lambda:call('POST',f'{PAGE}/photos',dict(published='false'),form=f,t=180)['id']) for f in files]
def fb_find(text):
    """a post is not published by number, so after a lost answer look whether it is on the page"""
    w=' '.join(text.split())[:80]
    for n in range(3):
        try: return next((p['id'] for p in get(f'{PAGE}/published_posts',fields='id,message',limit=6).get('data',[]) if ' '.join(p.get('message','').split())[:80]==w),False)
        except (Refused,Lost) as e: say('  looking for the post:',e);sleep(15)
def fb_post(ids,text):
    d={'message':text,**{f'attached_media[{i}]':json.dumps(dict(media_fbid=p)) for i,p in enumerate(ids)}}
    for n in range(3):
        try: return call('POST',f'{PAGE}/feed',d)['id']
        except Refused as e:
            say('  picture post:',e)
            if n==2 or stop(e): raise
            sleep(20*(n+1))
        except Lost as e:
            say('  picture post:',e);sleep(20);f=fb_find(text)
            if f: return f
            if f is None: return 'unknown' # Facebook does not answer at all: rather one post less than the same one twice
# ---- Instagram: a "box" is an uploaded post that waits to be published; it lives for 24 hours
def ig_id(): return (get(PAGE,fields='instagram_business_account').get('instagram_business_account') or {}).get('id')
def ig_reel(ig,cap,f=None,link=None,cover=None):
    d=dict(media_type='REELS',caption=cap,is_ai_generated='true',share_to_feed='true',**(dict(cover_url=cover) if cover else dict(thumb_offset=900)))
    if link: return call('POST',f'{ig}/media',dict(d,video_url=link))['id']
    m=call('POST',f'{ig}/media',dict(d,upload_type='resumable'));put(m.get('uri') or f"{RUP}ig-api-upload/{VER}/{m['id']}",f);return m['id']
def ig_pictures(ig,cap,links):
    if len(links)==1: return call('POST',f'{ig}/media',dict(image_url=links[0],caption=cap))['id']
    kids=[call('POST',f'{ig}/media',dict(image_url=u,is_carousel_item='true'))['id'] for u in links[:10]]
    for k in kids: # the album can only be put together once every picture is in
        for _ in range(12):
            if ig_state(k)!='IN_PROGRESS': break
            sleep(5)
    return call('POST',f'{ig}/media',dict(media_type='CAROUSEL',children=','.join(kids),caption=cap))['id']
def ig_state(box): return get(box,fields='status_code').get('status_code') or 'IN_PROGRESS'
def ig_publish(ig,box):
    for n in range(3):
        try: return call('POST',f'{ig}/media_publish',dict(creation_id=box))['id']
        except (Refused,Lost) as e:
            say('  instagram publish:',e)
            if stop(e): raise
            sleep(15*(n+1))
            if ig_state(box)=='PUBLISHED': return ig_newest(ig)
            if n==2: raise
def ig_newest(ig):
    try: return get(f'{ig}/media',fields='id',limit=1)['data'][0]['id']
    except Exception: return 'published'

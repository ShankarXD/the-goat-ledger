"""Live data only: every page is fetched from Wikipedia when a reel is made (cached for that run), as it stood two days ago: jokes and typing mistakes are usually gone by then."""
import datetime,functools,hashlib,json,os,re,subprocess,time,urllib.parse
C=os.environ.get('GL_CACHE','.cache')
PAGES=os.environ.get('GL_PAGES','')   # tests: a folder of pages fetched earlier, no network
OFF=os.environ.get('GL_OFFLINE','')   # tests and `list`: only the saved readings, no network
UA='sports-ledger/1.0 (automated reader, low volume)'
API='https://en.wikipedia.org/w/api.php?format=json&formatversion=2&'
PACE=[0]
def curl(u,t=60):
    """Wikipedia's rules: say what you are, go slowly, and wait as long as it asks"""
    code=''
    for k in range(6):
        time.sleep(max(0,PACE[0]-time.time()));PACE[0]=time.time()+1
        r=subprocess.run(['curl','-sSgL','--compressed','-m',str(t),'-A',UA,'-D','-','-o','-',u],capture_output=True)
        h,_,b=r.stdout.partition(b'\r\n\r\n')
        while b[:5]==b'HTTP/': h,_,b=b.partition(b'\r\n\r\n')
        m=re.match(rb'HTTP/\S+ (\d+)',h);code=m[1].decode() if m else 'none'
        if code=='200': return b
        if code=='404': break
        w=re.search(rb'(?im)^retry-after:\s*(\d+)',h);time.sleep(min(70,int(w[1])+1 if w else 6+10*k))
    raise RuntimeError(f'source down: {u[:90]} {code}')
def get(u):
    os.makedirs(C,exist_ok=True);f=f'{C}/{hashlib.md5(u.encode()).hexdigest()}'
    if os.path.exists(f) and time.time()-os.path.getmtime(f)<86400: return open(f,'rb').read()
    b=curl(u)
    with open(f+f'.{os.getpid()}','wb') as h: h.write(b)
    os.replace(f+f'.{os.getpid()}',f);return b
class Offline(Exception): pass
USED=[]   # titles read for this film: they become its source links
@functools.lru_cache(maxsize=None)
def page(kind,title):
    """kind w = wikitext, h = rendered html -> (real title, text)"""
    if OFF: raise Offline(title)
    if PAGES:
        f=f"{PAGES}/{kind}_{urllib.parse.quote(title,safe='')[:180]}"
        if not os.path.exists(f): raise Offline(f'not in the test folder: {kind} {title}')
        x=json.load(open(f))
        if not x['text']: raise ValueError('no page '+title)
        return x['title'],x['text']
    d=(datetime.date.today()-datetime.timedelta(days=2)).isoformat()+'T00:00:00Z'
    q=json.loads(get(API+'action=query&prop=revisions&rvlimit=1&rvprop='+('ids|content&rvslots=main' if kind=='w' else 'ids')+'&redirects=1&rvstart='+d+'&titles='+urllib.parse.quote(title)))['query']['pages'][0]
    if 'revisions' not in q: raise ValueError('no page '+title)
    r=q['revisions'][0]
    if kind=='w': return q['title'],r['slots']['main']['content']
    return q['title'],json.loads(get(API+f"action=parse&prop=text&disabletoc=1&disableeditsection=1&oldid={r['revid']}"))['parse']['text']
def read(kind,title):
    t,x=page(kind,title);USED.append(t);return x
link=lambda t:'https://en.wikipedia.org/wiki/'+urllib.parse.quote(t.replace(' ','_'),safe="/:_(),'")
def links():
    return [link(t) for t in dict.fromkeys(USED)]
# ---------- saved readings: snap/<box>.json = {key: {day, v}}. A new reading is believed only if it fits the last one
HERE=os.path.dirname(os.path.abspath(__file__));SN={};DIRTY=set()
def box(name):
    if name not in SN:
        f=f'{HERE}/snap/{name}.json';SN[name]=json.load(open(f)) if os.path.exists(f) else {}
    return SN[name]
def saved(name,key,live,check):
    """live() read now and checked against the last good reading. No network: the saved reading, as long as it is not too old. check(old,new,years) returns the value to use or raises."""
    b=box(name);old=b.get(key);today=datetime.date.today()
    if OFF:
        if not old: raise Offline(f'{name} {key}')
        return old['v']
    if old and old['day']==str(today) and not os.environ.get('GL_FRESH'): return old['v']   # read today already
    age=(today-datetime.date.fromisoformat(old['day'])).days/365 if old else 0
    try: new=live()
    except Exception as e:
        if not old or age>.35: raise
        print(f'  {name} {key}: saved reading of {old["day"]} used ({repr(e)[:80]})',flush=True);return old['v']
    v,good=check(old['v'],new,age) if old else (new,new)
    if good is not None and (not old or good!=old['v'] or age>.1): b[key]=dict(day=str(today),v=good);DIRTY.add(name)
    return v
def store():
    os.makedirs(f'{HERE}/snap',exist_ok=True)
    for n in DIRTY:
        f=f'{HERE}/snap/{n}.json';json.dump(SN[n],open(f+'.new','w'),ensure_ascii=False,separators=(',',':'),sort_keys=True);os.replace(f+'.new',f)
    DIRTY.clear()

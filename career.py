"""Careers year by year, for the races: goals by season and by year for the national team, NBA points, NFL touchdowns and yards, tennis majors, knock-outs, and titles of clubs and nations by year."""
import re
import sources as S,wikitable as T
num=lambda s:int(re.sub(r'\D','',m[0])) if (m:=re.search(r'\d[\d,]*',re.sub(r'\[.*?\]','',s or ''))) else 0
flo=lambda s:float(m[0]) if (m:=re.search(r'\d*\.?\d+',(s or '').replace(',',''))) else 0
def end(s):
    """the year a season ends: 2003-04 -> 2004, 1999-2000 -> 2000, 1987 -> 1987"""
    m=re.match(r'\D{0,3}((?:18|19|20)\d\d)\s*(?:[–/-]\s*(\d{2,4}))?',s.strip())
    if not m: return None
    a=int(m[1]);b=m[2]
    return a if not b else int(b) if len(b)==4 else a//100*100+int(b)+(100 if int(b)<a%100 else 0)
def col(H,*rx):
    for r in rx:
        for i,h in enumerate(H):
            if re.search(r,h,re.I): return i
    return None
def soccer(page,what):
    """{year: goals}, only if the seasons add up to the career total written under the table. what: club or country"""
    best=None
    for t in T.tables(page):
        H=t['head'];g=col(H,r'^Total.*Goals$',r'^Goals$') if what=='country' else col(H,r'^Total.*Goals$');y=col(H,r'^Year',r'^Season');c=col(H,r'^(National )?Team',r'^Country') if what=='country' else col(H,r'^Club',r'^Team')
        if what=='country' and (col(H,r'^Season') is not None or col(H,r'^(National )?Team',r'^Country') is None) or what=='club' and col(H,r'^Season') is None: continue
        if g is None or y is None or c is None: continue
        o={};tot=None;sub=0
        for r in t['rows']:
            if re.search(r'career total|^total',r[c],re.I): tot=num(r[g]);continue
            if what=='country' and re.search(r'U-?\d\d|under|olympic|\bB\b|youth|Catalonia',r[c],re.I): continue
            e=end(r[y])
            if e is None: sub+=num(r[g]) if re.search('total',' '.join(r[:4]),re.I) else 0;continue
            o[e]=o.get(e,0)+num(r[g])
        n=sum(o.values())
        if len(o)>2 and (n==tot or what=='country' and n==sub or tot is None and sub==n) and (not best or n>sum(best.values())): best=o
    if not best: raise ValueError(f'no {what} table that adds up: {page}')
    return best
def nba(page):
    """{year: points}: games x points per game, so good to about one point in ten games. Checked against the career average"""
    for t in T.tables(page):
        H=t['head'];g,p,y=col(H,'^GP'),col(H,'^PPG'),col(H,'^(Year|Season)')
        if None in(g,p,y): continue
        o={};G=0;car=None
        for r in t['rows']:
            if re.search('career',r[y],re.I): car=car or (num(r[g]),flo(r[p]));continue
            e=end(r[y])
            if e is None or re.search('all-star|playoff',r[y],re.I): continue
            tm=r[1] if len(r)>1 else ''
            if e in o and re.search('total|\\dTM',tm,re.I): continue
            o[e]=o.get(e,0)+num(r[g])*flo(r[p]);G+=num(r[g])
        if len(o)<2 or not car: continue
        if car[0] and abs(G-car[0])>1: continue
        if car[1] and abs(sum(o.values())/max(1,G)-car[1])>.15: continue
        return {k:round(v) for k,v in o.items()}
    raise ValueError('no NBA season table that adds up: '+page)
def nfl(page,what):
    """what: ptd passing touchdowns, pyd passing yards, ryd rushing yards, cyd receiving yards"""
    G,C=dict(ptd=('Pass','TD'),pyd=('Pass','Yds'),ryd=('Rush','Yds'),cyd=('Rec','Yds'))[what]
    for t in T.tables(page):
        H=t['head'];y=col(H,'^Year','^Season');q=col(H,rf'^{G}\w*( / .*)? / {C}\b')
        if None in(y,q): continue
        o={};car=None
        for r in t['rows']:
            if re.search('career|total',r[y],re.I): car=car or num(r[q]);continue
            e=end(r[y])
            if e: o[e]=o.get(e,0)+num(r[q])
        if len(o)>1 and car and abs(sum(o.values())-car)<=1: return o
    raise ValueError('no NFL season table that adds up: '+page)
def boxing(page,what):
    """{year: wins or knock-outs} from the list of fights"""
    for t in T.tables(page):
        H=t['head'];r_,d,ty=col(H,'^Result'),col(H,'^Date'),col(H,'^(Type|Method)')
        if None in(r_,d) or len(t['rows'])<15: continue
        o={}
        for r in t['rows']:
            m=re.search(r'(18|19|20)\d\d',r[d])
            if not m: continue
            o.setdefault(int(m[0]),0)
            if r[r_].strip().lower().startswith('win') and (what=='w' or re.search(r'KO|RTD',r[ty]+r[r_])): o[int(m[0])]+=1
        if o: return o
    raise ValueError('no list of fights: '+page)
def majors(name,women):
    """{year: majors won}, from the list of every champion since 1877"""
    o={};seen=set()
    for t in T.tables("List of Grand Slam women's singles champions" if women else "List of Grand Slam men's singles champions"):
        if t['head'][:5]==['Year','Australian Open','French Open','Wimbledon','US Open'] and len(t['rows'])>100:
            for r in t['rows']:
                e=end(r[0])
                for i,c in enumerate(r[1:5]):
                    if re.sub(r'\s*\(.*|[†‡*]','',c).strip()==name and (i==0 or (e,i) not in seen): seen.add((e,i));o[e]=o.get(e,0)+1   # 1977 has two rows: two Australian Opens, but one of each other
    if not o: raise ValueError('no majors for '+name)
    return o

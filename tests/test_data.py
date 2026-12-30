"""python3 tests/test_data.py  -  builds every planned topic from the saved readings (no network, about 20 s) and looks for faults:
shape, text lengths, missing looks, repeats, the calendar rules, and spoken figures that are not on the screen."""
import collections,json,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sources as S;S.OFF='1'
import check,topics as Q,stories as Y,numcheck,players,us
P=Q.plan();bad=[];ids=[x['t'] for x in P];day=collections.defaultdict(list)
def fail(*a): bad.append(' '.join(map(str,a)))
for t,n in collections.Counter(ids).items():
    if n>1: fail('twice:',t)
for k in ids:
    if not re.fullmatch(r'[A-Za-z0-9_.:-]{1,80}',k): fail('id',k)
sets=collections.Counter((x['format'],frozenset(x['who']),x['t'].split(':')[1] if x['format'] in('goatrace','top','number') else '') for x in P if x['format']!='story')
for s,n in sets.items():
    if n>1 and s[0]!='top': fail('same people twice:',s)
words=0
for x in P:
    if x.get('d'): day[x['d']].append(x)
    try: f=Q.build(x['t'])
    except Exception as e: fail(x['t'],repr(e)[:120]);continue
    for e in check.film(f): fail(x['t'],e)
    if f['format']!=x['format']: fail(x['t'],'format')
    for b in f['beats']:   # what is said must be what is shown
        words+=1
        if b['kind']=='count':
            t,v=b['txt'],b['v'];m='h' if "'" in t else 'p' if '%' in t else 'i' if '"' in t else 'eur' if '€' in t else 'm' if t.endswith('M') else 'r' if re.search(r'\.\d\d$',t) else 'r1' if '.' in t else 'n'
            w=(Q.W.said(round(v)) if m=='eur' else Q.W.said(v,m)).lower().replace('-',' ')
            if w not in b['say'].lower().replace('-',' ') and f['format']!='story': fail(x['t'],'count not said:',b['say'],t)
for d in range(1,366):
    L=day[d];F=[x['format'] for x in L]
    if len(L) not in(3,4): fail('day',d,'has',len(L))
    if len(set(F))<len(F): fail('day',d,'format twice')
    a={w for x in L for w in x['who']};b={w for x in day[d+1] for w in x['who']}
    if d<365 and a&b: fail('day',d,'and next share',a&b)
n=sum(map(len,day.values()));usa=sum(x['sport']!='soccer' for L in day.values() for x in L)/n
if n<365*3.6: fail('only',n,'planned')
if len(P)-n<200: fail('only',len(P)-n,'reserves')
if not .2<usa<.3: fail('US share',usa)
if len(Y.B)<60 or not all(S.box('stories').get(k,{}).get('v') for k in Y.B): fail('stories')
for L_ in(players.P,us.P):
    for k in L_:
        l=Q.look(k)
        if len(l['n'])>14 or l['hair'] not in check.HAIR: fail('look',k)
print(f"{n} planned + {len(P)-n} reserves, US {usa:.0%}, {len(players.P)} footballers, {len(us.P)} US stars, {len(Q.K.C)} clubs, {len(Q.K.N)} countries, {len(Q.K.F)} franchises, {len(Y.B)} stories, {words} lines checked")
print('formats',dict(collections.Counter(x['format'] for x in P)));print(f'{len(bad)} faults');print('\n'.join(bad[:40]));sys.exit(bool(bad))

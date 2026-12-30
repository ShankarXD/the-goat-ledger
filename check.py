"""Is a film complete, short enough and true to the plan of CONTRACT.md? Returns a list of faults."""
import re
import words as W
KINDS=set('hook intro duel count rank race clue wait reveal scene verdict ask'.split());HAIR=set('crop side quiff curly curlymop afro dreads shoulder long70 ponytail bun mohawk bald receding slick wavy shaggy wedge braids'.split())
ACT=set('stand walk run kick header save jump celebrate kneel sit sad point lift carry hug shake juggle dribble dunk throw punch serve sign sleep'.split());PLACE=set('stadium training street dressing tunnel hospital home rain snow airport podium court ring gridiron'.split())
CT={'club','year','country','number','trophy','text'}
def film(f):
    e=[];A=e.append;who,cl=f.get('who',{}),f.get('clubs',{});has=lambda k:k in who or k in cl
    if len(f['hook'].split())>5 or len(f['hook'])>26: A('hook too long: '+f['hook'])
    if len(f['ask'])>30 or not f['ask'].endswith('?'): A('ask: '+f['ask'])
    if len(f['title'])>40: A('title too long: '+f['title'])
    for k,l in who.items():
        if not l.get('n') or len(l['n'])>14: A('name '+str(l.get('n')))
        if l['hair'] not in HAIR or not 0<=l['sk']<=5 or set(l['kit'])!=set('absk')|{'p'}: A('look '+k)
    for k,l in cl.items():
        if not l.get('n') or len(l['n'])>14 or 'kit' not in l: A('club '+k)
    B=f['beats']
    if B[0]['kind']!='hook' or B[-1]['kind']!='ask' or not B[-1]['text'].endswith('?'): A('first beat must be hook, last a question')
    if not (B[0].get('who') or B[0].get('clubs')): A('nobody in the hook')
    n=0
    for b in B:
        k=b['kind'];s=b.get('say','');c=W.count(s);n+=c
        if k not in KINDS: A('kind '+k)
        if c>(32 if k in('race','rank') else 26 if k=='duel' else 24): A(f'{k} says too much ({c}): '+s)
        if '{' in s or '  ' in s or re.search(r'\bNone\b(?! (has|came|of))',s) or re.search(r'\.\.|\?\?|\b(?!twenty)(\w+) \1\b(?!,)',s.replace('Boutros','')) and not re.search(r'that that|had had|very very',s): A('odd words: '+s)
        for x in ([b['who']] if isinstance(b.get('who'),str) else b.get('who') or [])+([b['club']] if b.get('club') else []):
            q=x if isinstance(x,str) else x['k']
            if not has(q): A('unknown '+str(q))
            if isinstance(x,dict) and x['act'] not in ACT: A('act '+x['act'])
        for x in b.get('clubs',[]): 
            if x not in cl: A('unknown club '+x)
        if 'label' in b and (len(b['label'])>22 or len(b.get('sub') or '')>24): A('label too long: '+b['label']+' / '+str(b.get('sub')))
        if k in('hook','ask') and len(b['text'])>30: A('text: '+b['text'])
        if k=='duel':
            if not(has(b['a']['k']) and has(b['b']['k'])) or b['win'] not in('a','b','tie'): A('duel')
        if k=='rank':
            if not 2<=len(b['rows'])<=6: A('rows %d'%len(b['rows']))
            for r in b['rows']:
                if not r.get('k') and not r.get('n') or r.get('k') and not has(r['k']) or len(r.get('n') or '')>14: A('row '+str(r))
        if k=='race':
            L=len(b['times'])
            if not 3<=L<=24 or any(len(v)!=L or any(b_<a_ for a_,b_ in zip(v,v[1:])) for v in b['series'].values()) or any(q not in who for q in b['series']): A('race')
        if k=='clue' and (b['type'] not in CT or len(b['text'])>22): A('clue '+b['text'])
        if k=='scene' and (b['place'] not in PLACE or len(b.get('text') or '')>26): A('scene '+str(b.get('text')))
        if k=='count' and not has(b['k']): A('count of nobody')
        if k in('verdict',) and b['win'] and not has(b['win']): A('verdict')
        if k=='verdict' and len(b['line'])>28: A('line '+b['line'])
        if k=='reveal' and not has(b['k']): A('reveal')
    if not 40<=n<=135: A(f'{n} words')
    c=f['caption']
    if len(c['tags'].split())!=5 or len(c['title'])>100 or not c['text']: A('caption '+c['tags'])
    if re.search(r'\b(tag a|share (this|it)|follow (us|me|for)|save this|like (this (video|reel|post)|if))\b',c['text'].lower()): A('bait in the caption')
    if not f.get('src') or any('None' in x for x in f['src']): A('no source')
    return e

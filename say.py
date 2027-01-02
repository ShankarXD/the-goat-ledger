"""python3 say.py <id>: out/<id>.json (beats with narration lines) -> spoken, timed on a musical grid, scored and mixed.
Writes back beat.t0/t1/hit/at, words, dur, sfx, bpm, pay (second of the payoff) and out/<id>.wav (final mix), out/<id>.voice.wav (dry voice).
hit = the moment the main number or name of a beat is said · at = moments of the rows (rank) or of 3-2-1 (wait)
Options: --keep (do not polish the lines)  --backup (no Gemini)  --fast (no Whisper)"""
import sys,json,re,time,unicodedata
import numpy as np,soundfile as sf
import speech,score,numcheck
SR=speech.SR
MIN=dict(hook=1.6,intro=1.2,duel=3.5,count=2,rank=4,race=8,clue=2,wait=2.5,reveal=2,scene=2,verdict=2.5,ask=1.8)
MAX=dict(hook=4.4,intro=4,duel=8.6,count=6.4,rank=11.5,race=17,clue=6,wait=3.6,reveal=5.4,scene=7.4,verdict=6.6,ask=4.2)
LEAD=dict(hook=.18,duel=.42,wait=.2,rank=.4,race=.3,reveal=0,verdict=.2,intro=.2)            # quiet before the voice
TAIL=dict(hook=.14,duel=.55,wait=.3,rank=.7,race=.3,reveal=1.1,verdict=1.3,ask=.5,count=.6,clue=.35)   # time to look after it
plain=lambda s:re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())

# ---------------------------------------------------------------- the lines
MOOD=dict(story='An intimate, warm storyteller: quiet and close at first, as if telling one friend a secret, then rising with the story to a proud, moved ending.',duel='A quick, playful sports storyteller with a grin, comparing two greats: teasing, tense, honestly amazed by the numbers.',
 guess='A sly, whispering tease that dares the listener to guess, leaning in closer with every clue, then bursting with joy at the name.',race='A live race caller: fast, alive, energy climbing the whole way to a breathless finish.',top='A thrilled sports storyteller counting up to the greatest one, more amazed with every step.')
def fam(J): K=[b['kind'] for b in J['beats']];return 'race' if 'race' in K else 'guess' if 'clue' in K or 'wait' in K else 'story' if K.count('scene')>=3 else 'top' if 'rank' in K else 'duel'
TAME=set('the a an and or but so then now yet still just even here there this that these those it its he she they them his her their him you your we us our i who what where when how why is are was were be been has have had does do did done will would can could as at by for from in into of off on onto out over up down to with after before through while until than not only one ones two all both look watch wait listen okay oh wow well yes hey right really very almost nearly already again back away come comes came go goes went get gets got take takes took make makes made say says said see saw think guess pick keep keeps kept give gives gave start starts started finish ends end ended wins win won lose loses lost leads led hits hit scores score scored more less big bigger huge tiny quiet wild crazy unreal incredible easy tough close closer faster slowly suddenly finally together alone later soon once more name moment story time tonight today'.split())
HARD=set('first last only ever never always every most best greatest record youngest oldest fastest history legend alltime champion because injured hurt died banned until except not no none nobody neither without less fewer more'.split())
def tokens(s): return [w.strip("'") for w in re.findall(r"[a-z0-9']+",re.sub(r"['’]s\b",'',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()))]
def names(s,known):
    """capitalised words in order; the first word of a sentence counts only if it is a known name"""
    o=[]
    for k in re.split(r'(?<=[.!?:])\s+',s):
        for i,w in enumerate(re.findall(r"[^\W\d_][\w'’\-]*",k)):
            z=plain(re.sub(r"['’]s$",'',w)).replace(' ','')
            if w[0].isupper() and w not in('I',"I'm","I'll","I've") and (i or z in known): o.append(z)
    return o
def sound(new,old,known):
    """why a polished line may not replace the original; '' = fine"""
    nums=lambda s:[round(x[0],3) for x in numcheck.read(speech.spell(s))];a,b=tokens(new),tokens(old)
    if not a: return 'empty'
    if len(new.split())>len(old.split())+2: return 'too long'
    if len(new.split())<max(1,.6*len(old.split())): return 'too short'
    if nums(new)!=nums(old): return 'numbers'
    if not numcheck.true(new,old): return 'figures'
    if names(new,known)!=names(old,known): return 'names' # same names in the same order: who has more cannot flip
    if re.search(r'\bfootball(?!er)',new,re.I) and not re.search(r'\bfootball(?!er)',old,re.I): return 'football'
    if re.search(r'[*_#\[\]{}<>]|\b(?:subscribe|follow|share|comment|like this)\b',new,re.I): return 'form'
    stem=lambda w:w[:5];neg=lambda t:sum(w in('not','no','never','nobody','none','without','neither') or w.endswith("n't") for w in t);fresh=[w for w in a if stem(w) not in {stem(x) for x in b}]
    if neg(a)!=neg(b) or any(w in HARD for w in fresh): return 'claim'
    if sum(w not in TAME for w in fresh)>max(1,len(b)//6): return 'new facts'
    return ''
def polish(J):
    L=[(i,b['say'].strip()) for i,b in enumerate(J['beats']) if b.get('say','').strip() and b['kind']!='wait'];known={w for c in(J.get('who',{}),J.get('clubs',{})) for q in c.values() for f in('n','full') for w in plain(q.get(f) or '').split() if len(w)>2}
    if not L or not speech.KEY: return 0
    p=f"""You polish the narration of a short American sports film, "{J['title']}". {MOOD[fam(J)]}
Make each line sound like a real person telling it out loud: contractions, rhythm, a small reaction where it fits, lines that flow into each other and start differently. Never an advert, never a news reader. If a line is already great, keep it.
Strict rules: at most the same number of words as the original plus 2. Keep every number, name, place and year exactly, in the same order. Add no fact, reason, opinion about character, superlative or number. Do not change who has more. American English; never use the word football, say soccer or leave it out. Plain words only, no emojis, no stage directions.

"""+'\n'.join(f"{k+1}. ({len(s.split())+2} words at most, {J['beats'][i]['kind']}) {s}" for k,(i,s) in enumerate(L))+f'\n\nAnswer only with JSON: {{"lines":["...", ...]}} with exactly {len(L)} lines.'
    def ok(r):
        x=r.get('lines') if isinstance(r,dict) else r
        if not isinstance(x,list) or len(x)!=len(L): return None
        x=[re.sub(r'\s+',' ',str(q).replace('—',', ').replace('–','-').replace('’',"'").replace('“','').replace('”','').replace('"','')).replace(' ,',',').strip() for q in x];bad=[sound(q,s,known) for q,(_,s) in zip(x,L)];return (x,bad) if sum(map(bool,bad))<=len(L)*.6 else None
    r=speech.ask(p,ok)
    if not r: return 0
    k=0
    for new,bad,(i,s) in zip(*r,L):
        if bad: print('  kept line',i+1,'('+bad+')')
        elif new!=s: J['beats'][i]['say0']=s;J['beats'][i]['say']=new;k+=1
    return k

# ---------------------------------------------------------------- acting and voices
CAST=dict(story=['Sulafat','Algieba','Achird'],duel=['Puck','Sadachbia','Fenrir'],guess=['Puck','Enceladus','Laomedeia'],race=['Fenrir','Puck','Sadachbia'],top=['Sadachbia','Puck','Laomedeia'])
BACK=dict(story=[[('af_heart',1.)],[('am_michael',.7),('am_fenrir',.3)],[('af_heart',.65),('af_bella',.35)]],duel=[[('am_fenrir',.6),('am_puck',.4)],[('am_puck',.7),('am_michael',.3)],[('af_heart',.6),('af_bella',.4)]],guess=[[('am_fenrir',.5),('am_michael',.5)],[('af_bella',.7),('af_heart',.3)]],race=[[('am_puck',.7),('am_fenrir',.3)],[('am_fenrir',1.)]],top=[[('am_puck',.5),('am_fenrir',.5)],[('af_heart',.6),('af_bella',.4)]])
def turns(J):
    """[{text,style,speed,beat}]: one piece per line, and one per number of a countdown"""
    B=J['beats'];f=fam(J);T=[];pay=payoff(B);n=max(1,pay)
    for i,b in enumerate(B):
        s=b.get('say','').strip();k=b['kind'];u=i/n
        if not s: continue
        if k=='wait' and all(speech.isnum(w) for w in s.split()): T+=[dict(text=re.sub(r'\W','',w).capitalize()+'.',style='hushed countdown, slow, holding the breath',speed=.95,beat=i) for w in s.split()];continue
        if k=='race' and len(re.findall(r'[.!?](?= )',s))>=1: # one piece per sentence, so the call can breathe over a long race
            z=re.split(r'(?<=[.!?])\s+',s);T+=[dict(text=q,style=('live race call, quick and bright','leaning in, speeding up','breathless, almost shouting, the finish is near')[min(2,3*j//len(z))]+'; like a real person, never an announcer',speed=1.1+.04*min(2,3*j//len(z)),beat=i) for j,q in enumerate(z)];continue
        st,sp={'hook':('grabbing the listener at once, bold, eyes wide',1.08) if f!='story' else ('close and quiet, like the start of a secret',.98),'duel':('playful, teasing, then amazed when the number lands' if u<.7 else 'tension rising, faster, this one decides it',1.08),'count':('building up, then stunned by the number',1.03),'rank':('climbing with every place, thrilled at number one',1.08),
         'race':('live race call, breathless, faster and louder to the end',1.14),'clue':('a teasing near-whisper, one eyebrow up' if u<.6 else 'whispering faster, almost giving it away',1.0),'wait':('whispered, holding the breath',.95),'reveal':('bursting out with joy, shouting the name',.95),'verdict':('a short held breath, then the big proud announcement',1.04),'ask':('warm, straight to the listener, truly curious',1.02),'intro':('proud introduction',1.05)}.get(k,('',1.03))
        if k=='scene': st,sp=(('soft and heavy, slower, it hurts to tell this' if score.SAD(b) else 'quiet wonder, painting the picture'),.98) if u<.45 or score.SAD(b) else ('hope growing, warmer and quicker',1.03) if u<.8 else ('full of emotion, chest out, almost cannot believe it',1.03)
        if i==pay and k in('scene','count'): st='the heart of the story: slow, moved, a smile breaking through'
        T.append(dict(text=s,style=st+'; like a real person telling a friend, never an announcer',speed=sp,beat=i))
    return T
def record(J,T):
    """-> per turn (samples, words), and which engine spoke"""
    f=fam(J);sd=J['seed'];mood=MOOD[f]+' American English. Natural breaths and short pauses, every word clear. Never an announcer, never an advert.';t0=time.time();c=None
    if speech.KEY and '--backup' not in sys.argv:
        try: c=speech.gemini(T,CAST[f][sd%3],mood)
        except Exception as e: print('  voice failed',speech.hide(repr(e)))
        if c: J['voiced']='gemini';print(f'  Gemini voice {CAST[f][sd%3]}, {time.time()-t0:.0f}s');return c
    try: c=speech.kokoro(T,BACK[f][sd%len(BACK[f])],'--fast' not in sys.argv and time.time()-START<200)
    except Exception as e: print('  backup voice failed',speech.hide(repr(e)))
    if c: J['voiced']='kokoro';print(f'  backup voice, {time.time()-t0:.0f}s');return c
    J['voiced']='none';print('  NO VOICE: music only, words timed by reading speed');o=[]
    for t in T: # the film still works silently, with captions
        w=t['text'].split();d=[.16+.045*len(q)+(.25 if q[-1] in '.!?,' else 0) for q in w];e=np.cumsum([0]+d);o.append((np.zeros(int(e[-1]*SR)),[(q,float(a),float(b-.03)) for q,a,b in zip(w,e,e[1:])]))
    return o

# ---------------------------------------------------------------- when things land
def payoff(B):
    """index of the beat the whole film is waiting for"""
    for k in('reveal','verdict','rank'):
        i=[j for j,b in enumerate(B) if b['kind']==k]
        if i: return i[-1]
    return max([j for j,b in enumerate(B) if b['kind']!='ask'] or [0])
def saidnum(W,v):
    """when a value is said in timed words (digits or words): start of the figure plus a touch, so the ear has it when the picture lands"""
    best=None
    for i in range(len(W)):
        for j in range(min(len(W),i+9),i,-1):
            r=numcheck.read(speech.spell(' '.join(w for w,_,_ in W[i:j])))
            if len(r)==1 and abs(r[0][0]-v)<=(1e-6 if 1800<=v<=2100 else .001*abs(v)+1e-6 if v<5000 else .02*v) and (speech.isnum(W[i][0]) or plain(W[i][0]) in('a','zero')) and speech.isnum(W[j-1][0]): best=(i,j);break
        if best: s,e=W[best[0]][1],W[best[1]-1][2];return s+min(.22,.3*(e-s))
    return None
def saidname(W,q):
    c=[w for w in plain(q.get('n') or '').split()+plain(q.get('full') or '').split()[::-1] if len(w)>2]
    return min((s for n in c for w,s,e in W if plain(w).replace(' ','').startswith(n)),default=None)
def landing(J,b,W):
    """seconds inside the spoken line at which the main thing is said, or None"""
    who={**J.get('who',{}),**J.get('clubs',{})};k=b['kind'];num=lambda x:None if x is None else saidnum(W,float(x));val=lambda d:next((h for h in(num(q) for q in [d.get('v')]+[x[0] for x in numcheck.read(str(d.get('txt') or ''))] if q is not None) if h is not None),None)
    if k=='duel': w=b['b' if b.get('win')=='b' else 'a'];o=b['a' if w is b['b'] else 'b'];x,y=val(w),val(o);b['_o']=y;return x if x is not None else y if y is not None else saidname(W,who.get(w.get('k'),{}))
    if k=='count': return val(b)
    if k=='reveal': return W[0][1]
    if k=='intro': return saidname(W,who.get(b.get('who') or b.get('club') or b.get('k'),{})) if not isinstance(b.get('who'),list) else W[0][1]
    if k=='verdict': return saidname(W,who.get(b.get('win'),{})) if b.get('win') else None
    if k=='rank': r=b['rows'][-1];h=saidname(W,who.get(r.get('k'),r));return h if h is not None else val(r)
    return None
def layout(J,T,C,speed,bpm,squeeze):
    """places every beat on the grid of the music; returns (length, beats with times)"""
    B=J['beats'];Q=60/bpm;U=Q*J['unit'];pay=payoff(B);t=0.;o=[]
    for i,b in enumerate(B):
        k=b['kind'];mine=[(c,x) for c,x in zip(C,T) if x['beat']==i];z=dict(t0=t,clips=[],hit=None,at=None,sp=speed);ld=LEAD.get(k,.15);tl=TAIL.get(k,.28)*squeeze
        if k=='wait':
            n=int(b.get('sec') or 3);L=max(MIN[k],round(n*1.0/U)*U);z['at']=[t+j*L/n+.05 for j in range(n)];need=L+.01 # one number per third of the scene, as the picture counts
            if len(mine)==n: z['clips']=[(a,c) for a,(c,_) in zip(z['at'],mine)]
            elif mine: z['clips']=[(t+ld,mine[0][0])];need=max(need,ld+len(mine[0][0][0])/SR/speed+.2)
        elif mine:
            c,_=mine[0];d=len(c[0])/SR;fs=z['sp']=min(1.15,max(speed,d/(MAX[k]-ld-tl*.6)));p=0;W=[] # an overlong line may be a little quicker than the rest
            for (a,w_),_ in mine: z['clips'].append((t+ld+p,(a,w_)));W+=[(w,p+s/fs,p+e/fs) for w,s,e in w_];p+=len(a)/SR/fs+.16
            d=p-.16;h=landing(J,b,W);G=Q if i==pay else Q/2 # numbers fall on the music
            if h is not None:
                first=max(ld,(1.3 if k=='duel' else .95 if k=='count' else 0)-h) if k!='reveal' else 0;x=np.ceil((t+first+h-.03)/G)*G;ld=x-t-h;z['hit']=x
            elif i==pay: z['hit']=x=np.ceil((t+ld-.05)/G)*G;ld=x-t
            z['clips']=[(t+ld+x-z['clips'][0][0],c) for x,c in z['clips']];need=ld+d+tl
            if k=='verdict' and z['hit']: need=max(need,z['hit']-t+1.5)
            if k=='rank':
                R_=b['rows'];who={**J.get('who',{}),**J.get('clubs',{})};a=[(lambda s:None if s is None else t+ld+s)(saidname(W,who.get(r.get('k'),r))) for r in R_];z0,z1=t+.45,z['hit'] or t+ld+.8*d
                z['at']=[x if x is not None and all(y is None or y<x for y in a[:j]) and x<=z1 else None for j,x in enumerate(a)];z['at'][-1]=z1
                for j,x in enumerate(z['at']): # rows that are not named come evenly between the named ones
                    if x is None: n1=next(q for q in range(j,len(R_)) if z['at'][q] is not None);p=z['at'][j-1] if j else z0-(z['at'][n1]-z0)/max(1,n1);z['at'][j]=max(z0,p+(z['at'][n1]-p)/(n1-j+1))
        else: need=0;z['hit']=np.ceil((t+.5)/Q)*Q if i==pay else None
        L=max(MIN[k],need);n=max(1,int(np.ceil((L-min(.18,tl*.5))/U-1e-6)));
        if n*U<MIN[k]-.05: n+=1
        z['n']=n;t+=n*U;z['t1']=t;o.append(z)
    return t,o
def shift(o,i,d):
    for j,z in enumerate(o):
        if j==i: z['t1']+=d
        if j>i: z.update(t0=z['t0']+d,t1=z['t1']+d,hit=z['hit'] and z['hit']+d,at=z['at'] and [x+d for x in z['at']],clips=[(x+d,c) for x,c in z['clips']])
def schedule(J,T,C):
    B=J['beats'];b0=J['bpm'];cand=[]
    for sq in(1.,.6,.3):
        for sp in(1.,1.05,1.1,1.15):
            for db_ in(0,3,-3,6,-6): D,o=layout(J,T,C,sp,b0+db_,sq);cand.append((max(0,D-59)*10+max(0,48-D)*.6+(sp-1)*14+(1-sq)*2+abs(db_)*.08,sp,b0+db_,D,o))
    _,sp,bpm,D,o=min(cand,key=lambda c:c[0]);U=60/bpm*J['unit'];pay=payoff(B)
    order=[pay]+[i for k in('duel','rank','count','race','reveal','verdict','scene','clue','ask','intro') for i,b in enumerate(B) if b['kind']==k and i!=pay];slack=0
    while D<46 and slack<4: # too short: give the pictures more time, the best places first
        grown=False
        for i in order:
            if D<46 and o[i]['t1']-o[i]['t0']+U<=MAX[B[i]['kind']]+((0,.35,.9)[slack] if slack<3 else 3 if B[i]['kind']=='race' else 1.3): shift(o,i,U);D+=U;grown=True
        slack+=not grown
    return sp,bpm,D,o
def stretch(x,sp):
    if sp<1.005: return x
    import subprocess;r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={sp:.4f}','-f','f32le','-'],input=x.astype(np.float32).tobytes(),stdout=subprocess.PIPE,check=True);return np.frombuffer(r.stdout,np.float32).astype(float)
def main(ID):
    f=f'out/{ID}';J=json.load(open(f+'.json'));B=J['beats'];J.setdefault('format',fam(J))
    for b in B: b['say']=re.sub(r'\s+',' ',str(b.get('say') or '')).strip();[b.pop(k,None) for k in('t0','t1','hit','at')]
    if '--keep' not in sys.argv and '--backup' not in sys.argv: print('  polished lines:',polish(J))
    J.update(score.plan(J));T=turns(J);C=record(J,T);sp,bpm,D,o=schedule(J,T,C);J['bpm']=bpm
    v=np.zeros(int((D+1)*SR));J['words']=[];P=None
    for b,z in zip(B,o):
        b['t0'],b['t1']=round(z['t0'],3),round(z['t1'],3)
        if z['hit'] is not None: b['hit']=round(float(z['hit']),3)
        if z['at']: b['at']=[round(float(x),3) for x in z['at']]
        if len(z['clips'])>1 and b['kind']!='wait': # spare time goes between the sentences
            c=z['clips'];r=max(0,z['t1']-(1.2 if b['kind']=='race' else .7)-c[-1][0]-len(c[-1][1][0])/SR/z['sp'])/(len(c)-1);z['clips']=[(a+r*j,x) for j,(a,x) in enumerate(c)]
        for a,(x,W) in z['clips']: f_=z['sp'];y=stretch(x,f_);i=int(a*SR);v[i:i+len(y)]+=y[:len(v)-i];J['words']+=[[w,round(a+s/f_,3),round(a+e/f_,3)] for w,s,e in W]
        b.pop('_o',None)
    p=B[payoff(B)];J['pay']=p.get('hit') or p['t0'];J['dur']=round(D,3);Q=60/bpm;J['breath']=round(min(Q*(2 if Q<.5 else 1),.95),3);J['sfx']=score.events(J)
    for a,b in zip(J['words'],J['words'][1:]): a[2]=round(max(a[1]+.04,min(a[2],b[1])),3)
    from scipy.signal import resample_poly
    v=resample_poly(v,2,1);y,r=score.mix(J,v if J['voiced']!='none' else None);assert np.isfinite(y).all()
    sf.write(f+'.wav',y,score.SR,subtype='PCM_16');open(f+'.mastered','w').write('1') if score.kit.ready() else None;sf.write(f+'.voice.wav',v*.9,score.SR,subtype='PCM_16');json.dump(J,open(f+'.json','w'),ensure_ascii=False)
    q=r.get('ratio') or [0];print(f"{ID}: {D:.1f}s, {J['style']} {bpm} bpm, voice {J['voiced']} x{sp}, payoff {J['pay']:.1f}s, {r['lufs']} LUFS, peak {r['tp']} dBTP, voice over bed {min(q)}..{max(q)} dB, {time.time()-START:.0f}s")
START=time.time()
if __name__=='__main__': main(next(a for a in sys.argv[1:] if a[0]!='-'))

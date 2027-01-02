"""Human speech with the exact time of every word.
voice(turns,mood) -> (engine, [(samples 24 kHz mono, [(word,start,end)..]) per turn])   turns: [{text,style}]
Order: Gemini voices (acted, needs GEMINI_API_KEY) -> Kokoro on this machine -> None. Never raises, never prints the key.
ask(prompt,ok) -> JSON answer of a language model that passes ok(), or None"""
import base64,difflib,io,json,os,re,time,unicodedata,urllib.error,urllib.request
import numpy as np,soundfile as sf
KEY=os.environ.get('GEMINI_API_KEY','').strip();G='https://generativelanguage.googleapis.com/v1beta';SR=24000
TTS=['gemini-3.8-flash-tts','gemini-3.1-flash-tts-preview','gemini-3.8-flash-lite-tts','gemini-2.5-pro-preview-tts','gemini-2.5-flash-preview-tts'];REST={};last=[0];W=[None]
hide=lambda s:re.sub(r'\s+',' ',(str(s).replace(KEY,'***') if KEY else str(s)))[:200]
norm=lambda w:re.sub(r"[^a-z0-9']",'',w.lower())
clean=lambda s:re.sub(r'\s+',' ',re.sub(r'<[^>]*>','',s)).strip()
def call(path,d=None,timeout=60):
    return json.load(urllib.request.urlopen(urllib.request.Request(G+path,json.dumps(d).encode() if d is not None else None,{'Content-Type':'application/json','x-goog-api-key':KEY}),timeout=timeout))
ML=[None]
def models():
    """names this key may use; [] when the list cannot be read"""
    if ML[0] is None:
        try: ML[0]=[m['name'][7:] for m in call('/models?pageSize=300',timeout=25)['models']]
        except Exception as e: print('  no model list',hide(repr(e)),flush=True);ML[0]=[]
    return ML[0]

# ---------------------------------------------------------------- text model
def loads(t):
    t=re.sub(r'^```\w*|```$','',t.strip()).strip()
    try: return json.loads(t)
    except ValueError: i=min(t.find(c) for c in '{[' if c in t);return json.loads(t[i:max(t.rfind('}'),t.rfind(']'))+1],strict=False)
PAUSE={};PLAIN=set()   # model: rests until then; models that do not take a schema
def ask(prompt,ok,budget=65,temp=.9,schema=None,patient=0,small=False,best=False):
    """patient: so many seconds only the two best models are asked, again and again, because they write much better; after that the small ones may help. small: the other way round, saves the few questions a day the best ones answer"""
    if not KEY: return None
    t0=time.time();end=t0+budget;z=sorted([m for m in models() if re.fullmatch(r'gemini-\d+(\.\d+)?-flash(-lite)?',m)],key=lambda m:-float(re.search(r'\d+(\.\d+)?',m)[0]))
    full=[m for m in z if 'lite' not in m];lite=[m for m in z if 'lite' in m];every=(lite[:2]+full[:3] if small else full[:2]+lite[:2]+full[2:3]) or ['gemini-flash-latest','gemini-2.5-flash'];empty=0
    wide=[m for m in('gemini-4-helium','gemma-4-31b-it','gemma-4-26b-a4b-it') if m in models()]   # write well and have far more free questions
    every=(wide[1:2]+wide[:1]+every) if small else every[:2]+wide+every[2:]
    if best: every=(full[:3]+wide) or every;patient=min(patient,100);budget=max(budget,420);end=t0+budget   # rather no answer than one from a small model
    while True:
        early=patient and time.time()-t0<patient and any(PAUSE.get(m,0)<t0+patient for m in full[:3]);L=full[:3] if early else every
        for m in L:
            left=end-time.time()
            if left<8: return None
            if PAUSE.get(m,0)>time.time(): continue
            g=dict(temperature=temp,responseMimeType='application/json',maxOutputTokens=16000 if patient else 8000)
            if 'helium' not in m and float(re.search(r'\d+(\.\d+)?',m)[0] if re.search(r'\d',m) else 3)>=3: g['thinkingConfig']=dict(thinkingLevel='low')   # without this the big ones think for longer than we can wait
            if schema and (m,id(schema)) not in PLAIN: g['responseJsonSchema']=schema
            if 'gemma' in m: g=dict(temperature=temp,maxOutputTokens=16000)
            try:
                r=call(f'/models/{m}:generateContent',dict(contents=[dict(parts=[dict(text=prompt+('\n\nAnswer only with one JSON object'+(' that follows this schema: '+json.dumps(schema) if schema else '')+'.' if 'gemma' in m else ''))])],generationConfig=g),min(150 if patient or 'gemma' in m else 45,left))
                a=ok(loads(''.join(q.get('text','') for q in r['candidates'][0]['content']['parts'] if not q.get('thought'))))
                if a is not None: print(f'  text by {m}, {time.time()-t0:.0f}s',flush=True);return a
                print('  text',m,'not usable',flush=True);PAUSE[m]=time.time()+3;empty+=1
            except urllib.error.HTTPError as e:
                b=e.read().decode('utf8','replace');q=re.search(r'"quotaId":\s*"([^"]+)"',b);w=re.search(r'"retryDelay":\s*"(\d+)',b);n=int(w[1]) if w else 25
                if e.code==400 and 'responseJsonSchema' in g: PLAIN.add((m,id(schema)));print('  text',m,'takes no schema:',hide(re.sub(r'\s+',' ',b)),flush=True);continue
                PAUSE[m]=time.time()+(9e9 if e.code in(400,403,404) or q and 'PerDay' in q[1] else min(n+1,70) if e.code==429 else 12);print('  text',m,e.code,q[1] if q else '',f'{n}s' if w else '',flush=True)
            except Exception as e: PAUSE[m]=time.time()+3;empty+=1;print('  text',m,hide(repr(e)),flush=True)
        if not patient or empty>5 or all(PAUSE.get(m,0)>end for m in every): return None
        time.sleep(max(1,min(8,min(PAUSE.get(m,0) for m in every)-time.time())))

# ---------------------------------------------------------------- numbers in words (so that every voice says them right)
N1='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split();N10='twenty thirty forty fifty sixty seventy eighty ninety'.split()
def words(n):
    n=int(n)
    if n<20: return N1[n]
    if n<100: return N10[n//10-2]+(' '+N1[n%10] if n%10 else '')
    if n<1000: return N1[n//100]+' hundred'+(' '+words(n%100) if n%100 else '')
    for v,w in((10**9,'billion'),(10**6,'million'),(1000,'thousand')):
        if n>=v: return words(n//v)+' '+w+(' '+words(n%v) if n%v else '')
def year(n): a,b=divmod(int(n),100);return words(n) if 2000<=int(n)<2010 else words(a)+(' hundred' if not b else ' oh '+N1[b] if b<10 else ' '+words(b))
def spell(s):
    """'In 1950,' -> 'In nineteen fifty,'   '3-2' -> 'three to two'"""
    s=re.sub(r'(?<=\d),(?=\d{3})','',s);s=re.sub(r'\b((?:19|20)\d\d)[-–](\d\d)\b',lambda m:year(m[1])+' '+(words(m[2]) if int(m[2])>9 else 'oh '+words(m[2])),s)
    s=re.sub(r'(?<=\d)\s*[-–]\s*(?=\d)',' to ',s);s=re.sub(r'\$(\d+(?:\.\d+)?)((?: (?:million|billion|thousand))?)',r'\1\2 dollars',s);s=re.sub(r'(?<=\d)%',' percent',s)
    s=re.sub(r"\b((?:18|19|20)\d)0s\b",lambda m:re.sub(r'y$','ies',year(m[1]+'0')),s);s=re.sub(r'\b(\d+)(st|nd|rd|th)\b',lambda m:ordinal(int(m[1])),s)
    s=re.sub(r'\b(\d+)\.(\d+)',lambda m:words(m[1])+' point '+' '.join(N1[int(c)] for c in m[2]),s);s=re.sub(r'\b(1[89]\d\d|20\d\d)\b(?! (?:goals|games|points|yards|titles|wins|home))',lambda m:year(m[1]),s)
    return re.sub(r'\d+',lambda m:words(m[0]),s)
def ordinal(n):
    a=words(n).split();a[-1]={'one':'first','two':'second','three':'third','five':'fifth','eight':'eighth','nine':'ninth','twelve':'twelfth'}.get(a[-1],re.sub('y$','ie',a[-1])+'th');return ' '.join(a)

# ---------------------------------------------------------------- when is each word said
def listen(x):
    """word times, measured with Whisper; None when the model cannot be loaded"""
    if W[0] is False: return None
    try:
        from faster_whisper import WhisperModel
        from scipy.signal import resample_poly
        W[0]=W[0] or WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=os.cpu_count() or 2)
        s,_=W[0].transcribe(resample_poly(x,2,3).astype(np.float32),word_timestamps=True,beam_size=3,condition_on_previous_text=False,vad_filter=False);return [(w.word.strip(),w.start,w.end) for q in s for w in q.words]
    except Exception as e: print('  no Whisper, word times from the sound itself:',type(e).__name__,flush=True);W[0]=False;return None
NW=set(N1+N10+'hundred thousand million billion trillion'.split())
def isnum(w): p=[q for q in re.split(r'[^a-z0-9]+',w.lower()) if q];return bool(p) and all(q in NW or q[0].isdigit() for q in p)
def groups(L):
    """[(text, first, last)]: a figure is one item whether it is said in words or written in digits"""
    o=[];i=0
    while i<len(L):
        j=i+1
        if isnum(L[i][1]) or norm(L[i][1])=='a' and j<len(L) and norm(L[j][1]) in('hundred','thousand','million','billion') and L[j][0]==L[i][0]:
            while j<len(L) and L[j][0]==L[i][0] and not re.search(r'[.,!?;:]$',L[j-1][1]):
                if isnum(L[j][1]): j+=1
                elif norm(L[j][1])=='and' and norm(L[j-1][1]) in('hundred','thousand') and j+1<len(L) and isnum(L[j+1][1]): j+=2
                else: break
            o.append(('#',i,j))
        else: o.append((norm(L[i][1]),i,j))
        i=j
    return o
def level(x,w=.02): k=int(w*SR);return np.sqrt(np.convolve(x*x,np.ones(k)/k,'same'))
def guess(x,tok,ends=()):
    """word times without a speech model: words share the time in which there is sound, and the real pauses are matched to the punctuation"""
    e=level(x)[::120];dt=120/SR;on=e>max(.004,e.max()*.045);idx=np.where(on)[0]
    if not len(idx): return [(0,.05)]*len(tok)
    a,b=idx[0],idx[-1]+1;g=[];i=a
    while i<b:
        j=i
        while j<b and not on[j]: j+=1
        if j-i>=12: g.append((i,j))
        i=max(j,i+1)
    wt=np.array([len(re.sub(r"[^a-z]",'',spell(t).lower()))+1.4 for t in tok]);cw=np.concatenate([[0],np.cumsum(wt)]);act=np.concatenate([[0],np.cumsum(on[a:b])]);at=lambda u:a+np.searchsorted(act,u*act[-1])
    stops=[k+1 for k,t in enumerate(tok[:-1]) if k+1 in ends or re.search(r'[.,!?;:]["\']?$',t)];anchors=[(0,a,a)]
    if stops and g: # best order-keeping match of pauses to punctuation: near where it is expected, long pauses first
        ex=[at(cw[k]/cw[-1]) for k in stops];n,m=len(stops),len(g);C=np.zeros((n+1,m+1));P={}
        for p in range(1,n+1):
            for q in range(0,m+1):
                o=[(C[p-1,q]+(1.2 if stops[p-1] in ends else .3),(p-1,q,0))]+([(C[p,q-1],(p,q-1,0)),(C[p-1,q-1]+abs((g[q-1][0]+g[q-1][1])/2-ex[p-1])*dt-min(.5,(g[q-1][1]-g[q-1][0])*dt)*(1.8 if stops[p-1] in ends else 1),(p-1,q-1,1))] if q else []);C[p,q],P[p,q]=min(o)
        p,q=n,m;hit=[]
        while p: x_,y_,z=P[p,q];hit+=[(stops[p-1],*g[q-1])] if z else [];p,q=x_,y_
        anchors+=hit[::-1]
    anchors.append((len(tok),b,b));o=[]
    for (k0,_,s),(k1,f,_) in zip(anchors,anchors[1:]):
        for k in range(k0,k1): u,v=[(cw[z]-cw[k0])/(cw[k1]-cw[k0]) for z in(k,k+1)];o.append((float(s+(f-s)*u)*dt,float(s+(f-s)*v)*dt))
    return o
def align(turns,x):
    """[[(word,start,end)..] per turn], share of words that were understood (None: nobody could listen)"""
    T=[(i,w) for i,t in enumerate(turns) for w in clean(t['text']).split()];rough=guess(x,[w for _,w in T],{k+1 for k in range(len(T)-1) if T[k][0]!=T[k+1][0]});heard=listen(x);t=[None]*len(T);ok=0
    if heard:
        A=groups(T);H=groups([(0,h[0]) for h in heard])
        for q in difflib.SequenceMatcher(None,[a[0] for a in A],[h[0] for h in H],autojunk=False).get_matching_blocks():
            for k in range(q.size):
                _,i,j=A[q.a+k];_,c,d=H[q.b+k];s,e=heard[c][1],heard[d-1][2];ok+=j-i
                for z in range(i,j): t[z]=(s+(e-s)*(z-i)/(j-i),s+(e-s)*(z-i+1)/(j-i))
    i=0
    while i<len(t): # words heard differently share the gap they sit in, in the proportions of the rough guess
        if t[i] is None:
            j=i
            while j<len(t) and t[j] is None: j+=1
            s=t[i-1][1] if i else min(rough[0][0],t[j][0] if j<len(t) else 9e9);e=t[j][0] if j<len(t) else max(rough[-1][1],s+.05);p,q=rough[i][0],rough[j-1][1];f=lambda v:s+(e-s)*(v-p)/max(.01,q-p)
            for k in range(i,j): t[k]=(f(rough[k][0]),f(rough[k][1]))
            i=j
        else: i+=1
    out=[[] for _ in turns]
    for (i,w),(s,e) in zip(T,t): out[i].append((w,float(s),float(max(e,s+.05))))
    return out,ok/max(1,len(T)) if heard else None
def cut(x,W_):
    """one take -> one clip per turn, cut at the quietest moment between two turns"""
    e=level(x,.03);n=len(x);B=[0]
    for p,q in zip(W_,W_[1:]):
        a=int(max(p[-1][1]+.05,p[-1][2]-.12)*SR);b=max(a+240,int((q[0][1]+.1)*SR));B.append(min(n-1,a+int(np.argmin(e[a:b])) if a<n-1 else n-1))
    B.append(n);o=[]
    for (a,b),w in zip(zip(B,B[1:]),W_): o.append(trim(x[a:b],[(z,s-a/SR,t-a/SR) for z,s,t in w]))
    return o
def trim(q,w):
    q=np.asarray(q,float);e=level(q);l=np.where(e>max(.004,e.max()*.03))[0]
    a,b=(max(0,l[0]-600),min(len(q),l[-1]+1800)) if len(l) else (0,len(q));q=q[a:b].copy();f=min(240,len(q)//4);q[:f]*=np.linspace(0,1,f);q[-f:]*=np.linspace(1,0,f);d=len(q)/SR
    return q,[(z,float(np.clip(s-a/SR,0,d-.03)),float(np.clip(t-a/SR,.03,d))) for z,s,t in w]

# ---------------------------------------------------------------- voices
def request(m,turns,name,direction,timeout):
    if m.startswith('gemini-2.5') or '-3.1-' in m:   # 3.1 takes its directions as text only
        r=call(f'/models/{m}:generateContent',dict(contents=[dict(parts=[dict(text=direction+'\n\n'+'\n'.join(t['text'] for t in turns))])],generationConfig=dict(responseModalities=['AUDIO'],speechConfig=dict(voiceConfig=dict(prebuiltVoiceConfig=dict(voiceName=name))))),timeout)
        b=base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data'])
    else:
        c=[dict(type='text',text=t['text'],annotations=[dict(type='speech_metadata',style=t['style'])]) for t in turns]
        r=call('/interactions',dict(model=m,input=[dict(type='user_input',content=c)],response_format=dict(type='audio'),generation_config=dict(speech_config=[dict(voice=name)])),timeout)
        b=b''.join(base64.b64decode(x['data']) for x in [x for s in r['steps'] if s.get('type')=='model_output' for x in s['content'] if x.get('type')=='audio'][-1:])
    x,s=sf.read(io.BytesIO(b),dtype='float32') if b[:4]==b'RIFF' else (np.frombuffer(b[:len(b)//2*2],'<i2').astype(np.float32)/32768,SR)
    if x.ndim>1: x=x.mean(1)
    if s!=SR:
        from scipy.signal import resample_poly;from math import gcd
        g=gcd(s,SR);x=resample_poly(x,SR//g,s//g)
    return x
def gemini(turns,name,direction,budget=170,need=.8):
    if not KEY: return None
    end=time.time()+budget;have=models();M=[m for m in TTS if not have or m in have]+[m for m in have if 'tts' in m and m not in TTS];nw=sum(len(t['text'].split()) for t in turns);best=(0,None);tries=0
    for go in range(2):
        for m in M:
            if REST.get(m,0)>time.time(): continue
            w=max(0,21-(time.time()-last[0]))
            if time.time()+w+20>end: break
            time.sleep(w);last[0]=time.time()
            try: x=request(m,turns,name,direction,min(90,end-time.time()))
            except urllib.error.HTTPError as e:
                try: b=e.read().decode('utf8','replace')
                except Exception: b=''
                print('  voice',m,e.code,hide(b),flush=True);REST[m]=time.time()+(9e9 if e.code in(400,403,404) else 60);continue
            except Exception as e: print('  voice',m,hide(repr(e)),flush=True);REST[m]=time.time()+60;continue
            if len(x)<SR*.12*nw or len(x)>SR*1.3*nw+SR*3 or np.abs(x).max()<.01: print('  voice',m,f'unusable, {len(x)/SR:.1f}s',flush=True);continue
            x=x/np.abs(x).max()*.85;w,ok=align(turns,x);print('  voice',m,f'{len(x)/SR:.1f}s, words matched',f'{ok:.0%}' if ok is not None else 'unknown',flush=True)
            if ok is None or ok>=need: return cut(x,w)
            tries+=1;best=max(best,(ok,(x,w)),key=lambda q:q[0])
            if tries>=3: return cut(*best[1]) if best[0]>=need-.12 else None # the free voices are few a day: never burn them on one reel
        if go or time.time()+45>end or all(REST.get(m,0)>1e11 for m in M): break
        time.sleep(25)
    return cut(*best[1]) if best[1] and best[0]>=need-.12 else None
# how names are said on American television (the backup voice reads them letter by letter otherwise); keys without accents
LEX=dict(x.strip().split('=') for x in '''Pele=pˈɛleɪ|Lionel=lˌiːoʊnˈɛl|Ronaldo=ɹoʊnˈɑːldoʊ|Johan=jˈoʊhɑːn|Zinedine=zˈiːnədiːn|Zidane=zᵻdˈɑːn|Ronaldinho=ɹˌoʊnɑːldˈiːnjoʊ|Franz=fɹˈɑːnts|Ferenc=fˈɛɹɛnts|Puskas=pˈʊʃkɑːʃ|Di Stefano=diː stˈɛfənoʊ|Gerd=ɡˈɛɹt|Garrincha=ɡɐɹˈɪntʃə|Baggio=bˈɑːdʒoʊ|Lothar=lˈoʊtɑːɹ|Matthaus=mɐtˈeɪəs|Gullit=ɡˈuːlɪt|Romario=ɹoʊmˈɑːɹioʊ|Rivaldo=ɹᵻvˈɑːldoʊ
Thierry Henry=tiˈɛɹi ɑːnɹˈiː|Cantona=kˌæntənˈɑː|Andriy=ɑːndɹˈiː|Raul=ɹɑːˈuːl|Luis=luːˈiːs|Beckham=bˈɛkəm|Xavi=tʃˈɑːvi|Andres=ɑːndɹˈeɪs|Iniesta=ˌɪniˈɛstə|Zlatan=zlˈɑːtɑːn|Ibrahimovic=ˌɪbɹəhˈiːmoʊvɪtʃ|Lewandowski=lˌɛvəndˈɔfski|Suarez=swˈɑːɹɛz|Kylian=kˈɪliən|Mbappe=əmbɑːpˈeɪ|Modric=mˈoʊdɹɪtʃ|Salah=sˈɑːlɑː|Karim=kɐɹˈiːm|Didier=dˌɪdiˈeɪ|Drogba=dɹˈɔɡbɑː|Eto'o=ɛtˈoʊoʊ|Weah=wˈeɪə|Arjen=ˈɑːɹjən|Lineker=lˈɪnəkɚ|Klose=klˈoʊzə
Jurgen=jˈʊɹɡən|Aguero=ɐɡwˈɛɹoʊ|David Villa=dˈeɪvɪd vˈiːjə|Pirlo=pˈɪɹloʊ|Sergio=sˈɛɹhioʊ|Lamine=lɐmˈiːn|Yamal=jɐmˈɑːl|Vinicius=vɪnˈiːsiəs|Bukayo=buːkˈaɪoʊ|Wirtz=vˈɪɹts|Ousmane=uːsmˈɑːn|Dembele=dˌɛmbəlˈeɪ|Raphinha=ɹəfˈiːnjə|Lautaro=laʊtˈɑːɹoʊ|Martinez=mɑːɹtˈiːnɛz|Julian Alvarez=huːliˈɑːn ˈɑːlvɚɹˌɛz|Alvarez=ˈɑːlvɚɹˌɛz|Pulisic=pʊlˈɪsɪk|Sadio=sˈɑːdioʊ|Mane=mɑːnˈeɪ|Antoine=ɑːntwˈɑːn|N'Golo=ɛnɡˈoʊloʊ|Kante=kɑːntˈeɪ|Angel Di Maria=ˈɑːnhɛl diː mɐɹˈiːə|Di Maria=diː mɐɹˈiːə
Marcelo=mɑːɹsˈɛloʊ|Radamel=ɹˈɑːdəmɛl|James Rodriguez=hˈɑːmɛs ɹədɹˈiːɡɛz|Nistelrooy=nˈɪstəlɹˌɔɪ|Sneijder=snˈaɪdɚ|Buffon=buːfˈɑːn|Iker=ˈiːkɚ|Casillas=kɐsˈiːjəs|Petr=pˈɛtɚ|Carles=kˈɑːɹlɛs|Puyol=puːjˈoʊl|Busquets=buːskˈɛts|Schweinsteiger=ʃvˈaɪnʃtˌaɪɡɚ|Nedved=nˈɛdvɛd|Stoichkov=stˈɔɪtʃkˌɑːv|Romelu=ɹˈoʊməluː|Aubameyang=ˌoʊbəmˈeɪæŋ|Achraf=ˈɑːʃɹɑːf|Hakimi=hɑːkˈiːmi|Sanchez=sˈæntʃɛz|Inzaghi=ɪnzˈɑːɡi|Fontaine=fɑːntˈɛn
Kocsis=kˈoʊtʃɪʃ|Sandor=ʃˈɑːndɔːɹ|Gyokeres=jˈoʊkɚɹˌɛs|Keylor=kˈeɪlɔːɹ|Okocha=oʊkˈoʊtʃə|Baresi=bɐɹˈeɪzi|Jairzinho=ʒaɪɹzˈiːnjoʊ|Bebeto=bɛbˈeɪtoʊ|Kempes=kˈɛmpɛs|Valverde=vælvˈɛɹdeɪ|Putellas=puːtˈɛjəs|Aitana=aɪtˈɑːnə|Wambach=wˈɑːmbæk|Hegerberg=hˈɛɡɚbˌɛɹɡ|Birgit=bˈɪɹɡɪt|Homare=hoʊmˈɑːɹeɪ|Formiga=fɔːɹmˈiːɡə|Ballon=bəlˈɑːn|Santos=sˈæntoʊs|Barca=bˈɑːɹsə|Bayern=bˈaɪɚn|Benfica=bɛnfˈiːkə|Ajax=ˈaɪæks|Sevilla=sɐvˈiːjə|Leicester=lˈɛstɚ|Celtic=sˈɛltɪk|Napoli=nˈɑːpəli
LeBron=ləbɹˈɑːn|Stephen Curry=stˈɛfən kˈɜːɹi|Kobe=kˈoʊbi|Shaquille=ʃɐkˈiːl|Abdul-Jabbar=ɐbdˈuːldʒɐbˈɑːɹ|Durant=dɚɹˈænt|Nikola=nˈɪkələ|Jokic=jˈoʊkɪtʃ|Giannis=jˈɑːnɪs|Antetokounmpo=ˌɑːntətəkˈuːnpoʊ|Doncic=dˈɑːntʃɪtʃ|Olajuwon=oʊlˈaɪʒuːwɑːn|Shai=ʃˈeɪ|A'ja=ˈeɪʒə|Mahomes=mɐhˈoʊmz|Kelce=kˈɛlsi|Gronkowski=ɡɹɑːŋkˈaʊski|Eli=ˈiːlaɪ|Deion=dˈiːɑːn|Nadal=nɐdˈɑːl|Djokovic=dʒˈoʊkəvɪtʃ|Agassi=ˈæɡəsi|Navratilova=nˌævɹətɪlˈoʊvə|McEnroe=mˈækənɹoʊ|Seles=sˈɛləs|Alcaraz=ˈɑːlkəɹɑːz|Jannik=jˈænɪk|Naomi=naɪˈoʊmi|Osaka=oʊsˈɑːkə|Swiatek=ʃviˈɑːntɛk
Ali=ɑːlˈiː|Pacquiao=pˈækiaʊ|Marciano=mɑːɹsiˈɑːnoʊ|Canelo=kɐnˈɛloʊ|Oleksandr=ˌoʊləksˈɑːndɚ|Usyk=ˈuːsɪk|Gennady=ɡɛnˈɑːdi|Golovkin=ɡəlˈɔːfkɪn'''.replace('\n','|').split('|'))
bare=lambda s:unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
def phones(K,s):
    p=K.tokenizer.phonemize(s,'en-us')
    for k,v in sorted(LEX.items(),key=lambda q:-len(q[0])):
        m=re.search(r'(?<!\w)'+re.escape(k)+r"(?![\w-])",bare(s),re.I)
        if m and len(bare(s))==len(s): q=K.tokenizer.phonemize(s[m.start():m.end()],'en-us').strip();p=re.sub(r'(?<![^\s,.!?;:—"“])'+re.escape(q)+r'(?=(?:s|z|ɪz|ᵻz)?(?:[\s,.!?;:—"”]|$))',lambda _:v,p)
    return p
def kokoro(turns,name,fine=True):
    """turns may carry speed. fine: ask Whisper for the word times"""
    here=os.path.dirname(os.path.abspath(__file__));f=[os.path.join(here,x) for x in('kokoro-v1.0.int8.onnx','voices-v1.0.bin')]
    if not all(map(os.path.exists,f)): print('  no backup voice files (fetch.sh)');return None
    from kokoro_onnx import Kokoro
    K=Kokoro(*f);v=sum(K.get_voice_style(n)*g for n,g in name) if isinstance(name,list) else name;o=[]
    for t in turns:
        a,_=K.create(phones(K,spell(t['text']).replace('GOAT','goat').replace('’',"'")),voice=v,speed=t.get('speed',1.05),is_phonemes=True);a=a/max(.01,np.abs(a).max())*.85;o.append(trim(a,[(w,s,e) for w,(s,e) in zip(clean(t['text']).split(),guess(a,clean(t['text']).split()))]))
    if fine: # one pass over the joined lines is quicker than one per line
        gap=np.zeros(int(.35*SR));x=np.concatenate([q for c,_ in o for q in(c,gap)]);w,ok=align(turns,x)
        if ok and ok>.75:
            p=0
            for i,(c,_) in enumerate(o): d=len(c)/SR;o[i]=(c,[(z,float(np.clip(s-p,0,d-.03)),float(np.clip(e-p,.03,d))) for z,s,e in w[i]]);p+=d+.35
    return o

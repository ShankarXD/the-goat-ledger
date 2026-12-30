"""True stories. The texts are in stories/*.txt (one story per block, see parse). Every story names its source page and the facts that carry it;
`python3 stories.py check` reads those pages and only a story whose facts are all found there may be used (snap/stories.json)."""
import glob,json,os,re,sys
import sources as S
from players import P,KIT,kit,clean,flat
import clubs as K
HERE=os.path.dirname(os.path.abspath(__file__));KIDS='*'
from extras import X,T
from us import K as UK
MORE=dict(gk='#1f7a5a #17181c #17181c #1f7a5a plain',gr='#1f4fa3 #ffffff #1f4fa3 #1f4fa3 plain',cz='#c4152a #ffffff #ffffff #1f3a8f plain',us='#f4f4f0 #1c2c5e #1c2c5e #f4f4f0 pin',cn='#c4152a #f5d21f #c4152a #c4152a plain',dick='#17181c #ffffff #1c2c5e #17181c stripes',lautern='#b5121b #ffffff #b5121b #b5121b plain',union='#c4152a #f5d21f #ffffff #c4152a plain',cle='#6a1f33 #f5b921 #6a1f33 #f5b921 plain',atl='#17181c #c4152a #17181c #17181c plain',colts='#1f4fa3 #ffffff #ffffff #1f4fa3 plain',lal='#5a2d82 #f5b921 #5a2d82 #f5b921 plain',ne='#1c2c5e #c4152a #c8ccd0 #1c2c5e plain',gsw='#1f4f9f #f5b921 #1f4f9f #f5b921 plain',chi='#b81f30 #17181c #b81f30 #17181c plain')
MORE['is']='#1f4fa3 #c4152a #1f4fa3 #1f4fa3 plain'
def shirt(c):
    if c in MORE: return kit(MORE[c])
    if c in KIT: return kit(KIT[c])
    if c in K.C: return kit(K.C[c][4])
    if c in K.F: return kit(K.F[c][5])
    if c in T: return kit(T[c])
    if c in UK: return kit(UK[c])
    raise KeyError('no shirt '+c)
SK=dict(br=4,cm=5,sn=5,dz=2,co=3,sanant=4,heat=4,lal=4,gsw=4,knicks=4,cle=4,atl=4,raiders=4,colts=3,ne=4,jets=3,ste=4,gia=4,chi=4,mancity=2)
def extra(k,sport):
    """people without a name: rv_ rival, mt_ teammate, gk_ keeper, each with the shirt of a country or club; a w at the end means women"""
    base=dict(sport=sport,build='lean',role='f',f='m',hc='black',beard='',no='')
    if k=='coach': return dict(n='COACH',full='The coach',kit=kit('#1c2c5e #ffffff #17181c #17181c plain'),sk=1,hair='receding',**{**base,'hc':'grey'})
    if k=='fan': return dict(n='FAN',full='A fan',kit=kit('#b5202c #ffffff #1c2c5e #ffffff hoops'),sk=1,hair='shaggy',**{**base,'hc':'brown'})
    t,c=k.split('_',1);w=c.endswith('w') and c[:-1] in {**KIT,**MORE} and c not in {**KIT,**MORE};c=c[:-1] if w else c;kt=kit(MORE['gk']) if t=='gk' else shirt(c);z=sum(map(ord,k))
    return dict(n={'rv':'RIVAL','mt':'TEAMMATE','gk':'KEEPER'}[t],full='',kit=kt,sk=SK.get(c,1),hair='ponytail' if w else ['crop','side','crop','curly'][z%4],**{**base,'no':'1' if t=='gk' else str(2+z%9),'role':'g' if t=='gk' else 'f','f':'w' if w else 'm','hc':['black','brown'][z%2]})
def bank():
    o={};PP={}
    for f in sorted(glob.glob(HERE+'/stories/*.txt')):
        cur=None
        for n,l in enumerate(open(f,encoding='utf-8')):
            l=l.rstrip('\n')
            if not l or l[0]=='#': continue
            if l[0]=='@':
                k,nm,full,sp,no,sk,h,hc,bd,bu,c,g=l[1:].split('|');PP[k]=dict(n=nm,full=full,no=no,kit=shirt(c) if c!='gk' else kit(MORE['gk']),sk=int(sk),hair=h,hc=hc,beard=bd,sport=sp,build=bu,role='g' if c=='gk' else 'f',f=g);continue
            if l[0]=='=': p,_,r=l[1:].partition('::');cur['facts'].append((p,r));continue
            q=l.split('|')
            if len(q)==8 and ';' not in q[0]: cur=dict(id=q[0],sport=q[1],title=q[2],hook=q[3],ask=q[4],asked=q[5],who=q[6].split(','),pages=q[7].split('~'),scenes=[],facts=[]);o[q[0]]=cur;continue
            s=l.split(';')
            if len(s)<5 or not cur: raise ValueError(f'{f}:{n+1} {l}')
            cur['scenes'].append((s[0],s[1],s[2],s[3],';'.join(s[4:])))
    return o,PP
B,PP=bank()
def look(k,sport):
    import topics as Q
    if k in PP: return dict(PP[k])
    if Q.isP(k) or Q.isU(k) or k in X: return Q.look(k)
    return extra(k,sport)
# stories that play at a club: the shirt (and number) of that club, not of the country or of a later team
AT={k:dict(q.split('=') for q in v.split()) for k,v in dict(leicester='vardy=leicester,9 mahrez=leicester,26',vardy='vardy=leicester,9',istanbul='gerrard=liverpool,8 maldini=milan,3 shevchenko=milan,7',aguero='aguero=mancity,16',remontada='neymar=barca,11 messi=barca,10',anfield4='messi=barca,10',napkin='messi=barca,10',drogba12='drogba=chelsea,11 robben=bayern,10 tmuller=bayern,25',lautern='ballack=lautern,13',rodrygo='benzema=real,9',alisson='salah=liverpool,11',
    lebron31='lebron=cle,23',rayallen='lebron=heat,6',wilt100='wilt=gsw,13',clark='clark=ste,22').items()}
def film(id,R):
    import topics as Q
    def look(k,sp,own=globals()['look']):
        l=own(k,sp);c,_,n=AT.get(id,{}).get(k,'').partition(',');return {**l,'kit':shirt(c),'no':n} if c else l
    s=B[id];ok=S.box('stories').get(id)
    if not ok or not ok['v']: raise ValueError('story not confirmed by its source: '+id)
    who={};b=[]
    for pl,act,prop,text,say in s['scenes']:
        w=[]
        for x in [a for a in act.split(',') if a]:
            k,_,a=x.partition(':');kid=a.endswith('*');a=a.rstrip('*');who.setdefault(k,look(k,s['sport']));w.append(dict(k=k,act=a,**({'kid':True} if kid else {})))
        b.append(Q.beat('scene',say,place=pl,who=w,**({'prop':prop} if prop else {}),**({'text':text} if text else {})))
    first=b.pop(0);names=[k for k in s['who'] if k in who and not re.match('rv_|mt_|gk_|coach|fan',k)] or [w['k'] for w in first['who']][:1]
    for k in names: who.setdefault(k,look(k,s['sport']))
    # the story starts in its most tense moment: that first scene is the hook
    H=Q.beat('hook',first['say'],who=names[:3],text=s['hook']);L=[H]+b+[Q.beat('ask',s['asked'],text=s['ask'])]
    main=[Q.W.name(who[k]['n']) for k in names[:2]];sp=s['sport'];text=' '.join(x[4] for x in s['scenes'][1:3])
    return dict(format='story',sport=sp,title=s['title'],hook=s['hook'],ask=s['ask'],who=who,clubs={},beats=L,caption=dict(title=f"{main[0]}: {s['title'].capitalize()}"[:95],text=f"{main[0]}: {s['title'].capitalize()}\n\n{text}\n\nThe ending is the part nobody believed. {s['asked']}\n\nA true story, told from the Wikipedia articles in the source list.",tags=Q.tags(sp,main,['#truestory'])),src=[S.link(p) for p in dict.fromkeys(s['pages']+[p for p,_ in s['facts']])][:12])
text_of=lambda p:re.sub(r'\s+',' ',flat(clean(S.read('w',p))).replace("''",'').replace('’',"'").replace('&nbsp;',' '))
if __name__=='__main__' and sys.argv[1:2]==['check']:
    import words as W
    for k,s in B.items():
        bad=[]
        for p,r in s['facts']:
            try:
                if not re.search(r.replace('&nbsp;',' '),text_of(p)): bad.append(f'{p[:30]} :: {r}')
            except Exception as e: bad.append(p+' '+repr(e)[:50])
        n=sum(W.count(x[4]) for x in s['scenes'])+W.count(s['asked']);S.box('stories')[k]=dict(day=str(S.datetime.date.today()),v=not bad);S.DIRTY.add('stories')
        print(k,s['sport'],len(s['scenes']),'scenes',n,'words','OK' if not bad else 'MISSING '+' | '.join(bad))
    S.store()

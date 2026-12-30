"""Spoken English for numbers and names, and the narrator's lines: short, warm, always true to the figures they are given."""
import re,random
A='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split();B='x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def W(n):
    n=int(n)
    if n<20: return A[n]
    if n<100: return B[n//10]+('-'+A[n%10] if n%10 else '')
    if n<1000: return A[n//100]+' hundred'+(' '+W(n%100) if n%100 else '')
    if n<10**6: return W(n//1000)+' thousand'+(' '+W(n%1000) if n%1000 else '')
    return W(n//10**6)+' million'+(' '+W(n%10**6) if n%10**6 else '')
def Y(y):
    """a year"""
    y=int(y)
    if 2000<=y<2010: return 'two thousand'+(' '+A[y%10] if y%10 else '')
    return W(y//100)+' '+('hundred' if y%100==0 else 'oh '+A[y%10] if y%100<10 else W(y%100))
def said(v,fmt='n'):
    """a figure as a friend would say it; big ones are rounded down and say so"""
    if fmt=='r': a,b=f'{v:.2f}'.split('.');return A[int(a)]+' point '+' '.join('oh' if c=='0' else A[int(c)] for c in b)
    if fmt=='r1': a,b=f'{v:.1f}'.split('.');return W(int(a))+(' point '+A[int(b)] if b!='0' else '')
    if fmt=='y': return Y(v)
    if fmt=='h': i=round(v/.0254);return f'{A[i//12]} foot {W(i%12)}' if i%12 else f'{A[i//12]} feet'
    if fmt=='m': return W(round(v))+' million'
    if fmt=='p': return W(v)+' percent'
    if fmt=='i': return W(int(v))+(' and a half' if v%1 else '')+' inches'
    if v>=10000: return 'over '+W(int(v)//1000)+' thousand'
    if v>=1000: h=int(v)//100;return ('over ' if int(v)%100 else '')+(W(h)+' hundred' if h%10 else W(h//10)+' thousand')
    return W(v)
def shown(v,fmt='n'):
    if fmt=='r': return f'{v:.2f}'
    if fmt=='r1': return f'{v:.1f}'
    if fmt=='y': return str(int(v))
    if fmt=='h': i=round(v/.0254);return f"{i//12}'{i%12}\""
    if fmt=='m': return f'{v:,.0f}M'
    if fmt=='p': return f'{int(v)}%'
    if fmt=='i': return (f'{v:g}"')
    return f'{v:,.0f}' if v==int(v) else f'{v:,.1f}'
MC={'MCKENNIE':'McKennie','MCENROE':'McEnroe',"ETO'O":"Eto'o",'VINÍCIUS JR':'Vinícius','R9 RONALDO':'R9','J. ÁLVAREZ':'Álvarez','LEBRON':'LeBron','DONČIĆ':'Dončić','DE LA HOYA':'De La Hoya','J.J. WATT':'J.J. Watt','ROY JONES JR':'Roy Jones',"A'JA WILSON":"A'ja Wilson",'RAY ROBINSON':'Sugar Ray Robinson','RAY LEONARD':'Sugar Ray Leonard','EDWARDS':'Anthony Edwards','JEFFERSON':'Justin Jefferson','OSCAR':'Oscar Robertson','KAREEM':'Kareem','MANNING':'Peyton Manning','BILLIE JEAN':'Billie Jean King','DAVID VILLA':'Villa','HARRY KANE':'Kane'}
def name(n): return MC.get(n) or ' '.join(w[:1]+w[1:].lower() for w in n.split(' ')).replace("'A ","'a ")
cap=lambda s:s[:1].upper()+s[1:]
PL=dict(has='have',takes='take',answers='answer',runs='run',laughs='laugh',stands='stand',reaches='reach',goes='go',signs='sign',wins='win',**{'is':'are'})
def many(s,n):
    """the Lakers have, not has"""
    return re.sub(rf'\b({re.escape(n)})( just)? ({"|".join(PL)})\b',lambda m:m[1]+(m[2] or '')+' '+PL[m[3]],s,flags=re.I)
count=lambda s:len(re.findall(r"[\w'’.-]+",s))
class Voice:
    """picks lines without saying the same thing twice in one film"""
    def __init__(me,seed): me.R=random.Random(seed);me.used=set()
    def __call__(me,bank,**k):
        L=[x for x in bank if x not in me.used] or list(bank);x=me.R.choice(L);me.used.add(x);return cap(x.format(**k))
# ---------- lines for one round: A won it with a, B has b
def result(V,A,B,a,b,fmt,kind,v,w):
    """kind: title (something you win), goal (something you pile up), rate, size, old"""
    k=dict(A=A,B=B,a=said(a,fmt),b=said(b,fmt))
    if kind=='old': return V(["{A} was there first, in {a}.","{A}, {a}. {B} had to wait until {b}.","{a} for {A}, {b} for {B}. Older wins."],**k)
    if kind=='size': return V(["{A} stands {a}. {B}, {b}.","{a} against {b}. {A} takes the tall round."],**k)
    if kind=='reach': return V(["{a} for {A}, {b} for {B}. Longer arms win.","{A} reaches {a}. {B}, {b}."],**k)
    if b==0: return V(["{a} for {A}. {B}? Not one.","{A} has {a}. {B}, still zero.","{a} against zero. {A} runs away with it.","{A}, {a}. On the other side, an empty shelf."] if kind=='title' else ["{a} for {A}, zero for {B}.","{A} has {a}. {B}, none."],**k)
    if fmt=='n' and a-b==1: return V(["{a} to {b}. {A}, by one!","{A} {a}, {B} {b}. One single one!","{a} against {b}. That is as close as it gets.","{B} has {b}. {A} has one more."],**k)
    if a<b*1.06: return V(["{a} against {b}. {A}, by a whisker!","{A} {a}, {B} {b}. So close it hurts.","{b} for {B}, {a} for {A}. Wow, that is tight."],**k)
    if a>=b*3: return V(["{a} against {b}. That is not even close.","{B} has {b}. And {A}? {a}!","{A} {a}, {B} {b}. Wow.","{b} for {B}. Now look at {A}. {a}."],**k)
    if a>=b*1.95: return V(["{a} for {A}, {b} for {B}. Nearly double." if a<b*2 else "{a} for {A}, {b} for {B}. Twice as many." if a==2*b else "{a} for {A}, {b} for {B}. More than double.","{A} {a}, {B} {b}. Big one.","{b} for {B}. {A} just laughs, {a}."],**k)
    return V(["{a} to {b}. {A} takes it.","{A} {a}, {B} {b}.","{b} is great. {a} is better. {A}!","{B} has {b}. {A} answers with {a}.","{a} against {b}. Round to {A}."],**k)

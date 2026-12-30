"""US stars (NBA, WNBA, NFL, tennis, boxing): the same idea as players.py, read live from the infobox of their page."""
import datetime,re
import sources as S
from players import clean,flat,height,born,years
# key|name on screen|page|sport|shirt|skin|hair|hair colour|beard|build|fame|kit (shirt second shorts socks pattern)|m/w
RED='#b5202c #ffffff #b5202c #ffffff plain';W0='#f4f4f0 #17181c #f4f4f0 #f4f4f0 plain'
K=dict(lal='#5a2d82 #f5b921 #5a2d82 #f5b921 plain',chi='#b81f30 #17181c #b81f30 #17181c plain',gsw='#1f4f9f #f5b921 #1f4f9f #f5b921 plain',bos='#14713d #ffffff #14713d #ffffff plain',phi='#1f4f9f #c8202f #1f4f9f #ffffff plain',sas='#17181c #c8ccd0 #17181c #17181c plain',okc='#2b7fd0 #f0693a #2b7fd0 #ffffff plain',den='#15294f #f5b921 #15294f #ffffff plain',mil='#17503a #eee1c6 #17503a #17503a plain',dal='#1c59b0 #c8ccd0 #1c59b0 #ffffff plain',hou='#c4152a #c8ccd0 #c4152a #ffffff plain',mia='#a01f3c #f29a2e #17181c #17181c plain',phx='#46277a #f0702a #46277a #ffffff plain',uta='#24305e #f5b921 #24305e #ffffff plain',min='#1f3f70 #7ab648 #1f3f70 #ffffff plain',cin='#1f4f9f #ffffff #1f4f9f #ffffff plain',ind='#1c2c5e #f5b921 #1c2c5e #c4152a plain',lva='#17181c #c8ccd0 #17181c #17181c plain',mer='#46277a #f0702a #46277a #ffffff plain',det='#1f4f9f #c4152a #1f4f9f #ffffff plain',
 ne='#1c2c5e #c4152a #c8ccd0 #1c2c5e plain',kc='#c4152a #f5b921 #ffffff #c4152a plain',col='#1f4f9f #ffffff #ffffff #1f4f9f plain',sf='#a5161d #c9a44a #c9a44a #a5161d plain',gb='#1f4a38 #f5b921 #f5b921 #ffffff plain',no='#17181c #c9a44a #c9a44a #17181c plain',cow='#1c2c5e #c8ccd0 #c8ccd0 #1c2c5e plain',lio='#2b7fc0 #c8ccd0 #c8ccd0 #2b7fc0 plain',bea='#15233f #e0701c #ffffff #15233f plain',buf='#1f4f9f #c4152a #ffffff #1f4f9f plain',bal='#3a2470 #c9a44a #17181c #3a2470 plain',viq='#4f2b80 #f5b921 #ffffff #4f2b80 plain',dol='#1f9a9a #f0702a #ffffff #1f9a9a plain',bro='#f0702a #1c2c5e #ffffff #1c2c5e plain',nyg='#1f3a8f #c4152a #c8ccd0 #1f3a8f plain',ben='#17181c #f0702a #ffffff #17181c plain',eag='#17503f #c8ccd0 #ffffff #17503f plain',tex='#15233f #b8202c #ffffff #15233f plain',ram='#1f3a8f #f5b921 #f5b921 #1f3a8f plain',tit='#1c2c5e #7dbbe6 #ffffff #1c2c5e plain')
P={l.split('|')[0]:l.split('|') for l in '''lebron|LEBRON|LeBron James|nba|23|4|crop|black|full|strong|10|lal|m
jordan|JORDAN|Michael Jordan|nba|23|5|bald|black||tall|10|chi|m
curry|CURRY|Stephen Curry|nba|30|3|crop|black|goatee|lean|10|gsw|m
kobe|KOBE|Kobe Bryant|nba|24|4|bald|black|goatee|tall|10|lal|m
shaq|SHAQ|Shaquille O'Neal|nba|34|5|bald|black|goatee|strong|9.5|lal|m
magic|MAGIC|Magic Johnson|nba|32|4|crop|black|moustache|tall|9.5|lal|m
bird|LARRY BIRD|Larry Bird|nba|33|0|curly|blond|moustache|tall|9|bos|m
kareem|KAREEM|Kareem Abdul-Jabbar|nba|33|4|bald|black|goatee|tall|9|lal|m
russell|BILL RUSSELL|Bill Russell|nba|6|5|crop|black|goatee|tall|9|bos|m
wilt|WILT|Wilt Chamberlain|nba|13|5|crop|black|goatee|tall|9|lal|m
duncan|TIM DUNCAN|Tim Duncan|nba|21|4|crop|black|goatee|tall|8.5|sas|m
durant|DURANT|Kevin Durant|nba|35|4|crop|black|goatee|tall|9.5|okc|m
jokic|JOKIĆ|Nikola Jokić|nba|15|0|crop|brown|stubble|strong|9|den|m
giannis|GIANNIS|Giannis Antetokounmpo|nba|34|5|crop|black|goatee|tall|9|mil|m
luka|LUKA DONČIĆ|Luka Dončić|nba|77|0|side|brown|stubble|strong|9|lal|m
dirk|NOWITZKI|Dirk Nowitzki|nba|41|0|shaggy|blond|stubble|tall|8.5|dal|m
iverson|IVERSON|Allen Iverson|nba|3|4|braids|black|goatee|short|9|phi|m
hakeem|HAKEEM|Hakeem Olajuwon|nba|34|5|crop|black|goatee|tall|8.5|hou|m
wade|WADE|Dwyane Wade|nba|3|4|crop|black|goatee|strong|9|mia|m
garnett|GARNETT|Kevin Garnett|nba|21|5|bald|black|goatee|tall|8.5|min|m
harden|HARDEN|James Harden|nba|13|4|mohawk|black|full|strong|9|hou|m
westbrook|WESTBROOK|Russell Westbrook|nba|0|4|crop|black|goatee|strong|9|okc|m
barkley|BARKLEY|Charles Barkley|nba|34|4|bald|black||strong|9|phx|m
pippen|PIPPEN|Scottie Pippen|nba|33|5|crop|black|goatee|tall|8.5|chi|m
wemby|WEMBANYAMA|Victor Wembanyama|nba|1|4|afro|black||tall|9.5|sas|m
sga|SHAI|Shai Gilgeous-Alexander|nba|2|3|braids|black||lean|9|okc|m
stockton|STOCKTON|John Stockton|nba|12|0|crop|brown||short|8|uta|m
nash|STEVE NASH|Steve Nash|nba|13|0|shoulder|brown||short|8.5|phx|m
oscar|OSCAR|Oscar Robertson|nba|14|4|crop|black||strong|8|cin|m
west|JERRY WEST|Jerry West|nba|44|0|slick|brown||lean|8.5|lal|m
ant|EDWARDS|Anthony Edwards (basketball)|nba|5|4|crop|black|goatee|strong|9|min|m
tatum|TATUM|Jayson Tatum|nba|0|3|crop|black|full|tall|9|bos|m
clark|CAITLIN CLARK|Caitlin Clark|nba|22|0|ponytail|brown||lean|10|ind|w
ajaw|A'JA WILSON|A'ja Wilson|nba|22|4|ponytail|black||tall|9|lva|w
taurasi|TAURASI|Diana Taurasi|nba|3|1|bun|brown||lean|8.5|mer|w
brady|TOM BRADY|Tom Brady|nfl|12|0|side|brown||tall|10|ne|m
mahomes|MAHOMES|Patrick Mahomes|nfl|15|3|mohawk|brown|full|strong|10|kc|m
peyton|MANNING|Peyton Manning|nfl|18|0|side|brown||tall|9.5|col|m
montana|JOE MONTANA|Joe Montana|nfl|16|0|side|blond||lean|9.5|sf|m
jrice|JERRY RICE|Jerry Rice|nfl|80|4|crop|black|moustache|lean|9.5|sf|m
rodgers|RODGERS|Aaron Rodgers|nfl|12|0|side|brown|full|lean|9.5|gb|m
brees|DREW BREES|Drew Brees|nfl|9|0|crop|brown||short|9|no|m
emmitt|EMMITT SMITH|Emmitt Smith|nfl|22|4|crop|black|goatee|strong|9|cow|m
bsanders|BARRY SANDERS|Barry Sanders|nfl|20|4|crop|black|moustache|short|9|lio|m
payton|WALTER PAYTON|Walter Payton|nfl|34|4|curly|black|moustache|strong|9|bea|m
jallen|JOSH ALLEN|Josh Allen|nfl|17|0|side|brown|stubble|strong|9.5|buf|m
lamar|LAMAR JACKSON|Lamar Jackson|nfl|8|4|braids|black|full|lean|9.5|bal|m
kelce|KELCE|Travis Kelce|nfl|87|0|crop|brown|full|strong|10|kc|m
moss|RANDY MOSS|Randy Moss|nfl|84|4|braids|black|goatee|tall|9|viq|m
marino|DAN MARINO|Dan Marino|nfl|13|0|curly|brown||tall|8.5|dol|m
elway|JOHN ELWAY|John Elway|nfl|7|0|side|blond||tall|8.5|bro|m
gronk|GRONKOWSKI|Rob Gronkowski|nfl|87|0|crop|brown|stubble|strong|9.5|ne|m
eli|ELI MANNING|Eli Manning|nfl|10|0|side|brown||tall|9|nyg|m
burrow|JOE BURROW|Joe Burrow|nfl|9|0|side|blond||lean|9.5|ben|m
hurts|JALEN HURTS|Jalen Hurts|nfl|1|4|crop|black|full|strong|9.5|eag|m
watt|J.J. WATT|J. J. Watt|nfl|99|0|crop|blond|stubble|strong|9|tex|m
donald|AARON DONALD|Aaron Donald|nfl|99|4|crop|black|full|strong|9|ram|m
dhenry|DERRICK HENRY|Derrick Henry|nfl|22|4|dreads|black|full|strong|9|tit|m
gonzalez|TONY GONZALEZ|Tony Gonzalez|nfl|88|3|bald|black|goatee|tall|8|kc|m
warner|KURT WARNER|Kurt Warner|nfl|13|0|crop|brown||lean|8.5|ram|m
jefferson|JEFFERSON|Justin Jefferson|nfl|18|4|dreads|black|goatee|lean|9|viq|m
saquon|SAQUON|Saquon Barkley|nfl|26|4|crop|black|full|strong|9.5|eag|m
deion|DEION SANDERS|Deion Sanders|nfl|21|4|crop|black|goatee|lean|9.5|cow|m
serena|SERENA|Serena Williams|tennis||4|curly|black||strong|10|#1f1f28 #e0508a #1f1f28 #ffffff plain|w
venus|VENUS|Venus Williams|tennis||5|braids|black||tall|9|#f4f4f0 #2f8a5a #f4f4f0 #ffffff plain|w
federer|FEDERER|Roger Federer|tennis||0|wavy|brown||lean|9.5|#f4f4f0 #c4152a #f4f4f0 #ffffff plain|m
nadal|NADAL|Rafael Nadal|tennis||1|shoulder|brown||strong|9.5|#1f9a8a #f4f4f0 #f4f4f0 #ffffff plain|m
djokovic|DJOKOVIC|Novak Djokovic|tennis||1|crop|brown||lean|9.5|#1f3a8f #f4f4f0 #f4f4f0 #ffffff plain|m
sampras|SAMPRAS|Pete Sampras|tennis||1|curly|black||tall|8.5|#f4f4f0 #1f3a8f #f4f4f0 #ffffff plain|m
agassi|AGASSI|Andre Agassi|tennis||0|bald|brown|stubble|short|9|#17181c #e0508a #f4f4f0 #ffffff plain|m
graf|STEFFI GRAF|Steffi Graf|tennis||0|ponytail|blond||lean|9|#f4f4f0 #2b7fd0 #f4f4f0 #ffffff plain|w
navrat|NAVRATILOVA|Martina Navratilova|tennis||0|side|blond||strong|9|#f4f4f0 #c4152a #f4f4f0 #ffffff plain|w
evert|CHRIS EVERT|Chris Evert|tennis||0|ponytail|blond||lean|8.5|#f3c6d3 #ffffff #ffffff #ffffff plain|w
bjk|BILLIE JEAN|Billie Jean King|tennis||0|side|brown||short|9|#2b7fd0 #ffffff #ffffff #ffffff plain|w
coco|COCO GAUFF|Coco Gauff|tennis||4|braids|black||lean|9.5|#2f9a6a #f4f4f0 #2f9a6a #ffffff plain|w
alcaraz|ALCARAZ|Carlos Alcaraz|tennis||1|crop|brown|stubble|strong|9.5|#f0702a #17181c #17181c #ffffff plain|m
sinner|SINNER|Jannik Sinner|tennis||0|curlymop|ginger||lean|9|#1f6a4a #f4f4f0 #f4f4f0 #ffffff plain|m
borg|BJÖRN BORG|Björn Borg|tennis||0|long70|blond|stubble|lean|8.5|#f4f4f0 #1c2c5e #f4f4f0 #ffffff pin|m
mcenroe|MCENROE|John McEnroe|tennis||0|afro|brown||lean|9|#c4152a #1c2c5e #f4f4f0 #ffffff plain|m
connors|CONNORS|Jimmy Connors|tennis||0|shaggy|brown||short|8.5|#f4f4f0 #c4152a #f4f4f0 #ffffff plain|m
seles|SELES|Monica Seles|tennis||0|ponytail|brown||lean|8.5|#5a3f9a #ffffff #ffffff #ffffff plain|w
sharapova|SHARAPOVA|Maria Sharapova|tennis||0|ponytail|blond||tall|9|#f4c8a8 #ffffff #ffffff #ffffff plain|w
osaka|NAOMI OSAKA|Naomi Osaka|tennis||4|curly|black||strong|9|#5a2d82 #f0702a #17181c #ffffff plain|w
swiatek|ŚWIĄTEK|Iga Świątek|tennis||0|ponytail|brown||lean|9|#c4152a #ffffff #ffffff #ffffff plain|w
murray|ANDY MURRAY|Andy Murray|tennis||0|curly|brown|stubble|tall|8.5|#1c2c5e #ffffff #ffffff #ffffff plain|m
ali|ALI|Muhammad Ali|boxing||3|crop|black||tall|10|#f4f4f0 #17181c #f4f4f0 #ffffff plain|m
tyson|TYSON|Mike Tyson|boxing||4|crop|black||strong|10|#17181c #ffffff #17181c #17181c plain|m
mayweather|MAYWEATHER|Floyd Mayweather Jr.|boxing||4|bald|black|goatee|short|9.5|#c9a44a #17181c #c9a44a #17181c plain|m
pacquiao|PACQUIAO|Manny Pacquiao|boxing||2|side|black|goatee|short|9.5|#c4152a #1f3a8f #c4152a #ffffff plain|m
louis|JOE LOUIS|Joe Louis|boxing||3|crop|black||strong|9|#5a2d82 #ffffff #5a2d82 #17181c plain|m
marciano|MARCIANO|Rocky Marciano|boxing||0|curly|black||short|9.5|#7a1f2a #ffffff #7a1f2a #17181c plain|m
robinson|RAY ROBINSON|Sugar Ray Robinson|boxing||4|slick|black|moustache|lean|9|#f4f4f0 #1f3a8f #f4f4f0 #17181c plain|m
leonard|RAY LEONARD|Sugar Ray Leonard|boxing||4|afro|black||lean|9|#f4f4f0 #c4152a #f4f4f0 #ffffff plain|m
foreman|FOREMAN|George Foreman|boxing||4|bald|black||strong|9.5|#c4152a #ffffff #c4152a #c4152a plain|m
frazier|JOE FRAZIER|Joe Frazier|boxing||4|crop|black|goatee|short|9|#1f7a45 #c9a44a #1f7a45 #17181c plain|m
holyfield|HOLYFIELD|Evander Holyfield|boxing||4|crop|black|goatee|strong|9|#5a2d82 #f4f4f0 #5a2d82 #17181c plain|m
lewis|LENNOX LEWIS|Lennox Lewis|boxing||4|dreads|black|goatee|tall|8.5|#f4f4f0 #c4152a #f4f4f0 #ffffff plain|m
delahoya|DE LA HOYA|Oscar De La Hoya|boxing||1|side|black||lean|9|#c9a44a #c4152a #c9a44a #ffffff plain|m
canelo|CANELO|Canelo Álvarez|boxing||0|crop|ginger|full|strong|9.5|#17503a #c9a44a #17503a #17181c plain|m
crawford|CRAWFORD|Terence Crawford|boxing||4|crop|black|full|lean|9|#c4152a #ffffff #c4152a #17181c plain|m
usyk|USYK|Oleksandr Usyk|boxing||0|mohawk|black|full|tall|9|#f5d21f #2456b0 #2456b0 #17181c plain|m
rjj|ROY JONES JR|Roy Jones Jr.|boxing||4|crop|black|goatee|lean|9|#1f3a8f #c8ccd0 #1f3a8f #17181c plain|m
hagler|HAGLER|Marvin Hagler|boxing||4|bald|black|goatee|strong|8.5|#1f3a8f #ffffff #1f3a8f #17181c plain|m
holmes|LARRY HOLMES|Larry Holmes|boxing||4|crop|black|moustache|tall|8.5|#f4f4f0 #c4152a #f4f4f0 #17181c plain|m
shields|SHIELDS|Claressa Shields|boxing||4|braids|black||strong|9|#5a2d82 #c9a44a #5a2d82 #17181c plain|w
fury|TYSON FURY|Tyson Fury|boxing||0|bald|brown|full|tall|9|#1f7a45 #ffffff #1f7a45 #17181c plain|m
golovkin|GOLOVKIN|Gennady Golovkin|boxing||1|crop|black||strong|8|#2b9ac0 #f5d21f #2b9ac0 #17181c plain|m'''.split('\n')}
FULL={'ant':'Anthony Edwards','sga':'Shai Gilgeous-Alexander'}
def look(k):
    p=P[k];c=K.get(p[11],p[11]).split();return dict(n=p[1],full=FULL.get(k,re.sub(r'\s*\(.*','',p[2])),no=p[4],kit=dict(a=c[0],b=c[1],s=c[2],k=c[3],p=c[4]),sk=int(p[5]),hair=p[6],hc=p[7],beard=p[8],sport=p[3],build=p[9],role='f',f=p[12])
fame=lambda k:float(P[k][10]);sport=lambda k:P[k][3];woman=lambda k:P[k][12]=='w'
num=lambda s:(lambda m:float(m[0].replace(',','')) if m else None)(re.search(r'\d[\d,]*(?:\.\d+)?',re.sub(r'\{\{[^{}]*\}\}|<[^>]*>','',flat(s or ''))))
def infobox(w):
    """every field of the page's main box, including the fields of a box inside it"""
    i=w.lower().find('{{infobox');d=0;j=i
    while j<len(w):
        if w[j:j+2]=='{{': d+=1;j+=2;continue
        if w[j:j+2]=='}}':
            d-=1;j+=2
            if not d: break
            continue
        j+=1
    b={};k=None
    for l in w[i:j].split('\n'):
        m=re.match(r'\s*\|\s*([\w ]+?)\s*=\s*(.*)$',l)
        if m: k=m[1].lower().replace('_','').replace(' ','');b.setdefault(k,m[2]) if not b.get(k) else None;b[k]=b.get(k) or m[2]
        elif k: b[k]+='\n'+l
    return b
def times(h,rx):
    """how often a line of the honours list says it was won: '4x NBA champion' -> 4, no number -> 1, no line -> 0"""
    for l in h.split('\n'):
        t=re.sub(r'\{\{(?:nowrap|small)\|','',flat(re.sub(r"'''?",'',l))).strip('* ')
        m=re.match(r'(?:(\d+)\s*[×x]\s*)?(.*)',t)
        if re.match(rx,m[2],re.I): return int(m[1] or 1)   # the first such line is the player's own; later ones can be titles as a coach
    return 0
wins=lambda s:len(set(re.findall(r'(?:19|20)\d\d',flat(re.sub(r"\[\[(\d{4})[^|\]]*\|[^\]]*\]\]",r'\1',(re.search(r"'''\s*W\s*'''\s*(.*)|^\s*W\s*(\(.*)",s or '',re.S) or [''])[0])).split('F (')[0]))) if re.search(r"\bW\b",(s or '')[:12]) else 0
def yr(s):
    s=re.sub(r'\{\{\s*(?:nbay|nfly|nfl year|wnba year)\s*\|([^{}]*)\}\}',lambda m:'–'.join(x for x in [y[:4] if 'end' not in m[1] else str(int(y[:4])+1) for y in m[1].split('|') if y[:4].isdigit()])+(' present' if 'present' in m[1] else ''),s or '',flags=re.I);return years(s.strip(' ()'))
def read(key):
    p=P[key];w=clean(S.read('w',p[2]));b=infobox(w);h=b.get('highlights','')+'\n'+b.get('highlights1','');sp=p[3];r={};G=re.findall(r'\{\{\s*Medal\s*\|?\s*(?:Gold|W)\s*\|([^\n]*)',w,re.I);y=b.get
    r['ol']=sum(bool(re.search(r'Summer Olympics',x)) for x in G);r['born']=born(w)
    r['ht']=round(num(y('heightft'))*.3048+(num(y('heightin')) or 0)*.0254,3) if num(y('heightft')) else height(' '+(y('height') or ''));lab={}
    for i in range(1,14):
        l,v=y(f'statlabel{i}'),y(f'statvalue{i}')
        if l and v: lab[flat(re.sub(r'\[\[[^|\]]*\|([^\]]*)\]\]',r'\1',l)).strip().lower()]=v
    if sp=='nba':
        lg='W?NBA';r.update(ch=times(h,rf'{lg} champion'),mvp=times(h,rf'{lg} Most Valuable Player|{lg} MVP'),fm=times(h,rf'{lg} Finals MVP|{lg} Finals Most'),st=times(h,rf'{lg} All-Star$|{lg} All-Star \('),a1=times(h,rf'All-{lg} First Team'),sc=times(h,rf'{lg} scoring champion|{lg} scoring leader'),pts=num(lab.get('points')),ppg=num((re.search(r'\(([\d.]+) ppg',lab.get('points','')) or ['',''])[1]),reb=num(lab.get('rebounds')),ast=num(lab.get('assists')))
        T=[(flat(y(f'team{i}') or ''),yr(y(f'years{i}'))) for i in range(1,16) if y(f'team{i}')];r['path']=[[t,*q,0,0,0] for t,q in T if q]
    if sp=='nfl':
        r.update(ch=times(h,r'Super Bowl champion'),fm=times(h,r'Super Bowl MVP|Super Bowl Most'),mvp=times(h,r'(AP )?NFL Most Valuable Player|(AP )?NFL MVP'),st=times(h,r'Pro Bowl(?!.* MVP)'),a1=times(h,r'First-team All-Pro'))
        g=lambda *N:next((num(v) for n in N for l,v in lab.items() if l==n),None);r.update(ptd=g('td–int','td–int','passing touchdowns'),pyd=g('passing yards'),ryd=g('rushing yards'),rtd=g('rushing touchdowns'),cyd=g('receiving yards'),ctd=g('receiving touchdowns'),rec=g('receptions'),sk=g('sacks'))
        r['path']=[[flat(re.sub(r'\(.*','',l)).strip('* ').strip(),*q,0,0,0] for l in (y('pastteams') or '').split('\n') if '[[' in l and 'practice squad' not in l and 'offseason' not in l for q in [yr(re.sub(r'\[\[[^\]]*\]\]','',l))] if q]
    if sp in('nba','nfl'): r['pick']=num(y('draftpick')) if (y('draftpick') or '').strip()[:1].isdigit() else None;r['round']=num(y('draftround'));r['college']=flat(re.sub(r'\{\{\w+\s*\||\(.*','',(y('college') or '').split('<br')[0])).strip()
    if sp=='tennis':
        gs=[wins(y(k)) for k in('australianopen','frenchopen','wimbledon','usopen')];r.update(ao=gs[0],fo=gs[1],wi=gs[2],uo=gs[3],gs=sum(gs),ti=num(y('singlestitles')),wn=(lambda m:float(m[1]) if m else None)(re.match(r'\W*(\d{3,4})\s*(?:[–-]|wins)',flat(y('singlesrecord') or ''))),pro=num(y('turnedpro')),d2=times((y('grandslamsdoublesresults') or ''),'x'))
    if sp=='boxing': r.update(fi=num(y('total')),wn=num(y('wins')),ko=num(y('ko')),lo=num(y('losses')) or 0);r['kop']=round(100*r['ko']/r['wn']) if r['wn'] and r['ko'] is not None else None;q=y('reach') or '';m=re.search(r'(\d{2}(?:\.5|½|\+)?)',re.sub(r'\{\{convert\|(\d+)[^}]*\}\}',r'\1',q));r['rc']=float(m[1].replace('½','.5').strip('+')) if m and 'cm' not in q[:8] else None
    return r
# ---------- lists that complete the infobox: points of active NBA players, weeks at number one, Instagram followers
def lists():
    import wikitable as T
    nm=lambda s:re.sub(r'\s*\(.*|[†‡*^♦]','',s).strip();N=lambda s:int(re.sub(r'\D','',s.split('.')[0]) or 0);L='List of National Basketball Association career ';o={}
    for q,p,c in(('pts',L+'scoring leaders','Total points'),('ast',L+'assists leaders','Total assists'),('reb',L+'rebounding leaders','Total rebounds')):
        t=T.tables(p)[0] if 'Player' in T.tables(p)[0]['head'] else next(t for t in T.tables(p) if 'Player' in t['head'] and c in t['head'] and len(t['rows'])>=45);i,j=t['head'].index('Player'),t['head'].index(c);o[q]={nm(r[i]):N(r[j]) for r in t['rows']}
        if q=='pts': g=t['head'].index('Points per game');o['ppg']={nm(r[i]):float(re.sub(r'[^\d.]','',r[g]) or 0) for r in t['rows']}
    o['wk']={}
    for p in('ATP','WTA'):
        for t in T.tables(f'List of {p} number 1 ranked singles tennis players'):
            if t['head'][:2]==['No.','Player'] and t['head'][2] in('Total','Weeks') and len(t['rows'])>20 and len(t['head'])==3: o['wk'].update({nm(r[1]):N(r[2]) for r in t['rows']});break
    o['fol']={}
    for t in T.tables('List of most-followed Instagram accounts'):
        if t['head'][:2]==['Username','Owner']: o['fol']={nm(r[1]):N(r[2]) for r in t['rows'] if N(r[2]) and 'updated' not in r[1]}
    if min(len(o['pts']),len(o['wk']),len(o['fol']))<30: raise ValueError('US lists not readable')
    return o
ROOM=dict(pts=3000,reb=1200,ast=1000,ptd=55,pyd=5500,ryd=2200,rtd=22,cyd=1900,ctd=18,rec=130,sk=20,wn=80,ti=9,fi=6,ko=5,st=1,ch=1,mvp=1,fm=1,a1=1,sc=1,ol=1,gs=3,ao=1,fo=1,wi=1,uo=1,lo=3)
def check(old,new,age):
    v=dict(new);good=dict(new);act=(new.get('born') or old.get('born') or [2000])[0]>datetime.date.today().year-42
    for k,a in old.items():
        b=new.get(k)
        if a is None or k in('path','born','college'): continue
        if k in ROOM: bad=b is None or b<a or b>a+ROOM[k]*(1+age)
        elif k in('ht','rc','pick','round','pro'): bad=b!=a
        else: bad=b is None or abs(b-a)>.25*abs(a)+1
        if bad: v[k]=None if act and k in ROOM else a;good[k]=a
    return v,good
def grow(a,b,age): return (b,b) if all(b[x].get(k,0)>=c*(.9 if x in('fol','ppg') else 1) for x in a for k,c in list(a[x].items())[:20] if k in b[x]) else (a,a)
def stats(k):
    q=dict(S.saved('us',k,lambda:read(k),check));T=S.saved('lists','us',lists,grow);nm=re.sub(r'\s*\(.*','',P[k][2]);s=P[k][3]
    if s=='nba' and not woman(k):
        for x in('pts','reb','ast','ppg'):
            if q.get(x) is None: q[x]=T[x].get(nm)
    if s=='nba' and k in('russell','wilt','oscar','west'): q['fm']=None   # the award exists since 1969
    if s=='tennis': q['wk']=T['wk'].get(nm) if k!='bjk' else None
    q['fol']=T['fol'].get(nm);return q

"""Clubs, national teams and US franchises: titles from the lists that count them, founding year and stadium from the infobox."""
import re
import sources as S,wikitable as T
from players import clean,flat,kit
from us import infobox
# key|name on screen|full|page|kit|league|name in the lists (regex, whole cell)|fame
C={l.split('|')[0]:l.split('|') for l in '''real|REAL MADRID|Real Madrid|Real Madrid CF|#f7f7f4 #c9a44a #f7f7f4 #f7f7f4 plain|es|Real Madrid|10
barca|BARCELONA|Barcelona|FC Barcelona|#a5203c #1c3f94 #1c2c5e #1c2c5e stripes|es|Barcelona|10
atleti|ATLÉTICO|Atlético Madrid|Atlético Madrid|#c8202f #ffffff #1f3a8f #c8202f stripes|es|Atlético Madrid|8.5
sevilla|SEVILLA|Sevilla|Sevilla FC|#f4f4f0 #c8202f #f4f4f0 #17181c plain|es|Sevilla|7.5
valencia|VALENCIA|Valencia|Valencia CF|#f4f4f0 #17181c #17181c #f4f4f0 plain|es|Valencia|7.5
bilbao|ATHLETIC CLUB|Athletic Bilbao|Athletic Bilbao|#c8202f #ffffff #17181c #17181c stripes|es|Athletic Bilbao|7
manutd|MAN UNITED|Manchester United|Manchester United F.C.|#c4152a #ffffff #ffffff #17181c plain|en|Manchester United|10
liverpool|LIVERPOOL|Liverpool|Liverpool F.C.|#b5121b #ffffff #b5121b #b5121b plain|en|Liverpool|10
arsenal|ARSENAL|Arsenal|Arsenal F.C.|#c8202f #ffffff #ffffff #c8202f plain|en|Arsenal|9.5
chelsea|CHELSEA|Chelsea|Chelsea F.C.|#1f3fa0 #ffffff #1f3fa0 #ffffff plain|en|Chelsea|9.5
mancity|MAN CITY|Manchester City|Manchester City F.C.|#7db8e8 #ffffff #ffffff #7db8e8 plain|en|Manchester City|9.5
spurs|TOTTENHAM|Tottenham|Tottenham Hotspur F.C.|#f4f4f0 #1c2c5e #1c2c5e #f4f4f0 plain|en|Tottenham Hotspur|8.5
newcastle|NEWCASTLE|Newcastle|Newcastle United F.C.|#17181c #ffffff #17181c #17181c stripes|en|Newcastle United|8
villa|ASTON VILLA|Aston Villa|Aston Villa F.C.|#7a1f3f #8ec5ea #ffffff #8ec5ea plain|en|Aston Villa|7.5
everton|EVERTON|Everton|Everton F.C.|#1f4fa3 #ffffff #ffffff #ffffff plain|en|Everton|7.5
forest|N. FOREST|Nottingham Forest|Nottingham Forest F.C.|#c4152a #ffffff #ffffff #c4152a plain|en|Nottingham Forest|7.5
leeds|LEEDS|Leeds United|Leeds United F.C.|#f4f4f0 #f5c518 #f4f4f0 #f4f4f0 plain|en|Leeds United|7.5
leicester|LEICESTER|Leicester City|Leicester City F.C.|#1f4fa3 #ffffff #1f4fa3 #1f4fa3 plain|en|Leicester City|8
milan|AC MILAN|AC Milan|AC Milan|#b5121b #17181c #ffffff #17181c stripes|it|(AC )?Milan|9.5
inter|INTER MILAN|Inter Milan|Inter Milan|#1c4fa0 #17181c #17181c #17181c stripes|it|Inter( Milan)?|Internazionale|9
juve|JUVENTUS|Juventus|Juventus FC|#f4f4f0 #17181c #f4f4f0 #f4f4f0 stripes|it|Juventus|9.5
roma|ROMA|Roma|AS Roma|#8a1f2d #f0a51e #8a1f2d #17181c plain|it|(AS )?Roma|8
napoli|NAPOLI|Napoli|SSC Napoli|#2b8fd8 #ffffff #ffffff #2b8fd8 plain|it|Napoli|8.5
lazio|LAZIO|Lazio|SS Lazio|#9bd0ee #ffffff #ffffff #ffffff plain|it|Lazio|7
bayern|BAYERN|Bayern Munich|FC Bayern Munich|#c8102e #ffffff #c8102e #c8102e plain|de|Bayern Munich|9.5
dortmund|DORTMUND|Borussia Dortmund|Borussia Dortmund|#f7dc1f #17181c #17181c #f7dc1f plain|de|Borussia Dortmund|9
leverkusen|LEVERKUSEN|Bayer Leverkusen|Bayer 04 Leverkusen|#d0202f #17181c #17181c #d0202f plain|de|Bayer Leverkusen|7.5
psg|PARIS SG|Paris Saint-Germain|Paris Saint-Germain FC|#1a2a5a #c8202f #1a2a5a #1a2a5a plain|fr|Paris Saint-Germain|9.5
marseille|MARSEILLE|Marseille|Olympique de Marseille|#f4f4f0 #3aa0dc #f4f4f0 #f4f4f0 plain|fr|Marseille|8
lyon|LYON|Lyon|Olympique Lyonnais|#f4f4f0 #1f3a8f #f4f4f0 #f4f4f0 plain|fr|Lyon|7
ajax|AJAX|Ajax|AFC Ajax|#f4f4f0 #c8202f #f4f4f0 #f4f4f0 plain|nl|Ajax|8.5
psv|PSV|PSV Eindhoven|PSV Eindhoven|#c8202f #ffffff #17181c #ffffff stripes|nl|PSV( Eindhoven)?|7
feyenoord|FEYENOORD|Feyenoord|Feyenoord|#c8202f #ffffff #17181c #17181c halves|nl|Feyenoord|7
benfica|BENFICA|Benfica|S.L. Benfica|#c8202f #ffffff #ffffff #c8202f plain|pt|Benfica|8
porto|PORTO|Porto|FC Porto|#1f4fa3 #ffffff #1f4fa3 #ffffff stripes|pt|Porto|8
sporting|SPORTING CP|Sporting CP|Sporting CP|#1f8a4c #ffffff #17181c #1f8a4c hoops|pt|Sporting CP|7.5
celtic|CELTIC|Celtic|Celtic F.C.|#1f9a55 #ffffff #ffffff #ffffff hoops|sc|Celtic|8
rangers|RANGERS|Rangers|Rangers F.C.|#1f3fa0 #ffffff #ffffff #17181c plain|sc|Rangers|7.5
boca|BOCA JUNIORS|Boca Juniors|Boca Juniors|#1c2c6e #f5c518 #1c2c6e #1c2c6e plain|ar|Boca Juniors|9
river|RIVER PLATE|River Plate|Club Atlético River Plate|#f4f4f0 #c8202f #17181c #f4f4f0 sash|ar|River Plate|9
santos|SANTOS|Santos|Santos FC|#f4f4f0 #17181c #f4f4f0 #f4f4f0 plain|br|Santos|8.5
flamengo|FLAMENGO|Flamengo|CR Flamengo|#c4152a #17181c #ffffff #c4152a hoops|br|Flamengo|8.5
saopaulo|SÃO PAULO|São Paulo|São Paulo FC|#f4f4f0 #c4152a #f4f4f0 #f4f4f0 plain|br|São Paulo|8
palmeiras|PALMEIRAS|Palmeiras|Sociedade Esportiva Palmeiras|#167a48 #ffffff #ffffff #167a48 plain|br|Palmeiras|8
america|CLUB AMÉRICA|Club América|Club América|#f7dc4a #1c2c5e #1c2c5e #f7dc4a plain|mx|América|8.5
chivas|CHIVAS|Chivas|C.D. Guadalajara|#c8202f #ffffff #1c2c5e #1c2c5e stripes|mx|Guadalajara|8.5
galaxy|LA GALAXY|LA Galaxy|LA Galaxy|#f4f4f0 #1c2c5e #1c2c5e #f4f4f0 sash|us|(LA|Los Angeles) Galaxy|8.5
miami|INTER MIAMI|Inter Miami|Inter Miami CF|#f5b6cd #17181c #17181c #17181c plain|us|Inter Miami( CF)?|9.5
seattle|SEATTLE|Seattle Sounders|Seattle Sounders FC|#5d9741 #1f4f7f #1f4f7f #5d9741 plain|us|Seattle Sounders( FC)?|8
lafc|LAFC|LAFC|Los Angeles FC|#17181c #c9a44a #17181c #17181c plain|us|Los Angeles FC|LAFC|8.5
atlanta|ATLANTA UTD|Atlanta United|Atlanta United FC|#a01f33 #17181c #17181c #a01f33 stripes|us|Atlanta United( FC)?|8
dcu|D.C. UNITED|D.C. United|D.C. United|#17181c #c4152a #17181c #17181c plain|us|D\\.?C\\.? United|7.5
columbus|COLUMBUS CREW|Columbus Crew|Columbus Crew|#f5d21f #17181c #17181c #f5d21f plain|us|Columbus Crew|7.5
rbny|NY RED BULLS|the New York Red Bulls|New York Red Bulls|#f4f4f0 #c4152a #c4152a #f4f4f0 plain|us|New York Red Bulls|7.5
nycfc|NYCFC|New York City FC|New York City FC|#7db8e8 #1c2c5e #7db8e8 #1c2c5e plain|us|New York City FC|7.5
portland|PORTLAND|the Portland Timbers|Portland Timbers|#17503f #c9a44a #17503f #17503f plain|us|Portland Timbers|7.5
toronto|TORONTO FC|Toronto FC|Toronto FC|#b81f30 #c8ccd0 #b81f30 #b81f30 plain|us|Toronto FC|7'''.split('\n')}
for r in list(C.values()):   # a name with two spellings fills one column too many
    if len(r)>8: r[6:]=['|'.join(r[6:-1]),r[-1]]
LIST=dict(en='List of English football champions',es='List of Spanish football champions',it='List of Italian football champions',de='List of German football champions',fr='List of French football champions',pt='List of Portuguese football champions',nl='List of Dutch football champions',sc='List of Scottish football champions',ar='List of Argentine football champions',br='List of Brazilian football champions',mx='Mexican')
CUP=dict(en='FA Cup',es='Copa del Rey',it='Coppa Italia',de='DFB-Pokal',fr='Coupe de France')
fame=lambda k:float((C.get(k) or N.get(k) or F[k])[-1])
num=lambda s:int(re.sub(r'\D','',(re.search(r'\d[\d,]*',s) or ['0'])[0]) or 0)
cell=lambda s:re.sub(r'\s*[\(\[†‡*].*','',s).strip()
def find(page,heads,name,col,least=1):
    """value of a column in the row of a club; None if the page has no such table, 0 if the club is not in it"""
    for t in T.tables(page):
        H=[h.split(' / ')[0] if ' / ' in h and 'Titles' not in h else h for h in t['head']]
        if len(t['rows'])<least or [h for h in heads if not any(re.fullmatch(h,x) for x in H)]: continue
        j=next(i for i,x in enumerate(H) if re.fullmatch(heads[0],x));c=next(i for i,x in enumerate(H) if re.fullmatch(col,x))
        for r in t['rows']:
            if re.fullmatch(name,cell(r[j])): return num(r[c])
        return 0
    return None
def base(k,p):
    """founded, stadium and city from the infobox"""
    b=infobox(clean(S.read('w',p)));y=re.search(r'(1[89]\d\d|20[0-2]\d)',re.sub(r'\{\{nowrap\|','',flat(b.get('founded') or b.get('foundeddate') or b.get('established') or '')));c=[num(x) for x in re.findall(r'\d{1,3},\d{3}|\d{5,6}',flat(b.get('capacity','')))]
    return dict(since=int(y[1]) if y else None,cap=max(c) if c and max(c)>9000 and len(set(c))==1 else None)
def club(k):
    r=C[k];n=r[6];v=base(k,r[3]);lg=r[5];rec='European Cup and UEFA Champions League records and statistics'
    if lg=='us':
        t=next(t for t in T.tables('Major League Soccer records and statistics') if t['head'][0]=='Team' and t['head'][1]=='Seasons' and len(t['rows'])>20);g=lambda s:next(i for i,h in enumerate(t['head']) if re.search(s,h));q=next(x for x in t['rows'] if re.fullmatch(n,cell(x[0])))
        v.update(mc=num(q[g('MLS C')]),ss=num(q[g('/ SS')]),uo=num(q[g('USOC')]),se=num(q[1]));return v
    if lg in('ar','br','mx'): v['lib']=find('List of Copa Libertadores finals',['Club','Titles','Runners-up'],n,'Titles',20) if lg!='mx' else None
    else:
        a,b=(find('List of European Cup and UEFA Champions League finals',['Club','Title\\(s\\)','Runners-up'],n,c,20) for c in('Title\\(s\\)','Runners-up'));v.update(uc=a,uf=a+b if None not in(a,b) else None,el=find('UEFA Europa League',['Club','Winners','Years won'],n,'Winners',20),sc=find('List of UEFA Super Cup matches',['Club','Winners','Years won'],n,'Winners',20),uw=find(rec,['Club','Seasons','Pld','W'],n,'W',15) or None,us=find(rec,['Club','Seasons','Pld','W'],n,'Seasons',15) or None)
        if lg in CUP: v['cu']=find(CUP[lg],['Club','Win(ner)?s'],n,'Win(ner)?s',14)
    v['cw']=find('FIFA Club World Cup',['Club','Titles','Years won'],n,'Titles',20);v['bo']=find("Ballon d'Or",['Club','Players','Wins'],n,'Wins',15);v['gs']=find('European Golden Shoe',['Club','Total','Players'],n,'Total',20)
    if lg=='mx': v['lg']=find('Liga MX',['Club','(Winners?|Champions|Titles)','Runners?-up'],n,'(Winners?|Champions|Titles)',7);v['cc']=find('CONCACAF Champions Cup',['Club','(Winners?|Champions|Titles)','Runners?-up'],n,'(Winners?|Champions|Titles)',7)
    if lg!='mx': v['lg']=find(LIST[lg],['Club','(Winners?|Champions|Titles)','Runners?-up'],n,'(Winners?|Champions|Titles)',7)
    for x in('lg',):
        if v.get(x)==0: v[x]=None   # every club here has won its league or the name was not found: no guess
    if k in('leverkusen','leicester','sevilla') and v['lg'] is None: v['lg']=1
    return v
# ---------- national teams: key|name|name in the lists|kit|continental cup|fame
N={l.split('|')[0]:l.split('|') for l in '''n_br|BRAZIL|Brazil|br|co|10
n_ar|ARGENTINA|Argentina|ar|co|10
n_de|GERMANY|Germany|de|eu|9.5
n_it|ITALY|Italy|it|eu|9
n_fr|FRANCE|France|fr|eu|9.5
n_es|SPAIN|Spain|es|eu|9.5
n_en|ENGLAND|England|gb-eng|eu|9.5
n_nl|NETHERLANDS|Netherlands|nl|eu|8.5
n_pt|PORTUGAL|Portugal|pt|eu|9
n_uy|URUGUAY|Uruguay|uy|co|8
n_us|USA|United States|us||10
n_mx|MEXICO|Mexico|mx||9.5
n_be|BELGIUM|Belgium|be|eu|8
n_hr|CROATIA|Croatia|hr|eu|8.5
n_co|COLOMBIA|Colombia|co|co|8.5
n_jp|JAPAN|Japan|jp||8
n_kr|SOUTH KOREA|South Korea|kr||8
n_ma|MOROCCO|Morocco|ma||8.5
n_ng|NIGERIA|Nigeria|ng||8
n_ca|CANADA|Canada|ca||8.5
n_se|SWEDEN|Sweden|se|eu|7.5
n_pl|POLAND|Poland|pl|eu|7.5
n_dk|DENMARK|Denmark|dk|eu|7.5
n_hu|HUNGARY|Hungary|hu|eu|7
n_cl|CHILE|Chile|cl|co|7.5
n_ch|SWITZERLAND|Switzerland|ch|eu|7
n_cm|CAMEROON|Cameroon|cm||7.5
n_gh|GHANA|Ghana|gh||8
n_au|AUSTRALIA|Australia|au||7.5
n_py|PARAGUAY|Paraguay|py|co|7
n_cr|COSTA RICA|Costa Rica|cr||8'''.split('\n')}
from players import KIT
KIT.update(cl='#c4152a #1f3a8f #1f3a8f #ffffff plain',ch='#c4152a #ffffff #ffffff #c4152a plain',gh='#f4f4f0 #17181c #f4f4f0 #f4f4f0 plain',py='#c4152a #ffffff #1f3a8f #1f3a8f stripes')
def nation(k):
    n=N[k][2];Q='FIFA World Cup records and statistics';H=['Team','Part\\.','Pld','W','GF'];g=lambda c:find(Q,H,n,c,60);t=lambda c:find(Q,['Team','Titles','Runners-up','Third place'],n,c,20)
    v=dict(wp=g('Part\\.'),wm=g('Pld'),ww=g('W'),wg=g('GF'))
    if not v['wm']: raise ValueError('nation not in the table '+n)
    a,b=years(Q,n,'Titles'),years(Q,n,'Runners-up');v.update(wt=a,wf=a+b,t4=t('Top 4 total'))
    if N[k][4]: v['ct']=find('UEFA European Championship',['Team','Title\\(s\\)','Runners-up'],n,'Title\\(s\\)',8) if N[k][4]=='eu' else find('Copa América',['Team','Title\\(s\\)','Runners-up'],n,'Title\\(s\\)',8)
    return v
def years(page,n,col):
    return find(page,['Team','Titles','Runners-up','Third place'],n,col,20) or 0
# ---------- US franchises: key|name|full|page|sport|kit|names in the lists|fame
F={l.split('|')[0]:l.split('|') for l in '''lakers|LAKERS|the Lakers|Los Angeles Lakers|nba|#5a2d82 #f5b921 #5a2d82 #f5b921 plain|(Minneapolis / )?Los Angeles Lakers|10
celtics|CELTICS|the Celtics|Boston Celtics|nba|#14713d #ffffff #14713d #ffffff plain|Boston Celtics|10
bulls|BULLS|the Bulls|Chicago Bulls|nba|#b81f30 #17181c #b81f30 #17181c plain|Chicago Bulls|9.5
warriors|WARRIORS|the Warriors|Golden State Warriors|nba|#1f4f9f #f5b921 #1f4f9f #f5b921 plain|.*Golden State Warriors|9.5
sanant|SPURS|the Spurs|San Antonio Spurs|nba|#17181c #c8ccd0 #17181c #17181c plain|San Antonio Spurs|8.5
heat|HEAT|the Heat|Miami Heat|nba|#a01f3c #f29a2e #17181c #17181c plain|Miami Heat|9
knicks|KNICKS|the Knicks|New York Knicks|nba|#1f5fb0 #f0702a #1f5fb0 #ffffff plain|New York Knicks|9.5
sixers|76ERS|the Sixers|Philadelphia 76ers|nba|#1f4f9f #c8202f #1f4f9f #ffffff plain|.*Philadelphia 76ers|8.5
pistons|PISTONS|the Pistons|Detroit Pistons|nba|#c4152a #1f4f9f #c4152a #ffffff plain|.*Detroit Pistons|8
bucks|BUCKS|the Bucks|Milwaukee Bucks|nba|#17503a #eee1c6 #17503a #17503a plain|Milwaukee Bucks|8
cowboys|COWBOYS|the Cowboys|Dallas Cowboys|nfl|#1c2c5e #c8ccd0 #c8ccd0 #1c2c5e plain|Dallas Cowboys|10
steelers|STEELERS|the Steelers|Pittsburgh Steelers|nfl|#17181c #f5b921 #f5b921 #17181c plain|Pittsburgh Steelers|9.5
patriots|PATRIOTS|the Patriots|New England Patriots|nfl|#1c2c5e #c4152a #c8ccd0 #1c2c5e plain|(Boston / )?New England Patriots|9.5
niners|49ERS|the Niners|San Francisco 49ers|nfl|#a5161d #c9a44a #c9a44a #a5161d plain|San Francisco 49ers|9.5
packers|PACKERS|the Packers|Green Bay Packers|nfl|#1f4a38 #f5b921 #f5b921 #ffffff plain|Green Bay Packers|9.5
giants|GIANTS|the Giants|New York Giants|nfl|#1f3a8f #c4152a #c8ccd0 #1f3a8f plain|New York Giants|9
chiefs|CHIEFS|the Chiefs|Kansas City Chiefs|nfl|#c4152a #f5b921 #ffffff #c4152a plain|.*Kansas City Chiefs|10
broncos|BRONCOS|the Broncos|Denver Broncos|nfl|#f0702a #1c2c5e #ffffff #1c2c5e plain|Denver Broncos|9
eagles|EAGLES|the Eagles|Philadelphia Eagles|nfl|#17503f #c8ccd0 #ffffff #17503f plain|Philadelphia Eagles|9.5
raiders|RAIDERS|the Raiders|Las Vegas Raiders|nfl|#17181c #c8ccd0 #c8ccd0 #17181c plain|.*Las Vegas Raiders|9
rams|RAMS|the Rams|Los Angeles Rams|nfl|#1f3a8f #f5b921 #f5b921 #1f3a8f plain|.*Los Angeles Rams|8.5
washington|WASHINGTON|Washington|Washington Commanders|nfl|#5a1a22 #f5b921 #f5b921 #5a1a22 plain|Washington.*|8'''.split('\n')}
def franchise(k):
    r=F[k];n=r[6];v=base(k,r[3]);last=n.split('.*')[-1].split('?')[-1] if k!='washington' else 'Washington.*'
    if r[4]=='nba':
        a=find('List of NBA champions',['Team','Wins','Losses','Apps'],n,'Wins',20);b=find('List of NBA champions',['Team','Wins','Losses','Apps'],n,'Apps',20);v.update(ch=a,fi=b,mv=find('NBA Most Valuable Player',['Awards','Teams','Years'],'x','Awards',20))
        g=lambda p:sum(num(x[0]) for t in T.tables(p) if t['head'][:2]==['Awards','Teams'] for x in t['rows'] if re.search(r[3],x[1]));v.update(mv=g('NBA Most Valuable Player'),fm=g('NBA Finals Most Valuable Player'),am=g('NBA All-Star Game Most Valuable Player'))
    else:
        P='List of Super Bowl champions';H=['Franchise','W','L'];v.update(ch=find(P,H,n,'W',20),fi=find(P,H,n,'Apps\\.',20),pf=find(P,H,n,'PF',20),fm=find('Super Bowl Most Valuable Player',['Team','Total'],last,'Total',12) or None)
        v['mv']=sum(bool(re.search(r[3].split()[-1] if k!='washington' else 'Washington',x[3])) for t in T.tables('AP NFL Most Valuable Player') if t['head'][:4]==['Season','Player','Position','Team'] for x in t['rows'])
    return v
# ---------- derbies: (a, b) -> page, how the two sides are called in the head of the table
DERBY={('barca','real'):('El Clásico','BAR','RMA'),('liverpool','manutd'):('North West Derby','Liverpool','Manchester Uni'),('everton','liverpool'):('Merseyside derby','Everton','Liverpool'),('mancity','manutd'):('Manchester derby','City','United'),('arsenal','spurs'):('North London derby','Arsenal','Spurs'),('inter','milan'):('Milan derby','Inter','Milan'),('lazio','roma'):('Derby della Capitale','Lazio','Roma'),('inter','juve'):("Derby d'Italia",'Inter','Juventus'),('bayern','dortmund'):('Der Klassiker','Bayern','Dortmund'),('boca','river'):('Superclásico','Boca','River'),('atleti','real'):('Madrid derby','Atl','Real'),('celtic','rangers'):('Old Firm','Celtic','Rangers'),('marseille','psg'):('Le Classique','OM','PSG'),('galaxy','lafc'):('El Tráfico','LA ','LAFC')}
def derby(a,b):
    """games won against each other, only if won + drawn + lost gives the number of games"""
    k=tuple(sorted((a,b)));p,x,y=DERBY[k];best=None
    for t in T.tables(p):
        H=t['head'];w=[i for i,h in enumerate(H) if (re.search('win',h,re.I) or h in(x,y)) and 'goals' not in h and not re.match('Home|Away|Other',h)];i=next((i for i in w if x in H[i] and not(x=='LA ' and 'LAFC' in H[i])),None);j=next((i for i in w if y in H[i]),None);d=next((i for i,h in enumerate(H) if h.startswith('Draw')),None);m=next((i for i,h in enumerate(H) if re.match('Matches|Total matches|Played|Games played',h)),None)
        if None in(i,j,d): continue
        for q,r in enumerate(t['rows']):
            if not re.match('Total|All competitions',r[0]) or 'Total (CON' in r[1]: continue
            g=num(r[i])+num(r[j])+num(r[d]);ok=g==num(r[m]) if m is not None else all(num(r[c])==sum(num(z[c]) for z in t['rows'][:q]) for c in(i,j,d))
            if ok and g>9 and (not best or g>best[0]): best=(g,{k[0]:num(r[i]),k[1]:num(r[j])})
    if best: return [best[1][a],best[1][b]]
    raise ValueError('derby table not readable '+p)
def titles(k,w):
    """{year: titles}, from the list of all champions. Only if they add up to the count in the other table"""
    import career
    r=C.get(k) or N.get(k) or F[k];n=r[2] if k in N else r[6];o={}
    pg={'lg':LIST.get(r[5]) if k in C else None,'uc':'List of European Cup and UEFA Champions League finals','wt':'FIFA World Cup records and statistics','ch':'List of NBA champions' if k in F and r[4]=='nba' else 'List of Super Bowl champions'}[w]
    tot=stats(k).get(w);n1={'real':'Real Madrid|Madrid FC','atleti':'Atlético Madrid|Atl[ée]tico Aviación|Athletic Aviación|Atlético Aviación','n_de':'Germany|West Germany','rams':'(Los Angeles|St\\. Louis|Cleveland) Rams','raiders':'(Los Angeles|Oakland|Las Vegas) Raiders'}.get(k,n)
    for t in T.tables(pg):   # best: the column with all winning seasons of a club
        H=t['head'];y=career.col(H,r'^(Winning (seasons|years)|Seasons won|Years? ?(\(s\))? won)$');a=career.col(H,'^(Club|Team|Nation)$')
        if y is None or a is None: continue
        for z in t['rows']:
            if re.fullmatch(n,cell(z[a])):
                q={}
                for m in re.finditer(r'(1[89]\d\d|20\d\d)(\s*[–-]\s*\d{2,4})?',re.sub(r'\([^)]*\)','',z[y])): e=career.end(m[0].replace(' ',''));q[e]=q.get(e,0)+1
                if sum(q.values())==tot: return q
    n=n1
    for t in T.tables(pg):
        H=t['head'];y=career.col(H,r'^Season',r'^Year',r'^Date',r'Season$');c=[i for i,h in enumerate(H) if re.search(r'^(Champions?|Winners?|Winning team)\b|/ (Champions?|Winners?)\b|/ Champion',h)]
        if w=='ch' and k in F and r[4]=='nba': c=[i for i,h in enumerate(H) if re.search('champion$',h)];q=next((i for i,h in enumerate(H) if h=='Result'),None)
        if y is None or not c or len(t['rows'])<9: continue
        if w=='lg' and (len(t['rows'])<14 or re.search('Vice|Runner',H[y])): continue
        for z in t['rows']:
            m=re.search(r'\((\d{4})',z[y]) if H[y].startswith('Date') else None;e=int(m[1])+1 if m else career.end(z[y])
            if e is None: continue
            if w=='ch' and r[4]=='nba':
                m=re.match(r'(\d).(\d)',z[q])
                if not m: continue
                i=c[0] if int(m[1])>int(m[2]) else c[1]
            else: i=c[0]
            if re.fullmatch(n,cell(z[i])): o[e]=o.get(e,0)+1
    if not o or tot is None or sum(o.values())!=tot: raise ValueError(f'{k} {w}: {sum(o.values())} titles by year, {tot} in the table')
    return o
def read(k): return club(k) if k in C else nation(k) if k in N else franchise(k)
def check(old,new,age):
    v=dict(new);good=dict(new)
    for x,a in old.items():
        if a is None: continue
        b=new.get(x);room=dict(wm=9,ww=9,wg=30,uw=16,pf=60).get(x,2)*(1+age)
        if x in('since',):
            if b!=a: v[x]=good[x]=a
        elif x=='cap':
            if b is None or abs(b-a)>.2*a: v[x]=None;good[x]=a
        elif b is None or b<a or b>a+room: v[x]=None;good[x]=a
    return v,good
def stats(k): return dict(S.saved('clubs',k,lambda:read(k),check))
def h2h(a,b):
    if tuple(sorted((a,b))) not in DERBY: return None
    a1,b1=sorted((a,b));q=S.saved('clubs','derby '+a1+' '+b1,lambda:derby(a1,b1),lambda o,n,y:(n,n) if all(0<=n[i]-o[i]<=9*(1+y) for i in(0,1)) else (o,o));return q if a==a1 else q[::-1]
def look(k):
    if k in C: r=C[k];return dict(n=r[1],kit=kit(r[4]),since=S.box('clubs').get(k,{}).get('v',{}).get('since'),**{'from':r[2]})
    if k in N: return dict(n=N[k][1],kit=kit(KIT[N[k][3]]),since=None,**{'from':N[k][2]})
    r=F[k];return dict(n=r[1],kit=kit(r[5]),since=S.box('clubs').get(k,{}).get('v',{}).get('since'),**{'from':r[3]})

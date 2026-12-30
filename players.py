"""Famous footballers: every number is read live from Wikipedia when a reel is made, then checked against the last good reading."""
import json,re,os,datetime
import sources as S
HERE=os.path.dirname(os.path.abspath(__file__))
# key|name on screen|page|flag|shirt|skin 0-5|hair|hair colour|beard|fame 1-10|era (peak decade)|1 = could win the Ballon d'Or, 0 = could not (rules of his time), w = women's game|role
P={l.split('|')[0]:l.split('|') for l in '''pele|PELÉ|Pelé|br|10|5|crop|black||10|1960|0|f
maradona|MARADONA|Diego Maradona|ar|10|2|curlymop|black||10|1980|0|f
messi|MESSI|Lionel Messi|ar|10|1|side|brown|full|10|2010|1|f
ronaldo|RONALDO|Cristiano Ronaldo|pt|7|2|quiff|black||10|2010|1|f
r9|R9 RONALDO|Ronaldo (Brazilian footballer)|br|9|3|wedge|black||9.5|2000|1|f
cruyff|CRUYFF|Johan Cruyff|nl|14|0|long70|brown||9|1970|1|f
vanbasten|VAN BASTEN|Marco van Basten|nl|9|0|side|brown||8|1980|1|f
zidane|ZIDANE|Zinedine Zidane|fr|10|1|bald|brown|stubble|9.5|2000|1|m
ronaldinho|RONALDINHO|Ronaldinho|br|10|3|ponytail|black||9.5|2000|1|f
beckenbauer|BECKENBAUER|Franz Beckenbauer|de|5|0|wavy|brown||8|1970|1|d
platini|PLATINI|Michel Platini|fr|10|0|curly|brown||7.5|1980|1|m
eusebio|EUSÉBIO|Eusébio|pt|10|5|crop|black||8|1960|1|f
puskas|PUSKÁS|Ferenc Puskás|hu|10|0|slick|black||8|1950|1|f
distefano|DI STÉFANO|Alfredo Di Stéfano|ar|9|0|receding|brown||7.5|1950|1|f
muller|GERD MÜLLER|Gerd Müller|de|13|0|shaggy|black||8|1970|1|f
garrincha|GARRINCHA|Garrincha|br|7|4|crop|black||7.5|1960|0|f
best|GEORGE BEST|George Best|nir|7|0|long70|black|full|8|1960|1|f
charlton|BOBBY CHARLTON|Bobby Charlton|gb-eng|9|0|receding|blond||7|1960|1|m
baggio|BAGGIO|Roberto Baggio|it|10|1|ponytail|brown|goatee|8.5|1990|1|f
maldini|MALDINI|Paolo Maldini|it|3|1|shoulder|brown|stubble|8.5|1990|1|d
matthaus|MATTHÄUS|Lothar Matthäus|de|10|0|curly|brown||7.5|1990|1|m
gullit|GULLIT|Ruud Gullit|nl|10|4|dreads|black|moustache|8|1980|1|f
rijkaard|RIJKAARD|Frank Rijkaard|nl|17|4|curlymop|black|moustache|7|1980|1|m
romario|ROMÁRIO|Romário|br|11|3|crop|black||8|1990|0|f
rivaldo|RIVALDO|Rivaldo|br|10|3|crop|black|goatee|8|1990|1|f
kaka|KAKÁ|Kaká|br|8|1|side|brown||8.5|2000|1|m
henry|HENRY|Thierry Henry|fr|12|4|bald|black|goatee|9|2000|1|f
shearer|SHEARER|Alan Shearer|gb-eng|9|0|crop|brown||7.5|1990|1|f
cantona|CANTONA|Eric Cantona|fr|7|1|crop|black|stubble|8|1990|1|f
bergkamp|BERGKAMP|Dennis Bergkamp|nl|8|0|crop|blond||8|1990|1|f
batistuta|BATISTUTA|Gabriel Batistuta|ar|9|1|shoulder|blond|stubble|8|1990|1|f
shevchenko|SHEVCHENKO|Andriy Shevchenko|ua|7|0|side|blond||7.5|2000|1|f
raul|RAÚL|Raúl (footballer)|es|7|1|curly|black||8|2000|1|f
figo|FIGO|Luís Figo|pt|7|1|slick|black|stubble|8|2000|1|m
beckham|BECKHAM|David Beckham|gb-eng|7|0|mohawk|blond|stubble|9|2000|1|m
xavi|XAVI|Xavi Hernández|es|8|1|side|black||8|2010|1|m
iniesta|INIESTA|Andrés Iniesta|es|6|0|bald|brown||8.5|2010|1|m
ibra|IBRAHIMOVIĆ|Zlatan Ibrahimović|se|10|1|bun|black|goatee|9|2010|1|f
lewa|LEWANDOWSKI|Robert Lewandowski|pl|9|0|side|brown|stubble|8.5|2010|1|f
suarez|SUÁREZ|Luis Alberto Suárez|uy|9|1|side|black|stubble|8.5|2010|1|f
neymar|NEYMAR|Neymar|br|10|2|mohawk|black|goatee|9.5|2010|1|f
mbappe|MBAPPÉ|Kylian Mbappé|fr|10|4|crop|black||9.5|2020|1|f
haaland|HAALAND|Erling Haaland|no|9|0|bun|blond||9|2020|1|f
modric|MODRIĆ|Luka Modrić|hr|10|0|shoulder|blond||8.5|2010|1|m
salah|SALAH|Mohamed Salah|eg|10|3|curlymop|black|full|9|2010|1|f
benzema|BENZEMA|Karim Benzema|fr|19|2|bald|black|full|8.5|2010|1|f
rooney|ROONEY|Wayne Rooney|gb-eng|10|0|crop|brown|stubble|8.5|2010|1|f
drogba|DROGBA|Didier Drogba|ci|11|5|shoulder|black|goatee|8.5|2000|1|f
etoo|ETO'O|Samuel Eto'o|cm|9|5|bald|black||8.5|2000|1|f
weah|WEAH|George Weah|lr|14|5|crop|black||7.5|1990|1|f
robben|ROBBEN|Arjen Robben|nl|11|0|bald|blond||8.5|2010|1|f
lineker|LINEKER|Gary Lineker|gb-eng|10|0|side|black||7|1980|1|f
klose|KLOSE|Miroslav Klose|de|11|0|crop|brown||8|2000|1|f
delpiero|DEL PIERO|Alessandro Del Piero|it|7|1|curly|black|stubble|8|2000|1|f
totti|TOTTI|Francesco Totti|it|10|1|shoulder|blond|stubble|8|2000|1|f
zico|ZICO|Zico (footballer)|br|10|1|curly|blond||7.5|1980|0|m
klinsmann|KLINSMANN|Jürgen Klinsmann|de|18|0|shaggy|blond||7.5|1990|1|f
kane|HARRY KANE|Harry Kane|gb-eng|9|0|side|blond|stubble|8.5|2020|1|f
bale|BALE|Gareth Bale|gb-wls|11|0|bun|brown|stubble|8|2010|1|f
debruyne|DE BRUYNE|Kevin De Bruyne|be|7|0|crop|ginger|stubble|8.5|2010|1|m
hazard|HAZARD|Eden Hazard|be|10|1|crop|black|stubble|8|2010|1|f
aguero|AGÜERO|Sergio Agüero|ar|11|2|mohawk|black|stubble|8|2010|1|f
villa|DAVID VILLA|David Villa|es|7|1|quiff|black|goatee|7.5|2010|1|f
torres|TORRES|Fernando Torres|es|9|0|side|blond||8|2000|1|f
gerrard|GERRARD|Steven Gerrard|gb-eng|4|0|crop|brown||8.5|2000|1|m
lampard|LAMPARD|Frank Lampard|gb-eng|8|0|side|brown||8|2000|1|m
pirlo|PIRLO|Andrea Pirlo|it|21|1|shoulder|brown|full|8.5|2000|1|m
ramos|SERGIO RAMOS|Sergio Ramos|es|15|1|side|brown|full|8.5|2010|1|d
yamal|YAMAL|Lamine Yamal|es|19|3|curlymop|black||9.5|2020|1|f
bellingham|BELLINGHAM|Jude Bellingham|gb-eng|10|3|crop|black||9|2020|1|m
vini|VINÍCIUS JR|Vinícius Júnior|br|7|5|crop|black||9|2020|1|f
rodri|RODRI|Rodri (footballer, born 1996)|es|16|1|side|brown|stubble|8|2020|1|m
saka|SAKA|Bukayo Saka|gb-eng|7|5|crop|black||8.5|2020|1|f
palmer|COLE PALMER|Cole Palmer|gb-eng|10|1|crop|brown||8|2020|1|f
foden|FODEN|Phil Foden|gb-eng|11|0|crop|brown||8|2020|1|f
pedri|PEDRI|Pedri|es|8|1|curly|brown||8|2020|1|m
wirtz|WIRTZ|Florian Wirtz|de|17|0|side|brown||8|2020|1|m
musiala|MUSIALA|Jamal Musiala|de|10|3|curly|black||8|2020|1|m
dembele|DEMBÉLÉ|Ousmane Dembélé|fr|7|5|crop|black|stubble|8.5|2020|1|f
raphinha|RAPHINHA|Raphinha|br|11|2|wavy|black|stubble|8.5|2020|1|f
lautaro|LAUTARO|Lautaro Martínez|ar|22|1|crop|black|stubble|8|2020|1|f
alvarez|J. ÁLVAREZ|Julián Alvarez|ar|9|1|side|brown||8|2020|1|f
pulisic|PULISIC|Christian Pulisic|us|10|0|side|brown||9.5|2020|1|f
mckennie|MCKENNIE|Weston McKennie|us|8|3|curly|black|goatee|8|2020|1|m
son|SON|Son Heung-min|kr|7|1|side|black||8.5|2010|1|f
mane|MANÉ|Sadio Mané|sn|10|5|crop|black||8.5|2010|1|f
vandijk|VAN DIJK|Virgil van Dijk|nl|4|3|bun|black|full|8.5|2010|1|d
neuer|NEUER|Manuel Neuer|de|1|0|side|blond||8.5|2010|1|g
griezmann|GRIEZMANN|Antoine Griezmann|fr|7|0|wavy|blond|stubble|8.5|2010|1|f
pogba|POGBA|Paul Pogba|fr|6|5|mohawk|black|goatee|8.5|2010|1|m
kante|KANTÉ|N'Golo Kanté|fr|13|5|bald|black||8.5|2010|1|m
dimaria|DI MARÍA|Ángel Di María|ar|11|1|crop|black||8.5|2010|1|f
kroos|KROOS|Toni Kroos|de|8|0|side|blond||8.5|2010|1|m
tmuller|THOMAS MÜLLER|Thomas Müller|de|13|0|side|brown||8.5|2010|1|f
marcelo|MARCELO|Marcelo (footballer, born 1988)|br|12|3|afro|black||8|2010|1|d
cavani|CAVANI|Edinson Cavani|uy|21|1|shoulder|black|stubble|8|2010|1|f
falcao|FALCAO|Radamel Falcao|co|9|1|shoulder|brown|full|7.5|2010|1|f
james|JAMES|James Rodríguez|co|10|1|side|brown||8.5|2010|1|m
vanpersie|VAN PERSIE|Robin van Persie|nl|9|1|side|brown||8|2010|1|f
vannistel|VAN NISTELROOY|Ruud van Nistelrooy|nl|9|0|side|brown||7.5|2000|1|f
sneijder|SNEIJDER|Wesley Sneijder|nl|10|0|crop|brown|stubble|7.5|2010|1|m
scholes|SCHOLES|Paul Scholes|gb-eng|18|0|crop|ginger||8|2000|1|m
keane|ROY KEANE|Roy Keane|ie|6|0|crop|black|stubble|8|1990|1|m
schmeichel|SCHMEICHEL|Peter Schmeichel|dk|1|0|crop|blond||7.5|1990|1|g
buffon|BUFFON|Gianluigi Buffon|it|1|1|shoulder|black|stubble|8.5|2000|1|g
casillas|CASILLAS|Iker Casillas|es|1|1|side|brown|stubble|8.5|2000|1|g
yashin|YASHIN|Lev Yashin|su|1|0|slick|black||8|1960|1|g
cech|ČECH|Petr Čech|cz|1|0|crop|brown||8|2000|1|g
kahn|KAHN|Oliver Kahn|de|1|0|side|blond||8|2000|1|g
cafu|CAFU|Cafu|br|2|4|crop|black||8|2000|1|d
rcarlos|ROBERTO CARLOS|Roberto Carlos (footballer)|br|6|3|bald|black||8.5|2000|1|d
puyol|PUYOL|Carles Puyol|es|5|0|long70|brown||8|2000|1|d
busquets|BUSQUETS|Sergio Busquets|es|5|1|crop|black|stubble|8|2010|1|m
lahm|LAHM|Philipp Lahm|de|16|0|crop|brown||8|2010|1|d
schweini|SCHWEINSTEIGER|Bastian Schweinsteiger|de|7|0|side|blond||8|2010|1|m
ballack|BALLACK|Michael Ballack|de|13|0|curly|black||7.5|2000|1|m
nedved|NEDVĚD|Pavel Nedvěd|cz|11|0|long70|blond||8|2000|1|m
owen|OWEN|Michael Owen|gb-eng|10|0|crop|brown||8|2000|1|f
stoichkov|STOICHKOV|Hristo Stoichkov|bg|8|1|crop|black|stubble|7.5|1990|1|f
lukaku|LUKAKU|Romelu Lukaku|be|10|5|crop|black|full|8|2010|1|f
auba|AUBAMEYANG|Pierre-Emerick Aubameyang|ga|9|4|mohawk|black|goatee|8|2010|1|f
mahrez|MAHREZ|Riyad Mahrez|dz|7|2|crop|black|stubble|8|2010|1|f
hakimi|HAKIMI|Achraf Hakimi|ma|2|3|crop|black|goatee|8.5|2020|1|d
vardy|VARDY|Jamie Vardy|gb-eng|9|0|quiff|black||8.5|2010|1|f
donovan|DONOVAN|Landon Donovan|us|10|0|receding|brown||9|2000|1|f
dempsey|DEMPSEY|Clint Dempsey|us|8|0|crop|brown|stubble|9|2010|1|f
thoward|TIM HOWARD|Tim Howard|us|1|2|bald|black|full|8.5|2010|1|g
hsanchez|HUGO SÁNCHEZ|Hugo Sánchez|mx|9|2|curly|black||8|1980|0|f
chicharito|CHICHARITO|Javier Hernández (footballer, born 1988)|mx|14|1|side|brown||8|2010|1|f
marquez|MÁRQUEZ|Rafael Márquez|mx|4|1|shoulder|black|stubble|7.5|2000|1|d
valderrama|VALDERRAMA|Carlos Valderrama|co|10|2|afro|blond|moustache|8.5|1990|0|m
dalglish|DALGLISH|Kenny Dalglish|gb-sct|7|0|side|blond||7.5|1980|1|f
rush|IAN RUSH|Ian Rush|gb-wls|9|0|side|black|moustache|7.5|1980|1|f
inzaghi|INZAGHI|Filippo Inzaghi|it|9|1|side|black||7.5|2000|1|f
zanetti|ZANETTI|Javier Zanetti|ar|4|1|side|black||7.5|2000|1|d
fontaine|FONTAINE|Just Fontaine|fr|17|1|slick|black||8|1950|1|f
kocsis|KOCSIS|Sándor Kocsis|hu|8|0|slick|black||7|1950|1|f
gyokeres|GYÖKERES|Viktor Gyökeres|se|17|0|crop|blond|stubble|8|2020|1|f
isak|ISAK|Alexander Isak|se|9|4|crop|black||8|2020|1|f
navas|NAVAS|Keylor Navas|cr|1|1|slick|black|stubble|7.5|2010|1|g
okocha|OKOCHA|Jay-Jay Okocha|ng|10|5|crop|black||8|1990|1|m
baresi|BARESI|Franco Baresi|it|6|0|receding|brown||7.5|1980|1|d
cannavaro|CANNAVARO|Fabio Cannavaro|it|5|1|crop|brown||8|2000|1|d
jairzinho|JAIRZINHO|Jairzinho|br|7|5|afro|black||8|1970|0|f
socrates|SÓCRATES|Sócrates|br|8|1|curly|black|full|8|1980|0|m
bebeto|BEBETO|Bebeto|br|7|2|crop|black||7.5|1990|0|f
kempes|KEMPES|Mario Kempes|ar|10|1|long70|black||7.5|1970|0|f
forlan|FORLÁN|Diego Forlán|uy|10|1|shoulder|blond||8|2010|1|f
valverde|VALVERDE|Federico Valverde|uy|8|1|side|brown||8|2020|1|m
rice|DECLAN RICE|Declan Rice|gb-eng|4|0|side|brown|stubble|8|2020|1|m
marta|MARTA|Marta (footballer)|br|10|2|ponytail|black||9|2010|w|f
amorgan|ALEX MORGAN|Alex Morgan|us|13|0|ponytail|brown||9.5|2010|w|f
putellas|PUTELLAS|Alexia Putellas|es|11|1|ponytail|brown||8.5|2020|w|m
bonmati|BONMATÍ|Aitana Bonmatí|es|6|1|bun|brown||8.5|2020|w|m
hamm|MIA HAMM|Mia Hamm|us|9|1|ponytail|brown||9|1990|w|f
wambach|WAMBACH|Abby Wambach|us|20|0|crop|blond||9|2010|w|f
rapinoe|RAPINOE|Megan Rapinoe|us|15|0|side|blond||9|2010|w|f
sinclair|SINCLAIR|Christine Sinclair|ca|12|0|ponytail|brown||8|2010|w|f
lloyd|CARLI LLOYD|Carli Lloyd|us|10|0|ponytail|brown||8.5|2010|w|m
kerr|SAM KERR|Sam Kerr|au|20|1|ponytail|black||8.5|2020|w|f
hegerberg|HEGERBERG|Ada Hegerberg|no|14|0|bun|blond||8|2010|w|f
prinz|PRINZ|Birgit Prinz|de|9|0|ponytail|blond||7.5|2000|w|f
rodman|TRINITY RODMAN|Trinity Rodman|us|20|3|braids|black||8.5|2020|w|f
sophia|SOPHIA WILSON|Sophia Wilson|us|11|2|ponytail|black||8|2020|w|f
renard|RENARD|Wendie Renard|fr|3|5|braids|black||7.5|2010|w|d
miedema|MIEDEMA|Vivianne Miedema|nl|9|0|ponytail|blond||8|2010|w|f
llilly|KRISTINE LILLY|Kristine Lilly|us|13|0|ponytail|brown||8|1990|w|m
akers|AKERS|Michelle Akers|us|10|0|curly|brown||8.5|1990|w|f
bronze|LUCY BRONZE|Lucy Bronze|gb-eng|2|0|ponytail|brown||8|2020|w|d
sawa|SAWA|Homare Sawa|jp|10|1|ponytail|black||8|2010|w|m
formiga|FORMIGA|Formiga (footballer, born 1978)|br|8|4|curly|black||7.5|2000|w|m
lavelle|LAVELLE|Rose Lavelle|us|16|0|ponytail|brown||8|2020|w|m
chastain|CHASTAIN|Brandi Chastain|us|6|0|ponytail|blond||8.5|1990|w|d
horan|HORAN|Lindsey Horan|us|10|0|ponytail|blond||8|2020|w|m
swanson|SWANSON|Mallory Swanson|us|9|0|ponytail|blond||8|2020|w|f'''.split('\n')}
def clean(s):
    s=re.sub(r'<!--.*?-->','',s,flags=re.S);s=re.sub(r'<ref[^>]*/>','',s);s=re.sub(r'<ref.*?</ref>','',s,flags=re.S)
    return s
def flat(s): return re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',s)
n=lambda s:(lambda m:int(m[0]) if m else 0)(re.search(r'\d+',re.sub(r'[,(){}\'+]|&nbsp;|<[^>]*>','',flat(s or ''))))
def box(w):
    w=re.sub(r'[ \t]+\|\s*(?=(?:national|total|youth)?_?(?:caps|goals|team|clubs|years)\d*\s*=)','\n| ',w)
    i=w.lower().find('{{infobox football biography');d=0;j=i
    while j<len(w):
        if w[j:j+2]=='{{': d+=1;j+=2;continue
        if w[j:j+2]=='}}':
            d-=1;j+=2
            if not d: break
            continue
        j+=1
    return {m[1].strip().lower().replace('_',''):m[2].strip() for m in re.finditer(r'^\s*\|\s*([\w]+)\s*=[ \t]*(.*)$',re.sub(r'\n(?!\s*\|)',' ',w[i:j]).replace(' | caps',"\n| caps").replace(' | goals',"\n| goals").replace('| goals','\n| goals').replace('| caps','\n| caps').replace('| nationalgoals','\n| nationalgoals').replace('| nationalcaps','\n| nationalcaps').replace('| nationalteam','\n| nationalteam'),flags=re.M)}
def span(s):
    """how many titles a line of years holds: 1958, 1962, 1970 -> 3; 2005-06, 2008-09 -> 2"""
    s=re.sub(r'\{\{[^{}]*\}\}','',flat(s));s=re.sub(r'\((?:shared|record|with)[^)]*\)','',s,flags=re.I);return len(re.findall(r'(?<![\d–/-])(?:19|20)\d\d(?:\s*[–/-]\s*(?:\d{4}|\d\d))?',s))
WC=r'^(FIFA )?(Women.s )?World Cup$';UC=r'^(UEFA )?(Women.s )?(Champions League|European Cup|Cup(?= *$)(?<=omen.s Cup))(\s*/\s*(UEFA )?(Champions League|European Cup))?$';CO=r'^(UEFA )?(European Championship|Euro\b)|^CONCACAF Gold Cup|^(AFC )?Asian Cup|^UEFA (European )?Women.s (Championship|Euro)|^Copa Am[eé]rica|^South American Championship|^(CAF )?Africa(n)? Cup of Nations|^African Cup'
LG=r'^(La Liga|Soviet Top League|Danish (1st|Super)|Liga MX$|Czechoslovak First League$|Czech Republic Football League|Campeonato Profesional|Liberian Premier League|Qatar Stars League|Chinese Super League|Scottish Division One|Serbian SuperLiga|Bolivian Prim|Brazilian Série A|Primera Divisi[oó]n|Primera División|Serie A|Bundesliga|Premier League|Football League First Division|First Division|Ligue 1|French Division 1|Division 1|Eredivisie|Primeira Liga|Primeira Divisão|Belgian (First|Pro)|Nemzeti|Hungarian|Allsvenskan|Ekstraklasa|Ukrainian|Vyshcha Liha|Süper Lig|Austrian|Swiss Super|Egyptian|Scottish Premier|Campeonato Brasileiro Série A|Campeonato Brasileiro$|Taça Brasil|Torneio Roberto Gomes|Argentine Primera|Major League|MLS Cup|NASL|North American Soccer|Colombian|Categoría Primera A|Saudi Pro|Croatian|Prva HNL|Bosnian|Liga I|Greek|Super League Greece|Alpha Ethniki|A Group|Parva|Bulgarian|Uzbek|Uruguayan Primera|J1 League|Russian Premier|Bundesliga \(Austria\)|Chilean)'
def honours(w):
    i=[m.start() for m in re.finditer(r'^==+\s*(?:Honou?rs.*|Career honou?rs.*|Titles.*)==+\s*$',w,flags=re.M)]
    if not i: return {}
    t=w[i[0]:];m=re.search(r'\n==[^=].*?==\s*\n',t[5:]);t=t[:m.start()+5] if m else t;o=dict(wc=0,uc=0,co=0,lg=0,bo=0,ol=0);L=[];solo=False;kid=False;TR_=[]
    for l in t.split('\n'):
        if not l.startswith('*'):
            if re.match(r"\s*(?:'''|=+|;)\s*(?:Individual|Personal|Records|Manager|Coach|As (?:a )?(?:manager|coach)|Head coach|Assistant|Executive|President|Orders|Performance)",l,re.I): solo=True
            if re.match(r"\s*(?:'''|=+|;)",l): kid=bool(re.search(r'U-?\s?\d\d|under|youth|olympic|\bB\b',flat(l),re.I))
            continue
        s=flat(re.sub(r"'''?|\{\{(?:nowrap|small)\|",'',l.lstrip('* '))).strip()
        if re.search(r'runner|third|fourth|4th|3rd|semi|conference|second place|silver|bronze|finalist|under-|U-?\d\d|youth|olympic',s.split(':')[0],re.I): continue
        s=re.sub(r'^\d+\s*[x×]\s+(?:U\.S\. )?','',s);k,_,v=s.partition(':');k=re.sub(r'\s*\(.*?\)|\{\{.*?\}\}','',k).strip();k=re.sub(r' champions?$','',k);c=span(re.split(r';|runner[- ]?up|runners|fourth|third|bronze|silver|semi',v,flags=re.I)[0])
        if not c: continue
        L.append((k,c))
        for q,r in(('wc',WC),('uc',UC),('co',CO),('lg',LG)):
            if not solo and not(kid and q in('wc','co')) and re.search(r,k) and not re.search(r'beach|futsal',k,re.I) and not(q=='lg' and re.search(r'cup|trophy',k,re.I) and not re.match('MLS Cup',k)): o[q]+=c;TR_.append((q,k,c))
        if solo and re.match(r"(FIFA )?Ballon d'Or$",k.replace('’',"'")): o['bo']+=c
    o['_']=L;o['_t']=[(q,k,c0) for q,k,c0 in TR_];return o

# ---------- looks
KIT=dict(br='#f7d417 #0d7a3e #1f4fa3 #ffffff plain',ar='#8ec5ea #ffffff #15161c #ffffff stripes',pt='#b3142b #0d5a35 #0d5a35 #b3142b plain',nl='#f07a1c #ffffff #ffffff #f07a1c plain',fr='#1f3a8f #ffffff #ffffff #c8202f plain',de='#f4f4f0 #17181c #17181c #f4f4f0 plain',hu='#b8202c #ffffff #ffffff #1f7a45 plain',nir='#1f7a45 #ffffff #ffffff #1f7a45 plain',it='#2456b0 #ffffff #ffffff #2456b0 plain',ua='#f5d21f #2456b0 #f5d21f #f5d21f plain',es='#c4152a #f5c518 #1c2c5e #1c2c5e plain',se='#f5d21f #1f4f9f #1f4f9f #f5d21f plain',pl='#f4f4f0 #c8202f #c8202f #f4f4f0 plain',uy='#7dbbe6 #17181c #17181c #17181c plain',no='#c4152a #1c2c5e #f4f4f0 #1c2c5e plain',hr='#d42434 #ffffff #ffffff #1f4f9f hoops',eg='#c4152a #ffffff #ffffff #17181c plain',ci='#f08a1c #ffffff #f08a1c #f08a1c plain',cm='#167a48 #f5d21f #c4152a #f5d21f plain',lr='#c8202f #ffffff #1f3a8f #ffffff plain',be='#b8202c #f5d21f #17181c #b8202c plain',us='#f4f4f0 #1c2c5e #1c2c5e #f4f4f0 pin',kr='#d0293a #17181c #17181c #d0293a plain',sn='#f4f4f0 #167a48 #f4f4f0 #f4f4f0 plain',co='#f5d21f #1f3a8f #1f3a8f #c8202f plain',ie='#1f8a4c #ffffff #ffffff #1f8a4c plain',dk='#c4152a #ffffff #ffffff #c4152a plain',su='#17181c #ffffff #17181c #17181c plain',cz='#c4152a #ffffff #ffffff #1f3a8f plain',bg='#f4f4f0 #167a48 #167a48 #c4152a plain',ga='#f5d21f #1f8a4c #1f4f9f #f5d21f plain',dz='#f4f4f0 #167a48 #f4f4f0 #f4f4f0 plain',ma='#b3142b #0d5a35 #0d5a35 #b3142b plain',mx='#167a48 #ffffff #ffffff #c4152a plain',cr='#c4152a #1f3a8f #1f3a8f #ffffff plain',ng='#1f9a55 #ffffff #1f9a55 #1f9a55 plain',ca='#c4152a #ffffff #c4152a #c4152a plain',au='#f5c518 #167a48 #167a48 #f5c518 plain',jp='#1f3a9f #ffffff #ffffff #1f3a9f plain')
KIT.update({'gb-eng':'#f4f4f0 #1c2c5e #1c2c5e #f4f4f0 plain','gb-sct':'#1c2c5e #ffffff #ffffff #c4152a plain','gb-wls':'#c4152a #ffffff #c4152a #c4152a plain'})
GK='#1f7a5a #17181c #17181c #1f7a5a plain'
COUNTRY=dict(br='Brazil',ar='Argentina',pt='Portugal',nl='Netherlands',fr='France',de='Germany',hu='Hungary',nir='Northern Ireland',it='Italy',ua='Ukraine',es='Spain',se='Sweden',pl='Poland',uy='Uruguay',no='Norway',hr='Croatia',eg='Egypt',ci='Ivory Coast',cm='Cameroon',lr='Liberia',be='Belgium',us='United States',kr='South Korea',sn='Senegal',co='Colombia',ie='Ireland',dk='Denmark',su='Soviet Union',cz='Czech Republic',bg='Bulgaria',ga='Gabon',dz='Algeria',ma='Morocco',mx='Mexico',cr='Costa Rica',ng='Nigeria',ca='Canada',au='Australia',jp='Japan')
COUNTRY.update({'gb-eng':'England','gb-sct':'Scotland','gb-wls':'Wales'})
SHORT=set('messi maradona dimaria lahm marta romario aguero yamal bonmati kocsis muller sneijder scholes pedri lavelle'.split());TALL=set('ibra haaland drogba vandijk neuer schmeichel cech yashin kahn casillas buffon lukaku ballack vanbasten kane weah gullit wambach renard isak navas rodri kahn thoward'.split());STRONG=set('ronaldo r9 rooney benzema shearer batistuta ramos etoo henry pogba roberto rcarlos keane drogba gyokeres'.split())
def kit(s): a,b,c,k,p=s.split();return dict(a=a,b=b,s=c,k=k,p=p)
FULL=dict(r9='Ronaldo Nazário',raul='Raúl',zico='Zico',marcelo='Marcelo',chicharito='Javier Hernández',rcarlos='Roberto Carlos',rodri='Rodri',marta='Marta',formiga='Formiga')
def look(k):
    p=P[k];return dict(n=p[1],full=FULL.get(k,re.sub(r'\s*\(.*','',p[2])),no=p[4],kit=kit(GK if p[12]=='g' else KIT[p[3]]),sk=int(p[5]),hair=p[6],hc=p[7],beard=p[8],sport='soccer',build='short' if k in SHORT else 'tall' if k in TALL else 'strong' if k in STRONG else 'lean',role=p[12],f='w' if p[11]=='w' else 'm')
woman=lambda k:P[k][11]=='w'
fame=lambda k:float(P[k][9])
# ---------- one player, read from his page
MISC=r'U-?\d\d|under|\bB\b|olympic|youth|\bXI\b|amateur|Catalonia|Basque|League|Schoolboy|Guanabara|Paulista|Andalusia|Castile|Asturias|beach|futsal|\b\d\d$|Rio de Janeiro|São Paulo|Unified'
def years(s):
    s=re.sub(r'\{\{[^{}]*\}\}','',flat(s or ''));m=re.findall(r'(?:19|20)\d\d',s);return (int(m[0]),int(m[1]) if len(m)>1 else (None if re.search(r'[–-]\s*(present)?\s*$',s) else int(m[0]))) if m else None
def height(s):
    s=s.replace('&nbsp;',' ');m=re.search(r'm\s*=\s*(\d\.\d+)',s) or re.search(r'(\d\.\d\d?)\s*m\b',s) or re.search(r'(\d\.\d\d?)\s*\|\s*m\b',s)
    if m: return float(m[1])
    m=re.search(r'cm\s*=\s*(\d{3})',s) or re.search(r'(\d{3})\s*\|?\s*cm',s)
    if m: return int(m[1])/100
    m=re.search(r'(?:ft|feet)\s*=\s*(\d).*?in\s*=\s*([\d.]+)',s) or re.search(r'(\d)\s*(?:\|\s*ft|ft|feet)\s*\|?\s*([\d.]+)',s) or re.search(r'(\d)\|ft\|([\d.]+)\|in',s) or re.search(r'height\|(\d)\|([\d.]+)',s)
    return round(int(m[1])*.3048+float(m[2])*.0254,2) if m else None
def born(w):
    m=re.search(r'birth[ _]date[^|]*?(?:\|\s*(?:df|mf)\s*=\s*\w+\s*)*\|\s*(\d{4})\s*\|\s*(\d+)\s*\|\s*(\d+)',w,re.I);return [int(m[1]),int(m[2]),int(m[3])] if m else None
def club(s):
    s=re.sub(r'\{\{[^{}]*\}\}|\'\'+|→|&nbsp;|\(loan\)|<[^>]*>',' ',flat(s));return re.sub(r'\s+',' ',s).strip(' *†')
def ogold(w):
    m=re.search(r'\n==+ *(?:Honou?rs|Career honou?rs)[^\n]*',w)
    for l in w[m.end():].split('\n') if m else ():
        t=flat(l).lstrip('* ')
        if re.match(r"(\d ?x )?('')*(Summer )?Olympic(s| Games)? gold|(\d ?x )?Gold medal[^:]*Olympic|(Summer )?Olympic(s| Games| Gold Medal)?s?( \(\d\))?:",t,re.I) and not re.search('silver|bronze|under|runner',t.split(':')[0],re.I): return span(t.partition(':')[2].split('silver')[0].split(';')[0])
    return 0
def read(key):
    p=P[key];w=clean(S.read('w',p[2]))
    if 'nfobox football biography' not in w: raise ValueError('no footballer page '+p[2])
    b=box(w);I=[i for i in range(1,40) if f'goals{i}' in b or f'caps{i}' in b];cl=[(n(b.get(f'caps{i}')),n(b.get(f'goals{i}'))) for i in I]
    path=[]
    for i in I:
        c,y=club(b.get(f'clubs{i}','')),years(b.get(f'years{i}'))
        if c and y: path.append([c,y[0],y[1],int('loan' in b[f'clubs{i}'].lower()),n(b.get(f'caps{i}')),n(b.get(f'goals{i}'))])
    ca,cg=n(b.get('totalcaps')),n(b.get('totalgoals'));sa,sg=sum(x[0] for x in cl),sum(x[1] for x in cl)
    if not ca: ca,cg=sa,sg
    if abs(sg-cg)>.02*max(1,cg) or abs(sa-ca)>.02*max(1,ca): ca=cg=None # the page does not agree with itself
    N=[(flat(b.get(f'nationalteam{i}','')),n(b.get(f'nationalcaps{i}')),n(b.get(f'nationalgoals{i}'))) for i in range(1,14)]
    N=[x for x in N if x[0] and not re.search(MISC,x[0],re.I) and not(key=='distefano' and 'Colombia' in x[0]) and not(p[3]=='es' and 'Madrid' in x[0])]
    h=honours(w);G=re.findall(r'\{\{\s*Medal\s*\|\s*(?:Gold|W)\s*\|([^\n]*)',w,re.I);gw=sum(bool(re.search(r'\d{4} FIFA (Women.s )?World Cup',x)) for x in G)
    if not h.get('wc'): h['wc']=gw
    elif gw and gw!=h['wc']: h['wc']=None   # two places on the page, two answers: nobody knows
    h['ol']=sum('Summer Olympics' in x for x in G) or ogold(w);h['wc']=None if not h.get('wc') and not h.get('_') and not G else h['wc'];wm=woman(key);nw=re.search(r'club[_ ]number\s*=\s*(\d+)',w)
    return dict(ca=ca,cg=cg,ic=sum(x[1] for x in N),ig=sum(x[2] for x in N),wc=h.get('wc',0),uc=h.get('uc',0),co=h.get('co',0),ol=h['ol'],lg=None if wm else h.get('lg',0),ht=height(re.sub(r'\n',' ',w[w.find('height'):][:120]) if re.search(r'\|\s*height\s*=',w) else ''),born=born(w),path=path,nat=[x[0] for x in N])
# ---------- numbers a reel may use
def lists():
    """Ballon d'Or wins, World Cup goals and Champions League goals, from the lists that keep count of them"""
    import wikitable as T
    nm=lambda s:re.sub(r'\s*\(.*|[†‡*♦]','',s).strip();bo={};wg={};ug={}
    for t in T.tables("Ballon d'Or")+T.tables("Ballon d'Or Féminin"):
        if t['head'][:2]==['Player','Winner']:
            for r in t['rows']: bo[nm(r[0])]=n(r[1].split('(')[0])
    for t in T.tables('List of FIFA World Cup top goalscorers'):
        if t['head'][:4]==['Rank','Player','Team','Goals scored'] and len(t['rows'])>80:
            for r in t['rows']: wg[nm(r[1])]=n(r[3])
    for t in T.tables('List of UEFA Champions League top scorers'):
        if t['head'][:3]==['Rank','Player','Goals']:
            for r in t['rows']: ug[nm(r[1])]=n(r[2])
    for t in T.tables("FIFA Women's World Cup"):
        if t['head'][:3]==['Rank','Player','Goals scored']:
            for r in t['rows']: wg[nm(r[1])]=n(r[2])
    win={}
    for t in T.tables('List of FIFA World Cup winning players'):
        if t['head'][:2]==['Player','Team'] and len(t['rows'])>300:
            for r in t['rows']: win[nm(r[0])]=n(r[2])
    if len(win)<300 or len(bo)<30 or len(wg)<80 or len(ug)<30: raise ValueError('lists not readable')
    return dict(bo=bo,wg=wg,ug=ug,win=win)
NUM=dict(ca=60,cg=70,ic=20,ig=20,wc=1,uc=1,co=1,lg=2,ol=1,bo=1,wcg=12,ucg=20)   # by how much a number can grow in a year
AGO=lambda:datetime.date.today().year
def check(old,new,age):
    """a number that fell, jumped or vanished is not believed: old players keep the saved one, for active ones the round is dropped"""
    v=dict(new);good=dict(new);act=(new.get('born') or old.get('born') or [2000])[0]>AGO()-42
    for k,m in NUM.items():
        a,b=old.get(k),new.get(k)
        if a is None: continue
        if b is None or b<a or b>a+m*(1+age)+1: v[k]=None if act else a;good[k]=a
    for k in('path','born','ht'):
        if not new.get(k): v[k]=good[k]=old.get(k)
    return v,good
SKIP={'etoo':('uc','big','lg'),'rivaldo':('lg','big')}   # counts people argue about are left out
def grow(a,b,age): return (b,b) if all(b[x].get(k,0)>=c for x in a for k,c in a[x].items() if c>2) else (a,a)
def stats(k):
    q=dict(S.saved('players',k,lambda:read(k),check));T=S.saved('lists','people',lists,grow);nm=re.sub(r'\s*\(.*','',P[k][2]);nm={'xavi':'Xavi','suarez':'Luis Suárez','r9':'Ronaldo','sophia':'Sophia Wilson'}.get(k,nm)
    q['bo']=None if P[k][11]=='0' else 0 if k=='suarez' else T['bo'].get(nm,0);q['wcg']=T['wg'].get(nm);q['ucg']=T['ug'].get(nm) if not woman(k) else None
    if woman(k): q['ol']=q['ol'] or None;q['bo']=q['bo'] if int(P[k][10])>=2010 else None   # her award exists since 2018
    elif q['wc'] is not None and q['wc']!=T['win'].get(nm,0): print('  World Cup count differs from the list of winners:',k,q['wc'],T['win'].get(nm));q['wc']=None
    q['ag']=q['cg']+q['ig'] if q['cg'] is not None and q['ig'] is not None else None;g=(q['ca'] or 0)+(q['ic'] or 0);q['gpg']=round(q['ag']/g,2) if q['ag'] is not None and q['ca'] and g>150 else None
    q['big']=sum(q[x] for x in('wc','co','uc','lg')) if None not in(q['wc'],q['co'],q['uc'],q['lg']) else None
    for s in SKIP.get(k,()): q[s]=None
    return q

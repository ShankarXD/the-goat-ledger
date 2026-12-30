"""Record lists: which page, which table, which columns. Each gives rows [name, value], best first."""
import re
import sources as S,wikitable as T
num=lambda s:float(m[0].replace(',','')) if (m:=re.search(r'\d[\d,]*(?:\.\d+)?',s or '')) else None
nm=lambda s:re.sub(r'^\W+|\s*(\(|\[).*|[†‡*^♦§#]|000.*','',s).strip()
LBA='List of National Basketball Association career ';NFLC='List of NFL career '
# id | sport | what a row is: p person, c club, n nation, f franchise, s stadium | page | table must have these columns (regex, ;) | name column | value column | least rows | title on screen | label | small print | hook on screen | hook spoken | number format
R=r'''wcgoals|soccer|p|List of FIFA World Cup top goalscorers|Player;Goals scored;Notes|Player|Goals scored|90|WORLD CUP KINGS|WORLD CUP GOALS|ALL TIME|WHO IS WORLD CUP KING?|Who scored the most World Cup goals ever? Careful, the answer changed.|n
wcfinals|soccer|p|List of FIFA World Cup top goalscorers|Player;Goals scored;Final matches.*|Player|Goals scored|8|KINGS OF THE FINAL|GOALS IN CUP FINALS|WORLD CUP FINALS|WHO SCORES IN FINALS?|Scoring in one World Cup final is a dream. These men did it again and again.|n
wcgames|soccer|p|List of players who have appeared in multiple FIFA World Cups|Rank;Player;Matches|Player|Matches|60|WORLD CUP MARATHON|WORLD CUP GAMES|MATCHES PLAYED|WHO PLAYED THE MOST?|Nobody has played more World Cup games than the man on page one.|n
wcwomen|soccer|p|FIFA Women's World Cup|Rank;Player;Goals scored|Player|Goals scored|9|QUEENS OF THE CUP|WORLD CUP GOALS|WOMEN'S WORLD CUP|WHO IS THE QUEEN?|One woman scored more World Cup goals than almost every man in history.|n
intgoals|soccer|p|List of men's footballers with 50 or more international goals|Rank;Player;Goals;Caps|Player|Goals|70|GOALS FOR COUNTRY|GOALS FOR COUNTRY|MEN, ALL TIME|WHO IS NUMBER ONE?|Five men, one flag on the chest, and a mountain of goals.|n
intcaps|soccer|p|List of men's footballers with 100 or more international caps|Rank;Player;Caps;Debut|Player|Caps|400|ALWAYS THERE|GAMES FOR COUNTRY|MEN, ALL TIME|WHO NEVER MISSED A GAME?|Two hundred games for your country. Do you know how crazy that is?|n
wintgoals|soccer|p|List of women's footballers with 100 or more international goals|Rank;Player;Goals;Caps|Player|Goals|12|THE 100 CLUB|GOALS FOR COUNTRY|WOMEN, ALL TIME|WHO SCORED THE MOST EVER?|The goal record for a country does not belong to a man.|n
uclgoals|soccer|p|List of UEFA Champions League top scorers|Rank;Player;Goals;Apps|Player|Goals|40|KINGS OF EUROPE|CHAMPIONS LEAGUE GOALS|ALL TIME|WHO RULES EUROPE?|Tuesday night, that anthem, and these five start scoring.|n
uclapps|soccer|p|European Cup and UEFA Champions League records and statistics|Rank;Player;Nation;Apps;Years|Player|Apps|9|EUROPEAN NIGHTS|CHAMPIONS LEAGUE GAMES|ALL TIME|WHO PLAYED THE MOST?|Some players had more Champions League nights than whole clubs.|n
uclassists|soccer|p|European Cup and UEFA Champions League records and statistics|Rank;Player;Nation;Assists|Player|Assists|9|THE GIVERS|ASSISTS IN EUROPE|CHAMPIONS LEAGUE|WHO GAVE THE MOST GOALS?|Everybody counts goals. Today we count the gifts.|n
uclwins|soccer|p|UEFA Champions League|No\. of wins;Player|Player|No\. of wins|20|EUROPEAN CHAMPIONS|EUROPEAN CUPS WON|AS A PLAYER|WHO WON IT 6 TIMES?|Winning the Champions League once is a dream. Some men did it six times.|n
uclseason|soccer|p|European Cup and UEFA Champions League records and statistics|Rank;Player;Season;Goals|Player|Goals|15|ONE CRAZY SEASON|GOALS IN ONE SEASON|CHAMPIONS LEAGUE|ONE SEASON. HOW MANY?|One season, one competition, and numbers from another planet.|n
ballon|soccer|p|Ballon d'Or|Player;Winner;Second place|Player|Winner|40|THE GOLDEN BALLS|BALLON D'ORS|BEST PLAYER OF THE YEAR|WHO IS BEHIND MESSI?|You know who has the most Ballon d'Ors. But who comes next?|n
ballonc|soccer|n|Ballon d'Or|Country;Players;Wins|Country|Wins|15|LAND OF THE BEST|BALLON D'ORS|BY COUNTRY|WHICH COUNTRY WINS MOST?|Not Brazil. Which country really owns the Ballon d'Or?|n
ballonk|soccer|c|Ballon d'Or|Club;Players;Wins|Club|Wins|15|HOUSE OF GOLD|BALLON D'ORS|WON BY THEIR PLAYERS|WHERE DO THE BEST PLAY?|Which club had the best player in the world most often?|n
shoe|soccer|p|European Golden Shoe|Player;Wins;Seasons|Player|Wins|9|THE GOLDEN SHOE|GOLDEN SHOES|EUROPE'S TOP SCORER|WHO WORE IT THE MOST?|One golden shoe a year for the best scorer in Europe. He needs a bigger closet.|n
pl|soccer|p|List of footballers with 100 or more Premier League goals|Rank;Player;Goals;Apps|Player|Goals|30|PREMIER LEAGUE KINGS|PREMIER LEAGUE GOALS|SINCE 1992|WHO IS KING OF ENGLAND?|Three decades of Premier League goals, and one man is still out of reach.|n
plapps|soccer|p|Premier League records and statistics|Rank;Player;Games;Position;First season|Player|Games|9|IRON MEN|PREMIER LEAGUE GAMES|ALL TIME|WHO PLAYED THE MOST?|Six hundred games in the hardest league on earth. Who does that?|n
plassists|soccer|p|Premier League records and statistics|Rank;Player;Assists;Games|Player|Assists|9|THE LAST PASS|PREMIER LEAGUE ASSISTS|ALL TIME|WHO MADE THEM SCORE?|The scorer gets the hug. These men made the goal.|n
plclean|soccer|p|Premier League records and statistics|Rank;Player;Clean sheets|Player|Clean sheets|9|THE WALL|CLEAN SHEETS|PREMIER LEAGUE|WHO WAS UNBEATABLE?|Two hundred games without letting one in. In the Premier League!|n
plpens|soccer|p|Premier League records and statistics|Rank;Player;Scored;Taken|Player|Scored|9|ICE COLD|PENALTIES SCORED|PREMIER LEAGUE|WHO IS ICE COLD?|One ball, one keeper, no excuses. Who scored the most penalties?|n
plfree|soccer|p|Premier League records and statistics|Rank;Player;Goals;Games;Ratio;Playing position|Player|Goals|9|OVER THE WALL|FREE KICK GOALS|PREMIER LEAGUE|WHO IS FREE KICK KING?|Over the wall, into the corner. Who did it the most?|n
plhat|soccer|p|List of Premier League hat-tricks|Rank;Player;Hat-tricks|Player|Hat-tricks|40|THREE IN A GAME|HAT TRICKS|PREMIER LEAGUE|WHO TOOK THE BALL HOME?|Three goals, and you take the ball home. This man needs a garage.|n
plhatclub|soccer|c|List of Premier League hat-tricks|Rank;Club;Hat-tricks;Last.*|Club|Hat-tricks|30|HAT TRICK HOUSES|HAT TRICKS|PREMIER LEAGUE, BY CLUB|WHICH CLUB HAS THE MOST?|Which club scored the most hat tricks? Two giants are neck and neck.|n
laliga|soccer|p|List of La Liga top scorers|Rank;Player;Goals;Apps|Player|Goals|60|KINGS OF SPAIN|LA LIGA GOALS|ALL TIME|WHO IS KING OF SPAIN?|Almost a hundred years of goals in Spain, and the top looks unreal.|n
mlsgoals|soccer|p|Major League Soccer records and statistics|Rank;Player;Years;Goals;Apps|Player|Goals|9|KINGS OF MLS|MLS GOALS|ALL TIME|WHO IS KING OF MLS?|The king of American soccer is not a superstar from Europe.|n
mlsassists|soccer|p|Major League Soccer records and statistics|Rank;Player;Years;Assists|Player|Assists|9|MLS GIVERS|MLS ASSISTS|ALL TIME|WHO GAVE THE MOST?|Who set up the most goals in the history of MLS?|n
mlsseason|soccer|p|Major League Soccer records and statistics|Rank;Player;Season;Team;Goals|Player|Goals|10|ONE MLS SEASON|GOALS IN ONE SEASON|MLS|ONE SEASON. HOW MANY?|One MLS season, and somebody scored a goal almost every game.|n
fees|soccer|p|List of most expensive association football transfers|Rank;Player;From;To;Position;Fee \(€ million\)|Player|Fee \(€ million\)|45|THE PRICE TAG|TRANSFER FEE|MILLION EUROS|WHO COST THE MOST?|Two hundred million euros for one person. Who is worth that?|eur
wcteam|soccer|n|FIFA World Cup|Team;Titles;Runners-up;Third place|Team|Titles|20|WORLD CHAMPIONS|WORLD CUPS|MEN|WHO WON IT THE MOST?|Only eight countries on earth know this feeling.|n
wcteamgoals|soccer|n|FIFA World Cup records and statistics|Rank;Team;Pld;W;GF|Team|GF|60|GOAL MACHINES|WORLD CUP GOALS|ALL TIME, BY COUNTRY|WHO SCORED THE MOST?|Two countries passed two hundred World Cup goals. Guess both.|n
wcteamwins|soccer|n|FIFA World Cup records and statistics|Rank;Team;Pld;W;GF|Team|W|60|WINNERS ONLY|WORLD CUP GAMES WON|ALL TIME|WHO WINS THE MOST?|Which country won the most World Cup games?|n
wcteampart|soccer|n|FIFA World Cup records and statistics|Rank;Team;Part\.;W;GF|Team|Part\.|60|NEVER MISSED ONE|WORLD CUPS PLAYED|TOURNAMENTS|WHO NEVER MISSED ONE?|Only one country has played every World Cup. Every single one.|n
wcwteam|soccer|n|FIFA Women's World Cup|Rank;Country;Goals scored|Country|Goals scored|9|USA ON TOP|WORLD CUP GOALS|WOMEN, BY COUNTRY|WHO SCORES THE MOST?|At the Women's World Cup, one country scores for fun.|n
ucltitles|soccer|c|List of European Cup and UEFA Champions League finals|Club;Title\(s\);Runners-up|Club|Title\(s\)|20|KINGS OF EUROPE|EUROPEAN CUPS|INCL. CHAMPIONS LEAGUE|WHO RULES EUROPE?|Number one has more than double of number two. More than double!|n
ucllost|soccer|c|List of European Cup and UEFA Champions League finals|Club;Title\(s\);Runners-up|Club|Runners-up|20|SO CLOSE, SO OFTEN|EUROPEAN FINALS LOST|BIGGEST CLUB CUP|WHO LOST THE MOST FINALS?|Everybody counts the wins. Who lost the most finals? It hurts.|n
uclnation|soccer|n|List of European Cup and UEFA Champions League finals|Nation;Title\(s\);Runners-up|Nation|Title\(s\)|10|BEST LEAGUE COUNTRY|EUROPEAN CUPS|BY COUNTRY|WHICH COUNTRY RULES?|England or Spain? The trophy count has an opinion.|n
el|soccer|c|UEFA Europa League|Club;Winners;Runners-up|Club|Winners|20|KINGS OF THURSDAY|EUROPA LEAGUES|INCL. UEFA CUP|WHO OWNS THIS CUP?|One club from Spain treats this trophy like a subscription.|n
supercup|soccer|c|List of UEFA Super Cup matches|Club;Winners;Runners-up|Club|Winners|20|SUPER CUP KINGS|UEFA SUPER CUPS|WON|WHO WON THE MOST?|Champion against champion. Who won it most often?|n
liberta|soccer|c|List of Copa Libertadores finals|Club;Titles;Runners-up|Club|Titles|20|SOUTH AMERICA'S BEST|LIBERTADORES|TITLES WON|WHO RULES SOUTH AMERICA?|It is not Boca. It is not River. Who rules South America?|n
cwc|soccer|c|FIFA Club World Cup|Club;Titles;Runners-up|Club|Titles|20|CLUB OF THE WORLD|CLUB WORLD CUPS|SINCE 2000|BEST CLUB ON EARTH?|Which club can say, we are the best on the planet, most often?|n
eng|soccer|c|List of English football champions|Rank;Club;Winners|Club|Winners|15|CHAMPIONS OF ENGLAND|ENGLISH TITLES|SINCE 1888|WHO RULES ENGLAND?|A hundred and thirty years of titles, and it is a tie at the top.|n
spa|soccer|c|List of Spanish football champions|Club;Winners;Runners-up|Club|Winners|8|CHAMPIONS OF SPAIN|SPANISH TITLES|SINCE 1929|WHO RULES SPAIN?|You know number one and two. But who is third?|n
ita|soccer|c|List of Italian football champions|Club;Champions;Runners-up|Club|Champions|15|CHAMPIONS OF ITALY|ITALIAN TITLES|ALL TIME|WHO RULES ITALY?|In Italy they sew a star on the shirt for ten titles.|n
ger|soccer|c|List of German football champions|Club;Winners;Runners-up|Club|Winners|15|CHAMPIONS OF GERMANY|GERMAN TITLES|ALL TIME|HOW BIG IS THE GAP?|Look at the gap between number one and number two. Look at it.|n
fra|soccer|c|List of French football champions|Rank;Club;Winners|Club|Winners|15|CHAMPIONS OF FRANCE|FRENCH TITLES|ALL TIME|WHO RULES FRANCE?|Paris came late, very late, and still took over.|n
por|soccer|c|List of Portuguese football champions|Club;Winners;Runners-up|Club|Winners|4|CHAMPIONS OF PORTUGAL|PORTUGUESE TITLES|ALL TIME|WHO RULES PORTUGAL?|Three clubs share almost every title in Portugal.|n
ned|soccer|c|List of Dutch football champions|Club;Winner;Runner-up|Club|Winner|15|CHAMPIONS OF HOLLAND|DUTCH TITLES|ALL TIME|WHO RULES HOLLAND?|The home of total football has one clear king.|n
arg|soccer|c|List of Argentine football champions|Rank;Club;Titles|Club|Titles|15|CHAMPIONS OF ARGENTINA|ARGENTINE TITLES|ALL TIME|BOCA OR RIVER?|Boca or River? One of them has more titles. Families split over this.|n
bra|soccer|c|List of Brazilian football champions|Rank;Club;Titles|Club|Titles|15|CHAMPIONS OF BRAZIL|BRAZILIAN TITLES|NATIONAL CHAMPIONS|WHO RULES BRAZIL?|Five stars on the shirt, but who is the best club at home?|n
mex|soccer|c|Liga MX|Rank;Club;Titles|Club|Titles|8|KINGS OF MEXICO|LIGA MX TITLES|ALL TIME|WHO RULES MEXICO?|América or Chivas? The numbers have picked a side.|n
mlscup|soccer|c|List of MLS Cup finals|Team;Total appearances;Wins|Team|Wins|12|KINGS OF MLS|MLS CUPS|WON|WHO RULES MLS?|Hollywood has a soccer club, and it likes trophies.|n
concacaf|soccer|c|CONCACAF Champions Cup|Club;Titles;Runners-up|Club|Titles|20|KINGS OF THE NORTH|CONTINENTAL CUPS|NORTH + CENTRAL AMERICA|MEXICO OR MLS?|Mexico or MLS? For the biggest cup of our continent there is a clear answer.|n
facup|soccer|c|FA Cup|Club;Wins;First final won|Club|Wins|20|THE OLDEST CUP|FA CUPS|SINCE 1871|WHO WON THE OLDEST CUP?|The oldest cup in the world. Who drank from it most?|n
copadelrey|soccer|c|Copa del Rey|Rank;Club;Winners|Club|Winners|15|THE KING'S CUP|SPANISH CUPS|COPA DEL REY|WHOSE CUP IS THIS?|The King of Spain gives you a cup. This club asked for a bigger shelf.|n
pokal|soccer|c|DFB-Pokal|Club;Winners;Runners-up|Club|Winners|15|GERMAN CUP KINGS|GERMAN CUPS|DFB-POKAL|WHO WINS THE CUP?|One game, everything or nothing. Who wins in Germany?|n
stad|soccer|s|List of association football stadiums by capacity|Rank;Stadium;Seating capacity|Stadium|Seating capacity|300|GIANT HOUSES|STADIUM SEATS|SOCCER STADIUMS|WHERE IS THE BIGGEST ONE?|The biggest soccer stadium in the world is in a place you would never guess.|n
euro|soccer|n|UEFA European Championship|Team;Title\(s\);Runners-up|Team|Title\(s\)|8|KINGS OF THE EUROS|EUROPEAN TITLES|NATIONAL TEAMS|WHO RULES EUROPE?|Italy, Germany, France, Spain. One of them is ahead.|n
eurogoals|soccer|p|UEFA European Championship|Rank;Player;Team;Goals scored|Player|Goals scored|10|EURO KINGS|GOALS AT THE EUROS|ALL TIME|WHO IS THE EURO KING?|Every four years, Europe stops. Who scored the most?|n
copa|soccer|n|Copa América|Team;Title\(s\);Runners-up|Team|Title\(s\)|8|KINGS OF THE COPA|COPA AMÉRICA TITLES|SINCE 1916|BRAZIL? NOT EVEN CLOSE|The oldest cup for countries, and Brazil is not on top.|n
wtransfer|soccer|p|List of most expensive association football transfers|Rank;Player;From;To;Position;Transfer fee / £.*|Player|Transfer fee / \$.*|8|THE NEW RECORDS|TRANSFER FEE|WOMEN, THOUSAND DOLLARS|WHO COST THE MOST?|Five years ago nobody paid a million in the women's game. Look now.|n
nbapts|nba|p|LBA+scoring leaders|Rank;Player;Total points|Player|Total points|45|KINGS OF POINTS|CAREER POINTS|NBA REGULAR SEASON|WHERE IS JORDAN?|The five greatest scorers ever. And no, Jordan is not where you think.|n
nbaast|nba|p|LBA+assists leaders|Rank;Player;Total assists|Player|Total assists|45|THE GIVERS|CAREER ASSISTS|NBA REGULAR SEASON|WHO SHARED THE MOST?|This record is so big, nobody playing today comes close.|n
nbareb|nba|p|LBA+rebounding leaders|Rank;Player;Total rebounds|Player|Total rebounds|45|OWNERS OF THE GLASS|CAREER REBOUNDS|NBA REGULAR SEASON|WHO OWNED THE GLASS?|Two giants from the sixties grabbed more than twenty thousand rebounds.|n
nbablk|nba|p|LBA+blocks leaders|Rank;Player;Total blocks|Player|Total blocks|45|NOT IN MY HOUSE|CAREER BLOCKS|SINCE 1973|WHO SAID NO THE MOST?|Get that out of here! Who said it most often?|n
nbastl|nba|p|LBA+steals leaders|Rank;Player;Total steals|Player|Total steals|45|FAST HANDS|CAREER STEALS|SINCE 1973|WHO HAD THE FASTEST HANDS?|Hold on to the ball. These five were very hungry.|n
nba3|nba|p|LBA+3-point scoring leaders|Rank;Name;Total 3-point field goals made|Name|Total 3-point field goals made|45|FROM DOWNTOWN|THREES MADE|NBA REGULAR SEASON|WHO MADE THE MOST THREES?|One man changed where kids shoot from. Look at the gap.|n
nbagp|nba|p|LBA+games played leaders|Rank;Player;Games played|Player|Games played|45|IRON MEN|NBA GAMES|REGULAR SEASON|WHO NEVER STOPPED?|Twenty-four seasons. Your car did not last that long.|n
nbatd|nba|p|LBA+triple-double leaders|Rank;Name;Total triple-.*|Name|Total triple-.*|20|TRIPLE TROUBLE|TRIPLE-DOUBLES|NBA REGULAR SEASON|WHO DOES IT ALL?|Points, rebounds, assists. Two digits everywhere. Who did it most?|n
nbapo|nba|p|LBA+playoff scoring leaders|Rank;Player;Total points|Player|Total points|20|PLAYOFF MODE|PLAYOFF POINTS|CAREER|WHO SHOWS UP IN MAY?|In the playoffs the great ones change. Who scored the most?|n
nbatitles|nba|f|List of NBA champions|Team;Wins;Losses;Apps|Team|Wins|20|RINGS|NBA TITLES|BY TEAM|LAKERS OR CELTICS?|Lakers or Celtics? Sorry, one of you will not like this page.|n
nbalost|nba|f|List of NBA champions|Team;Wins;Losses;Apps|Team|Losses|20|SO CLOSE|NBA FINALS LOST|BY TEAM|WHO LOST THE MOST FINALS?|Everybody counts rings. Who lost the most Finals? It is a giant.|n
nbamvp|nba|p|NBA Most Valuable Player|Awards;Player;Team\(s\)|Player|Awards|12|THE MVP CLUB|MVP AWARDS|NBA|WHO HAS THE MOST MVPS?|LeBron has four. Who has more?|n
nbafmvp|nba|p|NBA Finals Most Valuable Player|Awards;Player;Team\(s\)|Player|Awards|10|WHEN IT COUNTS|FINALS MVPS|SINCE 1969|WHO OWNS THE FINALS?|Best player when everything is on the line. One man stands alone.|n
nba1game|nba|p|List of National Basketball Association single-game scoring leaders|Rank;Points;Player;Date|Player|Points|60|ONE NIGHT ON FIRE|POINTS IN ONE GAME|EACH PLAYER'S BEST|WHO SCORED 100?|One night, one player, one hundred points. Who comes next?|n
nflptd|nfl|p|NFLC+passing touchdowns leaders|Rank;Player;TDs;GP|Player|TDs|60|TOUCHDOWN KINGS|TOUCHDOWN PASSES|REGULAR SEASON|WHO THREW THE MOST?|Six hundred touchdown passes. Only one man ever got there.|n
nflpyd|nfl|p|NFLC+passing yards leaders|Rank;Player;Yds;GP|Player|Yds|100|MILES IN THE AIR|PASSING YARDS|REGULAR SEASON|WHO THREW FOR 50 MILES?|Eighty thousand yards. That is more than forty-five miles of passes.|n
nflryd|nfl|p|NFLC+rushing yards leaders|Rank;Player;Carries;Yards|Player|Yards|25|KINGS OF THE GROUND|RUSHING YARDS|REGULAR SEASON|WHO RAN THE FARTHEST?|Ten miles through people who want to crush you. Who ran the most?|n
nflrtd|nfl|p|NFLC+rushing touchdowns leaders|Rank;Player;Touchdowns|Player|Touchdowns|25|INTO THE END ZONE|RUSHING TOUCHDOWNS|REGULAR SEASON|WHO SCORED THE MOST?|Goal line, everybody knows who gets the ball. And he still scores.|n
nflcyd|nfl|p|NFLC+receiving yards leaders|Rank;Player;Receptions;Yards|Player|Yards|40|HANDS OF GOLD|RECEIVING YARDS|REGULAR SEASON|WHO CAUGHT THE MOST?|Number one is so far ahead, it looks like a typo.|n
nflctd|nfl|p|NFLC+receiving touchdowns leaders|Rank;Player;Touch.*downs|Player|Touch.*downs|35|CATCH AND CELEBRATE|TOUCHDOWN CATCHES|REGULAR SEASON|WHO CAUGHT THE MOST?|One hundred and fifty touchdown catches is insane. He has more.|n
nflrec|nfl|p|NFLC+receptions leaders|Rank;Player;Receptions|Player|Receptions|15|SAFE HANDS|CATCHES|REGULAR SEASON|WHO HAS THE SAFEST HANDS?|Throw it anywhere near him. Who caught the most balls?|n
nflsack|nfl|p|NFLC+sacks leaders|Rank;Player;Sacks|Player|Sacks|35|QUARTERBACK HUNTERS|SACKS|SINCE 1982|WHO SCARED THEM THE MOST?|Every quarterback in America knew these names.|n
nflint|nfl|p|NFLC+interceptions leaders|Rank;Player;Ints|Player|Ints|50|BALL HAWKS|INTERCEPTIONS|REGULAR SEASON|WHO STOLE THE MOST?|This record is older than most of you, and nobody touches it.|n
nflqbw|nfl|p|NFLC+quarterback wins leaders|Rank;Quarterback;Career wins|Quarterback|Career wins|100|JUST WIN|WINS AS QUARTERBACK|REGULAR SEASON|WHO WINS THE MOST?|Forget style. Which quarterback won the most games?|n
nflpow|nfl|p|NFLC+quarterback wins leaders|Rank;Quarterback;Career wins;Career win %|Quarterback|Career wins|25|JANUARY MEN|PLAYOFF WINS|AS QUARTERBACK|WHO OWNS JANUARY?|In January the season really starts. Number one is alone up there.|n
sbteam|nfl|f|List of Super Bowl champions|Franchise;W;L|Franchise|W|25|THE RING COUNT|SUPER BOWLS|BY TEAM|WHO HAS THE MOST RINGS?|Two teams share the top. Can you name both?|n
sblost|nfl|f|List of Super Bowl champions|Franchise;W;L|Franchise|L|25|HEARTBREAK CITY|SUPER BOWLS LOST|BY TEAM|WHO LOST THE MOST?|You have to be really good to lose this many Super Bowls.|n
sbmvp|nfl|p|Super Bowl Most Valuable Player|Player;Position;Team;Wins|Player|Wins|5|BIGGEST STAGE|SUPER BOWL MVPS|ALL TIME|WHO OWNS THE BIG GAME?|A hundred million people watching, and he plays his best.|n
nflmvp|nfl|p|AP NFL Most Valuable Player|Awards;Player;Team\(s\)|Player|Awards|10|THE MVP CLUB|NFL MVPS|AP AWARD|WHO HAS MORE THAN BRADY?|Tom Brady is not number one here. He is not even number two.|n
gsm|tennis|p|List of Grand Slam men's singles champions|Titles;Player;AO;FO|Player|Titles|10|THE BIG THREE AND CO|GRAND SLAM TITLES|MEN'S SINGLES|WHO WON THE MOST?|Three men ruled tennis for twenty years. Who is on top?|n
gsw|tennis|p|List of Grand Slam women's singles champions|Titles;Player;AO;FO|Player|Titles|10|QUEENS OF TENNIS|GRAND SLAM TITLES|WOMEN'S SINGLES|IS SERENA NUMBER ONE?|Serena, Steffi, Martina. And still somebody is above them.|n
wkm|tennis|p|List of ATP number 1 ranked singles tennis players|No\.;Player;Total|Player|Total|25|WEEKS ON THE THRONE|WEEKS AT NUMBER ONE|MEN|WHO RULED THE LONGEST?|More than eight years as number one. Eight years!|n
wkw|tennis|p|List of WTA number 1 ranked singles tennis players|No\.;Player;Weeks|Player|Weeks|25|WEEKS ON THE THRONE|WEEKS AT NUMBER ONE|WOMEN|WHO RULED THE LONGEST?|Seven years on the throne. And it is not Serena.|n
wkmrow|tennis|p|List of ATP number 1 ranked singles tennis players|No\.;Player;Weeks|Player|Weeks|20|NEVER LET GO|WEEKS IN A ROW|NUMBER ONE, MEN|WHO NEVER LET GO?|Four and a half years at number one without one single break.|n
hwdef|boxing|p|List of world heavyweight boxing champions|Pos\.;Name;Title Reign;.*Defen.*|Name|.*Defen.*|15|THE IRON THRONE|TITLE DEFENSES|HEAVYWEIGHT, ONE REIGN|WHO KEPT THE BELT?|Somebody comes for your belt again and again, and you say no every time.|n
boxko|nba|x||||||||||||n'''
L={}
for l in R.split('\n')[:-1]:
    r=l.split('|')
    if len(r)>14: # an "or" inside a pattern splits the cell: put it back together
        o=[];b=''
        for x in r:
            b=b+'|'+x if b else x
            if b.count('(')-b.count('\\(')==b.count(')')-b.count('\\)'): o.append(b);b=''
        r=o
    L[r[0]]=r
def read(i):
    _,sp,typ,page,cols,nc,vc,least=L[i][:8];page=page.replace('LBA+',LBA).replace('NFLC+',NFLC);need=[c for c in cols.split(';') if c]
    for t in T.tables(page):
        H=t['head']
        if len(t['rows'])<int(least) or any(not any(re.fullmatch(c,h) for h in H) for c in need): continue
        if i in('wkm','wkw') and len(H)!=3 or i=='nflpow' and any('ties' in h for h in H) or i=='mlsgoals' and 'Season' in H: continue
        a=next(k for k,h in enumerate(H) if re.fullmatch(nc,h));b=next(k for k,h in enumerate(H) if re.fullmatch(vc,h));o={}
        for r in t['rows']:
            n,v=nm(r[a]),num(r[b])
            n=n.replace('\xad','');
            if len(n)>1 and v is not None and n not in o and not re.match(r'(Total|Rank|Name|Last updated)',n): o[n]=v
        q=sorted(o.items(),key=lambda x:-x[1])[:14]
        if len(q)>=4 or i in('sbmvp',): return [[n,int(v) if v==int(v) else v] for n,v in q]
    raise ValueError('no such table: '+page)
def check(old,new,age):
    """the best values may not fall, and may not jump by more than a tenth and four a year"""
    for k in range(min(5,len(old),len(new))):
        a,b=old[k][1],new[k][1]
        if b<a or b>a*(1.1+.1*age)+4: raise ValueError(f'list looks wrong at place {k+1}: {a} -> {b}')
    return new,new
def rows(i): return S.saved('tops',i,lambda:read(i),check)
# ---------- top scorers of national teams: page -> list
NT={'n_br':'Brazil national football team','n_ar':'Argentina national football team','n_de':'Germany national football team','n_it':'Italy national football team','n_fr':'France national football team','n_es':'Spain national football team','n_en':'England national football team','n_nl':'Netherlands national football team','n_pt':'Portugal national football team','n_uy':'Uruguay national football team','n_us':"United States men's national soccer team",'n_mx':'Mexico national football team','n_hr':'Croatia national football team','n_co':'Colombia national football team','n_jp':'Japan national football team','n_kr':'South Korea national football team','n_ng':'Nigeria national football team','n_ca':"Canada men's national soccer team",'n_pl':'Poland national football team','n_dk':'Denmark national football team','n_hu':'Hungary national football team','n_cl':'Chile national football team','n_cm':'Cameroon national football team','n_au':"Australia men's national soccer team",'w_us':"United States women's national soccer team",'w_de':"Germany women's national football team"}
def team(k,what):
    """what: Goals or Caps"""
    for t in T.tables(NT[k]):
        H=t['head']
        if 5<=len(t['rows'])<=14 and H[0]=='Rank' and H[1] in('Player','Name') and what in H and (H[2]==what or k=='w_de' and H[3]==what):
            o=[[nm(r[1]),num(r[H.index(what)])] for r in t['rows']];return [[a,int(b)] for a,b in sorted((x for x in o if x[1] and x[0]),key=lambda x:-x[1])]
    raise ValueError('no list of best scorers: '+k)
def nation(k,what): return S.saved('tops',f'{k}.{what}',lambda:team(k,what),check)

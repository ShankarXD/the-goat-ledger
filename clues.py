"""The clue that makes somebody shout the name: one famous, positive fact each, only used if the player's page says so (last field: a pattern that must be found in it)."""
import re
import sources as S
from players import clean,flat
L=r'''pele|WORLD CHAMPION AT 17|World champion at seventeen, and he cried like a kid.|17-year-old Pelé
maradona|GOAL OF THE CENTURY|One run in Mexico, and they called it the Goal of the Century.|Goal of the Century
messi|91 GOALS IN ONE YEAR|One year, he scored ninety-one goals. One year!|91 goals
ronaldo|THE JUMP. THE SIUU.|You know the jump. You know the shout.|[Ss]iu
r9|BOTH GOALS, 2002 FINAL|He came back and scored both goals in the 2002 final.|both goals|scored twice in the final|scoring twice in the final
cruyff|A TURN WITH HIS NAME|There is a move on every playground named after him.|Cruyff [Tt]urn
vanbasten|THAT VOLLEY, 1988|Impossible angle, one volley, European champion in 1988.|volley from an acute angle|memorable volley
zidane|2 HEADERS, 1998 FINAL|Two headers in a World Cup final, in his own country.|both headers
ronaldinho|EVEN MADRID APPLAUDED|He was so good that Real Madrid fans stood up and clapped.|standing ovation|applau
beckenbauer|DER KAISER|They called him the Emperor, and he won it as a coach too.|der Kaiser
eusebio|THE BLACK PANTHER|They called him the Black Panther. Nine goals in 1966.|Black Panther
puskas|AN AWARD HAS HIS NAME|FIFA's goal of the year award carries his name.|Puskás Award
distefano|5 EUROPEAN CUPS|He scored in five European Cup finals in a row.|five (consecutive|successive)|each of the five
muller|DER BOMBER|Der Bomber. He scored the goal that won the 1974 World Cup.|Der Bomber
garrincha|THE KING OF DRIBBLING|Bent legs, and nobody could stop the dribble.|dribbl
best|THE FIFTH BEATLE|The Portuguese press called him the fifth Beatle.|[Ff]ifth Beatle|El Beatle
charlton|2 GOALS, 1968 FINAL|Captain, two goals, and Europe was theirs in 1968.|1968, scoring two goals
baggio|THE DIVINE PONYTAIL|The Divine Ponytail. That is his real nickname.|Divine Ponytail|Divin Codino
maldini|25 SEASONS, ONE CLUB|Twenty-five seasons. One single club.|25 seasons
matthaus|FIVE WORLD CUPS|He played at five World Cups.|five (FIFA )?World Cups
gullit|CAPTAIN, EURO 88|He lifted the European Championship as captain in 1988.|captain
rijkaard|SCORED THE 1990 WINNER|He scored the only goal of the 1990 European Cup final.|only goal
romario|GOLDEN BALL 1994|Best player of the World Cup in the United States.|Golden Ball
rivaldo|HAT-TRICK BICYCLE KICK|A hat trick against Valencia, the last one a bicycle kick.|Valencia.{0,250}bicycle
kaka|BALLON D'OR 2007|In 2007 the best player in the world was him.|2007 Ballon d'Or|Ballon d'Or in 2007|Ballon d'Or.{0,60}2007
henry|A STATUE AT ARSENAL|He has a statue outside his old stadium in London.|statue
shearer|PREMIER LEAGUE KING|Nobody has more Premier League goals.|record goalscorer|all-time (top|leading) (goal)?scorer|Premier League.s (all-time )?record
cantona|COLLAR UP|The King, with his collar up.|collar
bergkamp|THE ICEMAN|A turn against Newcastle people still cannot explain.|Newcastle
batistuta|BATIGOL|Batigol. Florence built him a statue.|statue
shevchenko|LAST PENALTY 2003|He scored the penalty that won the 2003 final.|(decisive|winning) penalty
raul|7 AT REAL MADRID|His number seven, his kissed ring, his Real Madrid.|Real Madrid
figo|FROM BARCA TO REAL|He crossed the most dangerous border in the game.|from Barcelona to Real Madrid
beckham|GOAL FROM HALFWAY|He scored from the halfway line at twenty-one.|half ?way line|own half
xavi|THE PASS MACHINE|Nobody ever kept the ball like this man.|tiki-taka|passing
iniesta|WON THE 2010 FINAL|One hundred and sixteenth minute, World Cup final. His goal.|116th minute|winning goal in the
ibra|35-YARD BICYCLE KICK|A bicycle kick from thirty-five yards. Goal of the year.|35-yard bicycle kick
lewa|5 GOALS IN 9 MINUTES|Five goals in nine minutes. Coming off the bench!|nine minutes
suarez|3 AMIGOS: M, S, N|He was the S in the most famous front three.|MSN
neymar|MOST EXPENSIVE EVER|The most expensive player in history.|most expensive (player|transfer)|world record
mbappe|HAT-TRICK IN A FINAL|A hat trick in a World Cup final.|hat-trick.{0,80}final|final.{0,120}hat-trick
haaland|9 GOALS IN ONE GAME|Nine goals in one U20 World Cup game.|nine goals
modric|HE BROKE THE STREAK|In 2018 he took the Ballon d'Or from the two aliens.|2018 Ballon d'Or|Ballon d'Or.{0,80}2018|first player other than
salah|32 GOALS, 38 GAMES|Thirty-two goals in his first Premier League season in red.|\(32\)|32nd league goal
benzema|BALLON D'OR 2022|At thirty-four, best player in the world.|2022 Ballon d'Or|Ballon d'Or.{0,60}2022
rooney|OVERHEAD VS MAN CITY|An overhead kick to win the Manchester derby.|overhead kick|bicycle kick
drogba|LAST PENALTY, MUNICH|Munich, 2012. He took the last penalty.|winning penalty
etoo|BACK TO BACK TREBLES|Two trebles in two years with two clubs.|treble
weah|AFRICA'S BALLON D'OR|The only African to win the Ballon d'Or.|(only|first) African
robben|CUT INSIDE, SHOOT|Everybody knew he would cut inside. Nobody stopped it.|cutting inside|cut inside
lineker|GOLDEN BOOT 1986|Top scorer in Mexico 1986, and never a yellow card.|(yellow card|cautioned|booked)
klose|FLIP AFTER THE GOAL|Sixteen World Cup goals, and a somersault after them.|somersault|front ?flip|salto
delpiero|JUVENTUS NUMBER 10|Nobody scored more goals for Juventus.|all-time (top|leading|record) ?(goal)?scorer|record goalscorer
totti|KING OF ROME|One club, one city, twenty-five seasons.|only (played for )?Roma|one-club|25 seasons|Il Capitano|entire career
zico|FREE KICK MASTER|One of the greatest free kick takers ever.|free.kick
klinsmann|FAMOUS FOR THE DIVE|He celebrated his first London goal with a dive. On purpose.|celebrat.{0,60}div
kane|ENGLAND'S RECORD MAN|No Englishman ever scored more for England.|all-time (top|leading|record) ?(goal)?scorer
bale|OVERHEAD, KYIV 2018|An overhead kick in a Champions League final.|overhead kick|bicycle kick
debruyne|KING OF ASSISTS|Twenty assists in one Premier League season.|20 assists
hazard|CHELSEA NUMBER 10|Two titles in London blue, and defenders on the floor.|Chelsea
aguero|MINUTE 93:20|Ninety-three minutes, twenty seconds. You know the voice.|93:20|94th minute|stoppage time
villa|EL GUAJE|Spain's record scorer. They call him the Kid.|El Guaje
torres|WINNER, EURO 2008|One chip in Vienna, and Spain was champion of Europe.|Euro 2008.{0,300}(goal|winner)
gerrard|ISTANBUL CAPTAIN|Three nil down in Istanbul, and he scored the first header.|Istanbul|2005 (UEFA )?Champions League
lampard|200 FROM MIDFIELD|Chelsea's record scorer, and he was a midfielder.|all-time (top|leading|record) ?(goal)?scorer|record goalscorer
pirlo|THE ARCHITECT|A beard, a glass of calm, and perfect passes.|architect|Mozart|professor
ramos|MINUTE 93, LISBON|Lisbon, minute ninety-three. His head.|93rd minute
bellingham|22 RETIRED FOR HIM|Birmingham retired his shirt when he was seventeen.|retire
vini|GOALS IN 2 FINALS|He scored in two Champions League finals.|2024 (UEFA )?Champions League [Ff]inal
rodri|BALLON D'OR 2024|A quiet midfielder, and suddenly the Ballon d'Or.|2024 Ballon d'Or|Ballon d'Or.{0,60}2024
saka|STAR BOY|Ealing boy, North London's Starboy.|Ealing|Starboy|Hale End
palmer|COLD PALMER|He scores, and then he shivers.|Cold Palmer
pedri|73 GAMES IN ONE SEASON|As a teenager he played seventy-three games in one season.|73
wirtz|UNBEATEN CHAMPION|German champion without losing one single game.|unbeaten|undefeated
musiala|ENGLAND OR GERMANY?|He played for England's youth teams, then chose Germany.|England U1\d
dembele|BALLON D'OR 2025|From always injured to Ballon d'Or.|2025 Ballon d'Or|Ballon d'Or.{0,60}2025
raphinha|FROM RESTINGA|From the favela fields of Porto Alegre to Barcelona.|Porto Alegre
lautaro|EL TORO|They call him the Bull.|[Ee]l [Tt]oro
alvarez|THE SPIDER|They call him the Spider.|[Ss]pider|Araña
pulisic|CAPTAIN AMERICA|Captain America. Come on, you know this.|Captain America
mckennie|A WIZARD FAN IN TURIN|Texas to Turin, with a Harry Potter celebration.|Harry Potter
son|GOAL OF THE YEAR 2020|He ran past the whole Burnley team and won the Puskás Award.|Puskás Award
mane|HAT-TRICK IN 2:56|The fastest hat trick in Premier League history.|fastest hat-trick|176 seconds|2 minutes
vandijk|75 MILLION DEFENDER|He was the most expensive defender in the world.|world-record transfer fee for a defender
neuer|THE SWEEPER KEEPER|A goalkeeper who plays like a defender.|sweeper.keeper
pogba|BACK FOR 89 MILLION|He left for almost nothing and came back for a record.|world record|£89
kante|THIRD TIER TO CHAMPION|From the third tier in France to world champion.|third-tier|third tier
dimaria|SCORES IN EVERY FINAL|Need a goal in a final? Call him.|2021 Copa América [Ff]inal|2022 (FIFA )?World Cup [Ff]inal
kroos|6 EUROPEAN CUPS|Six Champions Leagues, and he almost never missed a pass.|six
tmuller|THE SPACE FINDER|He says his job is finding space.|Raumdeuter
marcelo|MADRID'S LEFT BACK|A left back with the feet of a street player.|left-back
cavani|EL MATADOR|The Matador.|[Ee]l [Mm]atador
falcao|EL TIGRE|The Tiger.|El Tigre
james|GOLDEN BOOT 2014|One volley against Uruguay made the whole world learn his name.|Uruguay.{0,120}volley|volley.{0,60}Uruguay
vannistel|10 GAMES IN A ROW|He scored in ten Premier League games in a row.|ten consecutive|10 consecutive|ten (league )?games
sneijder|TREBLE 2010|The brain of the 2010 treble in Milan.|2010|treble
scholes|ONE CLUB, 11 TITLES|One club, eleven league titles, zero interviews.|11 Premier League|eleven Premier League
keane|MAN UNITED'S CAPTAIN|The captain nobody wanted to disappoint.|captain
schmeichel|WALL OF EURO 92|The wall behind Denmark's miracle in 1992.|1992
buffon|5 CLEAN SHEETS, 2006|World champion in 2006, with five clean sheets.|five clean sheets
casillas|SAINT IKER|A goalkeeper they called a saint.|San Iker|Saint Iker
yashin|KEEPER, BALLON D'OR|The only goalkeeper with a Ballon d'Or.|only goalkeeper
cech|THE HELMET|The keeper with the helmet.|headguard|helmet|head guard
kahn|DER TITAN|The Titan. Best player of the 2002 World Cup.|Titan
cafu|3 FINALS IN A ROW|Three World Cup finals in a row.|three (consecutive )?World Cup [Ff]inals
rcarlos|FREE KICK VS FRANCE|A free kick that science had to explain.|France.{0,300}free.kick|free.kick.{0,300}France
puyol|CAPTAIN OF BARCELONA|The captain with the lion's hair.|captain
busquets|THE INVISIBLE ONE|Watch the game and you miss him. Watch him and you see the game.|you (will )?see the whole game|whole game|del Bosque
lahm|LIFTED THE CUP IN RIO|He lifted the World Cup in Rio.|captain
schweini|WARRIOR OF THE FINAL|The warrior of the 2014 final.|2014 FIFA World Cup [Ff]inal
ballack|SCORED LIKE A STRIKER|A midfielder who scored like a striker.|midfielder
nedved|THE CZECH FURY|The Czech Fury.|Czech Fury|Furia Ceca
owen|18, AGAINST ARGENTINA|Eighteen years old, one run through Argentina's defense.|against Argentina
stoichkov|GOLDEN BOOT 1994|Top scorer of the American summer of 1994.|Golden Boot
lukaku|BELGIUM'S RECORD MAN|Nobody comes close to his goals for Belgium.|all-time (top|leading|record) ?(goal)?scorer|record goalscorer
mahrez|CHAMPION AT 5000-1|A champion with Leicester.|Leicester
hakimi|CHEEKY PENALTY, 2022|A cheeky chip against Spain sent Morocco to the quarters.|[Pp]anenka
vardy|NON-LEAGUE TO CHAMPION|From non-league to champion of England.|[Nn]on-[Ll]eague
donovan|GOAL VS ALGERIA|Stoppage time, Algeria, 2010. The whole country screamed.|Algeria
dempsey|DEUCE|Texas kid, twenty-nine seconds into a World Cup, goal.|(29|30) seconds|first minute
hsanchez|SOMERSAULT GOALS|He celebrated with somersaults in Madrid.|somersault
chicharito|LITTLE PEA|His name on the shirt means Little Pea.|[Ll]ittle pea
marquez|FIVE WORLD CUPS|Captain at five World Cups.|five World Cups|five (different )?(FIFA )?World Cup
valderrama|THAT HAIR|You would recognize this hair from space.|hair
dalglish|KING KENNY|King Kenny.|King Kenny
rush|LIVERPOOL'S RECORD MAN|Nobody scored more for Liverpool.|all-time (top|leading|record) ?(goal)?scorer|record goalscorer
inzaghi|BORN OFFSIDE|Ferguson said he must have been born offside.|born (in an )?offside
zanetti|THE TRACTOR|They called him the Tractor. He never stopped.|[Tt]ractor
fontaine|13 GOALS, ONE CUP|Thirteen goals in one single World Cup.|13 goals|thirteen goals
navas|3 IN A ROW|Three Champions Leagues in a row, from Costa Rica.|three consecutive|three (successive|straight)
okocha|SO GOOD THEY SANG|So good, they named him twice.|so good
baresi|6 RETIRED IN MILAN|His number six was retired in Milan.|retired
cannavaro|DEFENDER, BALLON D'OR|A defender with a Ballon d'Or, 2006.|Ballon d'Or
jairzinho|A GOAL EVERY GAME '70|He scored in every single game of the 1970 World Cup.|every (game|match)
socrates|THE DOCTOR|Captain, thinker, and a real doctor.|doctor
bebeto|ROCK THE BABY|He scored, then rocked an invisible baby.|rock|cradl
kempes|2 GOALS, 1978 FINAL|Two goals in the 1978 final, at home.|scored twice|two goals|brace
forlan|GOLDEN BALL 2010|Best player of the 2010 World Cup.|Golden Ball
valverde|THE LITTLE BIRD|The Little Bird, and he runs like three men.|[Bb]ird|Pajarito|Halcón
rice|2 FREE KICKS VS MADRID|Two free kicks against Real Madrid in one night.|free.kicks?
marta|17 WORLD CUP GOALS|Pelé himself said she plays like him in a skirt.|Pel[ée]
putellas|2 BALLONS IN A ROW|Two Ballon d'Ors in a row.|2021
bonmati|3 BALLON D'ORS|Three Ballon d'Ors in a row.|Ballon d'Or
hamm|158 GOALS, 2 CUPS|One hundred fifty-eight goals and two World Cups.|158
wambach|HEADER, MINUTE 122|A header in minute one hundred and twenty-two.|122nd
rapinoe|PURPLE HAIR, 2019|Best player and top scorer of the 2019 World Cup.|2019
sinclair|190 GOALS|More country goals than any human being.|190
lloyd|HAT-TRICK IN A FINAL|A hat trick in a World Cup final. Sixteen minutes.|(16|sixteen) minutes|16th minute
kerr|THE BACKFLIP|She scores, and then she does a backflip.|backflip
hegerberg|FIRST BALLON D'OR|The first woman ever to win the Ballon d'Or.|first (ever )?(recipient|winner)|inaugural
prinz|3 X WORLD'S BEST|Three times in a row the best in the world.|2003, 2004|three consecutive|three times in a row|2003.{0,5}2005
rodman|2ND PICK AT 18|Eighteen years old, second pick of the draft, gold medal.|second overall|2nd overall
sophia|TWO ON HER CUP DEBUT|Two goals in her first World Cup game.|Vietnam
renard|SIX FOOT TWO|Six foot two, the tower of Lyon.|1\.87
llilly|MOST CAPS EVER|Nobody on earth played more games for her country.|354
akers|10 GOALS, 1991|Ten goals at the first Women's World Cup.|ten goals|10 goals
bronze|ENGLAND'S ENGINE|European champion again and again at right back.|right.back
sawa|JAPAN'S CAPTAIN 2011|She equalized in the 2011 final, minute one hundred seventeen.|117th
formiga|SEVEN WORLD CUPS|Seven World Cups. Seven!|seven (FIFA )?(Women.s )?World Cups
lavelle|GOAL IN THE 2019 FINAL|She sealed the 2019 final with her left foot.|2019 (FIFA )?Women.s World Cup [Ff]inal|Bronze Ball
chastain|THE LAST PENALTY, 1999|She scored the last penalty in 1999, in front of ninety thousand.|penalty
horan|CAPTAIN FROM COLORADO|At eighteen she skipped college and went straight to Paris.|Colorado
swanson|GOLD MEDAL GOAL, 2024|She scored the goal that won gold in Paris.|gold medal match.{0,200}|only goal.{0,100}
lebron|3-1 DOWN, CHAMPION|Three to one down in the Finals, and he still won.|3.1 (deficit|lead)
jordan|SIX FOR SIX|Six Finals, six rings, six Finals MVPs.|six
curry|CHANGED THE THREE|Every kid now shoots from way downtown because of him.|three-point
kobe|81 POINTS|Eighty-one points in one game.|81
shaq|BROKE THE BACKBOARD|He broke backboards. Twice.|backboard
bird|3 MVPS IN A ROW|Three MVPs in a row, and he told you before he scored.|three consecutive
kareem|THE SKYHOOK|A shot nobody could block. The skyhook.|skyhook
russell|11 RINGS|Eleven rings. He ran out of fingers.|11
wilt|100 POINTS|One hundred points in one game.|100 points
duncan|THE BIG FUNDAMENTAL|The Big Fundamental.|Big Fundamental
durant|SLIM REAPER|Nearly seven feet, and he shoots like a guard.|Slim Reaper
jokic|THE JOKER|They call him the Joker, and he loves horses.|Joker
giannis|THE GREEK FREAK|The Greek Freak.|Greek Freak
luka|A PRO IN MADRID AT 16|At sixteen he played for Real Madrid.|Real Madrid
dirk|ONE LEG FADEAWAY|The one leg fadeaway, from Germany.|fadeaway
iverson|THE ANSWER|The Answer.|[Tt]he Answer
hakeem|THE DREAM SHAKE|The Dream Shake.|Dream Shake
wade|FLASH|They called him Flash.|Flash
garnett|THE BIG TICKET|The Big Ticket. Anything is possible!|Big Ticket
harden|THE BEARD|The Beard. That is the whole clue.|[Bb]eard
westbrook|MR. TRIPLE-DOUBLE|Nobody has more triple doubles.|triple-double
barkley|SIR CHARLES|Sir Charles.|Sir Charles
pippen|HIS PARTNER WORE 23|His partner wore number twenty-three.|Jordan
wemby|THE ALIEN|LeBron called him an alien.|LeBron
sga|MVP FROM CANADA|From Hamilton, Canada, to MVP.|Hamilton
stockton|MOST ASSISTS EVER|More assists than anybody. By a mile.|assists
nash|2 MVPS FROM CANADA|A kid from Canada, two MVP trophies.|MVP
clark|LOGO THREES|She shoots from the logo, and she sells out arenas.|logo
ajaw|SHE COLLECTS MVPS|She collects MVP trophies like postcards.|MVP
taurasi|6 OLYMPIC GOLDS|Six Olympic gold medals.|six
brady|PICK 199|One hundred and ninety-eight players were picked before him.|199th
mahomes|NO-LOOK PASS|He throws passes without looking.|no-look
peyton|OMAHA!|Omaha! Omaha!|Omaha
montana|JOE COOL|They called him Joe Cool.|Joe Cool
jrice|THE GOAT AT RECEIVER|He caught more than anybody, from a tiny college in Mississippi.|Mississippi Valley
rodgers|HAIL MARY MAN|He made the Hail Mary look like a plan.|Hail Mary
brees|NEW ORLEANS HERO|He gave New Orleans its first Super Bowl.|Super Bowl XLIV
emmitt|RUSHING KING|Nobody ran for more yards.|rushing yards
bsanders|RETIRED AT HIS PEAK|He retired, and the record was right there.|retire
payton|SWEETNESS|They called him Sweetness.|Sweetness
jallen|ZERO FBS OFFERS|Not one big college wanted him.|scholarship offer|no offers
lamar|UNANIMOUS MVP|All fifty votes. Unanimous MVP.|unanimous
kelce|KELCE BROTHERS BOWL|He played a Super Bowl against his own brother.|brother
moss|YOU GOT MOSSED|His name became a verb.|[Mm]ossed
marino|48 TDS IN 1984|Forty-eight touchdown passes, back in 1984.|48
elway|THE DRIVE|Ninety-eight yards. They just call it The Drive.|98
gronk|THE SPIKE|Nobody spiked a ball harder.|spike
eli|BEAT 18-0|He beat the team that never lost.|Super Bowl XLII
burrow|JOE SHIESTY|Sixty touchdown passes in one college season.|60 (passing |touchdown)
hurts|SUPER BOWL LIX MVP|Benched in a college final, MVP of a Super Bowl.|bench
watt|3 X BEST DEFENDER|Three times Defensive Player of the Year.|three.time|three times|3×
donald|3 X BEST DEFENDER|Three times Defensive Player of the Year, and only six foot one.|Defensive Player of the Year
dhenry|KING|A running back built like a truck. They call him King.|King
warner|FROM GROCERY STORE|He stocked shelves in a grocery store, then won it all.|grocery
jefferson|THE GRIDDY|He made the whole world dance the Griddy.|Griddy
saquon|THE BACKWARDS HURDLE|He jumped over a defender. Backwards.|backward
deion|PRIME TIME|Prime Time. Two sports at once.|Prime Time
serena|23 GRAND SLAMS|Twenty-three majors. She learned in Compton.|Compton
venus|5 WIMBLEDONS|Five Wimbledons, and a famous little sister.|sister
federer|8 WIMBLEDONS|Eight Wimbledons, not a drop of sweat.|eight
nadal|THE KING OF CLAY|The King of Clay.|King of Clay
djokovic|24 GRAND SLAMS|Twenty-four majors.|24
sampras|PISTOL PETE|Pistol Pete.|Pistol
agassi|ALL FOUR PLUS GOLD|All four majors and Olympic gold, with style.|Golden Slam
graf|GOLDEN SLAM 1988|All four majors plus gold, in one single year.|Golden Slam
navrat|9 WIMBLEDONS|Nine Wimbledon singles titles.|nine
evert|7 FRENCH OPENS|The queen of clay, with ice in her veins.|clay
coco|15, BEAT VENUS|At fifteen she beat her idol at Wimbledon.|Venus
alcaraz|YOUNGEST NUMBER ONE|The youngest number one in the men's rankings.|youngest.{0,80}([Nn]o\. ?1|number one)|(world )?[Nn]o\. ?1.{0,60}youngest
sinner|FROM SKIS TO COURT|He was a ski champion as a kid.|ski(er|ing)
borg|ICE BORG|Five Wimbledons in a row, and no emotion.|Ice
mcenroe|YOU CANNOT BE SERIOUS|You cannot be serious!|cannot be serious
connors|109 TITLES|One hundred and nine titles. Nobody has more.|109
seles|8 MAJORS AS A TEEN|Eight majors before she was twenty.|eight
sharapova|WIMBLEDON AT 17|Seventeen years old, Wimbledon champion.|(17|seventeen).{0,120}Wimbledon|Wimbledon.{0,120}(17|seventeen)
osaka|BEAT HER IDOL|She won her first major against her idol.|idol
swiatek|QUEEN OF PARIS|Four French Opens. Paris is her living room.|French Open
murray|77 YEARS OF WAITING|Britain waited seventy-seven years for him.|77|1936
ali|FLOAT LIKE A BUTTERFLY|Float like a butterfly.|[Bb]utterfly
tyson|CHAMPION AT 20|Heavyweight champion of the world at twenty.|youngest
mayweather|50-0|Fifty fights, zero losses.|50.0|undefeated
pacquiao|TITLES IN 8 DIVISIONS|World titles in eight weight classes.|eight(-| )(division|weight|different)
louis|THE BROWN BOMBER|Champion for almost twelve years.|Brown Bomber
marciano|49-0|Forty-nine and zero.|49.0|undefeated
robinson|THE FIRST SUGAR|They built the phrase pound for pound around him.|pound.for.pound
leonard|SUGAR, GOLD, 5 TITLES|Olympic gold, then titles in five weight classes.|five
foreman|CHAMPION AT 45|Heavyweight champion again. At forty-five.|45
frazier|SMOKIN' JOE|Smokin' Joe.|Smokin
holyfield|THE REAL DEAL|The Real Deal.|Real Deal
lewis|THE LION|The Lion, and always a chess board nearby.|chess
delahoya|THE GOLDEN BOY|The Golden Boy.|Golden Boy
canelo|CINNAMON|His nickname means cinnamon, because of the hair.|cinnamon
crawford|UNDISPUTED X 3|Undisputed in three weight classes.|undisputed
usyk|UNDISPUTED TWICE|Undisputed at cruiserweight, undisputed at heavyweight.|cruiserweight
rjj|MIDDLE TO HEAVY|He started as a middleweight and won a heavyweight title.|heavyweight
hagler|LEGALLY MARVELOUS|He legally changed his name to Marvelous.|legally|Marvelous
holmes|THE EASTON ASSASSIN|The best jab in the business, from Easton, Pennsylvania.|jab
shields|2 GOLDS FROM FLINT|From Flint, Michigan, to two Olympic golds.|Flint
fury|THE GYPSY KING|The Gypsy King.|Gypsy King
golovkin|TRIPLE G|Three letters. Triple G.|GGG
oscar|TRIPLE-DOUBLE SEASON|He averaged a triple double for a whole season, back in 1962.|triple-double
west|THE LOGO|The man on the most famous logo in sports.|logo
ant|ANT-MAN|They call him Ant-Man.|Ant-Man
platini|KING OF EURO 1984|He owned the European Championship of 1984.|1984
kocsis|75 GOALS, 68 GAMES|More than one goal a game for Hungary. Seventy-five in sixty-eight.|75
thoward|16 SAVES VS BELGIUM|Sixteen saves in one World Cup game.|16 against Belgium
yamal|YOUNGEST EURO SCORER|The youngest goalscorer the Euros have ever seen.|youngest (player to score|goalscorer|scorer)
griezmann|6 GOALS AT EURO 2016|Six goals at the 2016 Euros, in his own country.|Euro 2016
tatum|BANNER 18|He brought another banner to Boston in 2024.|2024
magic|ROOKIE, CENTER, 42|A rookie, starting at center in the Finals. Forty-two points.|42
bjk|BATTLE OF THE SEXES|She beat Bobby Riggs in the Battle of the Sexes.|Battle of the Sexes
miedema|100 GOALS FOR COUNTRY|More than a hundred goals for the Netherlands.|104|100 goals
isak|SWEDEN'S STRIKER|Tall, Swedish, and very expensive.|Newcastle
vanpersie|THAT FLYING HEADER|He flew, and headed one in against Spain.|diving header|Spain.{0,200}header'''
C={}
for l in L.split('\n'):
    k,t,s,rx=l.split('|',3);C[k]=(t,s,rx)
def fact(k,page):
    """the clue of this player if his page confirms it (looked up once a month), else None"""
    if k not in C: return None
    t,s,rx=C[k]
    def live(): return [t] if re.search(rx,re.sub(r'\s+',' ',flat(clean(S.read('w',page))).replace("''",'').replace('\u2019',"'").replace('&nbsp;',' '))) else []
    old=S.box('clues').get(k);v=old['v'] if old and old['v']==[t] and old['day']>str(S.datetime.date.today()-S.datetime.timedelta(days=30)) else S.saved('clues',k,live,lambda a,b,y:(b,b));return (t,s) if v==[t] else None

"""What can be compared: label on screen (max 22 letters), small print, how the number is written, weight, how it is said, kind."""
M={}
def add(dom,t):
    M[dom]={}
    for l in t.strip().split('\n'):
        k,lab,sub,fmt,w,say,kind=[x.strip() for x in l.split('|')];M[dom][k]=(lab,sub,fmt,float(w),say.split('/'),kind)
add('soccer','''wc|WORLD CUPS|WON|n|3|World Cups/The World Cup, the one everybody wants|title
bo|BALLON D'ORS|BEST PLAYER OF THE YEAR|n|3|Ballon d'Ors/Ballon d'Ors, the best in the world award|title
ag|CAREER GOALS|LEAGUE + COUNTRY|n|2.6|Goals, league and country together/All right, goals. League plus country|goal
wcg|WORLD CUP GOALS|FINAL TOURNAMENTS|n|2.7|Goals at World Cups/World Cup goals|goal
ig|GOALS FOR COUNTRY|SENIOR NATIONAL TEAM|n|2.2|Goals for country/Now in the national team shirt|goal
uc|CHAMPIONS LEAGUES|INCL. EUROPEAN CUPS|n|2.3|Champions Leagues/Kings of Europe. Champions League titles|title
gpg|GOALS PER GAME|LEAGUE + COUNTRY|r|2|Goals per game/Forget the total. Goals per game|rate
ucg|CHAMPIONS LEAGUE GOALS|MAIN ROUNDS|n|2.2|Champions League goals/Big European nights. Champions League goals|goal
cg|LEAGUE GOALS|DOMESTIC LEAGUES ONLY|n|1.6|League goals/Week in, week out. League goals|goal
big|BIG TROPHIES|LEAGUE, EUROPE, COUNTRY|n|1.8|Big trophies, club and country/Everything heavy and shiny|title
co|CONTINENTAL TITLES|WITH THE COUNTRY|n|1.5|Euros, Copas, continental titles/Champion of the continent|title
lg|LEAGUE TITLES|ALL COUNTRIES|n|1.4|League titles/Champion of the league|title
ic|GAMES FOR COUNTRY|SENIOR NATIONAL TEAM|n|1.2|Games for country/Who showed up more for his country|goal
ol|OLYMPIC GOLDS||n|2|Olympic gold/Olympic gold medals|title''')
add('women','''wc|WORLD CUPS|WOMEN'S WORLD CUP|n|3|World Cups/The World Cup, the big one|title
bo|BALLON D'ORS|BALLON D'OR FÉMININ|n|3|Ballon d'Ors/Best in the world awards, Ballon d'Ors|title
ag|CAREER GOALS|LEAGUE + COUNTRY|n|2.4|Goals, league and country together|goal
ig|GOALS FOR COUNTRY|SENIOR NATIONAL TEAM|n|2.6|Goals for country/Now in the national team shirt|goal
wcg|WORLD CUP GOALS|WOMEN'S WORLD CUP|n|2.7|Goals at World Cups|goal
uc|CHAMPIONS LEAGUES|INCL. UEFA WOMEN'S CUP|n|2.2|Champions Leagues/Queens of Europe|title
gpg|GOALS PER GAME|LEAGUE + COUNTRY|r|2|Goals per game|rate
ic|GAMES FOR COUNTRY|SENIOR NATIONAL TEAM|n|1.8|Games for country/Who showed up more|goal
cg|LEAGUE GOALS|DOMESTIC LEAGUES ONLY|n|1.6|League goals|goal
ol|OLYMPIC GOLDS||n|2|Olympic gold|title''')
add('club','''uc|EUROPEAN CUPS|INCL. CHAMPIONS LEAGUE|n|3|European Cups/The big one in Europe, Champions Leagues|title
lg|LEAGUE TITLES|IN THEIR OWN COUNTRY|n|2.6|League titles/Champions at home|title
h2h|HEAD TO HEAD|GAMES WON|n|3.2|And when they play each other/Head to head|goal
bo|BALLON D'ORS|WON BY THEIR PLAYERS|n|2.2|Ballon d'Ors won in their shirt/Best in the world awards, won here|title
uf|EUROPEAN CUP FINALS|PLAYED|n|2|Finals in Europe's biggest cup|goal
cu|DOMESTIC CUPS|MAIN NATIONAL CUP|n|1.8|Domestic cups/Cup fever. National cups|title
uw|EUROPEAN CUP WINS|GAMES WON|n|1.9|Games won in the Champions League|goal
cw|CLUB WORLD CUPS|SINCE 2000|n|1.8|Club World Cups/World champions, the club version|title
el|EUROPA LEAGUES|INCL. UEFA CUP|n|1.6|Europa Leagues|title
sc|UEFA SUPER CUPS||n|1.2|European Super Cups|title
gs|GOLDEN SHOES|EUROPE'S TOP SCORER|n|1.5|Golden Shoes, for Europe's top scorer|title
lib|LIBERTADORES|SOUTH AMERICA'S CROWN|n|3|The Copa Libertadores|title
cap|STADIUM SEATS|CAPACITY|n|1.7|How many people fit in the house/Stadium seats|goal
since|FOUNDED|OLDER WINS|y|1.3|Who was there first/Founding year, older wins|old
mc|MLS CUPS|WON|n|3|MLS Cups/The big one, MLS Cups|title
ss|SUPPORTERS' SHIELDS|BEST REGULAR SEASON|n|2.2|Best regular season, the Supporters' Shield|title
uo|US OPEN CUPS|WON|n|1.9|US Open Cups|title
se|MLS SEASONS|PLAYED|n|1.2|Seasons in the league|goal
cc|CONTINENTAL CUPS|CONCACAF CHAMPIONS|n|2.6|Champions of the continent|title''')
add('nation','''wt|WORLD CUPS|WON|n|3|World Cups/The one that matters, World Cups|title
wf|DECIDING MATCHES|WORLD CUP TITLE GAMES|n|2.2|How often they played for the title|goal
wg|WORLD CUP GOALS|ALL TOURNAMENTS|n|2.4|World Cup goals, all time|goal
ww|WORLD CUP WINS|GAMES WON|n|2.3|World Cup games won|goal
wp|WORLD CUPS PLAYED|TOURNAMENTS|n|1.9|World Cups they qualified for/How often they made it to the party|goal
t4|TOP FOUR FINISHES|AT WORLD CUPS|n|1.9|Top four finishes|goal
wm|WORLD CUP GAMES|PLAYED|n|1.3|World Cup games played|goal
ct|CONTINENTAL TITLES|EURO OR COPA AMÉRICA|n|2|Champions of their continent|title''')
add('team','''ch|CHAMPIONSHIPS|WON|n|3|Championships/Rings. The only thing that counts|title
fi|FINALS PLAYED||n|2.2|How often they played for it all|goal
mv|MVP SEASONS|BY THEIR PLAYERS|n|2.3|MVPs in their jersey|title
fm|FINALS MVPS|BY THEIR PLAYERS|n|1.8|MVPs of the big stage|title
am|ALL-STAR MVPS|BY THEIR PLAYERS|n|1.5|All-Star Game MVPs|title
pf|SUPER BOWL POINTS|SCORED, ALL TIME|n|1.9|Points scored in Super Bowls|goal
since|FOUNDED|OLDER WINS|y|1.2|Who was there first|old''')
add('nba','''ch|NBA TITLES|WON|n|3|Championships/Rings. We start with the rings|title
mvp|MVP AWARDS|REGULAR SEASON|n|3|MVP awards/Best player of the season, MVPs|title
fm|FINALS MVPS|SINCE 1969|n|2.4|Finals MVPs/Best player when it mattered most|title
pts|CAREER POINTS|REGULAR SEASON|n|2.6|Points. All of them/Career points|goal
ppg|POINTS PER GAME|REGULAR SEASON|r1|2.3|Points per game/Every single night. Points per game|rate
st|ALL-STAR GAMES|SELECTIONS|n|1.7|All-Star selections|goal
a1|ALL-NBA FIRST TEAMS|SELECTIONS|n|1.6|First Team All-NBA|goal
sc|SCORING TITLES|SEASONS WON|n|2|Scoring titles|title
reb|CAREER REBOUNDS|REGULAR SEASON|n|1.6|Rebounds|goal
ast|CAREER ASSISTS|REGULAR SEASON|n|1.7|Assists|goal
ol|OLYMPIC GOLDS||n|1.7|Olympic gold|title
ht|HEIGHT|TALLER WINS|h|.6|Height|size''')
add('wnba','''ch|WNBA TITLES|WON|n|3|Championships|title
mvp|MVP AWARDS|REGULAR SEASON|n|3|MVP awards|title
fm|FINALS MVPS||n|2.4|Finals MVPs|title
st|ALL-STAR GAMES|SELECTIONS|n|1.7|All-Star selections|goal
a1|ALL-WNBA FIRST TEAMS|SELECTIONS|n|1.6|First Team All-WNBA|goal
sc|SCORING TITLES|SEASONS WON|n|2|Scoring titles|title
ol|OLYMPIC GOLDS||n|1.9|Olympic gold|title
ht|HEIGHT|TALLER WINS|h|.8|Height|size''')
add('nfl','''ch|SUPER BOWLS|WON|n|3|Super Bowls/Rings. We start with the rings|title
mvp|NFL MVPS|AP AWARD|n|3|MVP awards/Best player of the season, MVPs|title
fm|SUPER BOWL MVPS||n|2.4|Super Bowl MVPs|title
st|PRO BOWLS|SELECTIONS|n|1.7|Pro Bowls|goal
a1|FIRST-TEAM ALL-PROS|SELECTIONS|n|1.9|First Team All-Pro|goal
ptd|TOUCHDOWN PASSES|REGULAR SEASON|n|2.6|Touchdown passes/Points on the board. Touchdown passes|goal
pyd|PASSING YARDS|REGULAR SEASON|n|2.3|Passing yards|goal
ryd|RUSHING YARDS|REGULAR SEASON|n|2.2|Rushing yards/On the ground. Rushing yards|goal
rtd|RUSHING TOUCHDOWNS|REGULAR SEASON|n|2.2|Rushing touchdowns|goal
cyd|RECEIVING YARDS|REGULAR SEASON|n|2.3|Receiving yards|goal
ctd|TOUCHDOWN CATCHES|REGULAR SEASON|n|2.4|Touchdown catches|goal
rec|CATCHES|REGULAR SEASON|n|1.9|Catches|goal
sk|SACKS|REGULAR SEASON|n|2.5|Sacks|goal
ht|HEIGHT|TALLER WINS|h|.6|Height|size''')
add('tennis','''gs|GRAND SLAM TITLES|SINGLES|n|3|Grand Slams/The majors, all four of them|title
ao|AUSTRALIAN OPENS|SINGLES|n|1.9|Australian Opens/Down under. Australian Opens|title
fo|FRENCH OPENS|SINGLES|n|2|French Opens/On the clay in Paris|title
wi|WIMBLEDONS|SINGLES|n|2.3|Wimbledon titles/The holy grass. Wimbledon|title
uo|US OPENS|SINGLES|n|2.2|US Opens/New York nights. US Opens|title
ti|CAREER TITLES|SINGLES|n|2.2|Titles, all tournaments|title
wn|MATCHES WON|SINGLES|n|1.8|Matches won|goal
wk|WEEKS AT NUMBER ONE|WORLD RANKING|n|2.4|Weeks at number one/Weeks on the throne|goal
ol|OLYMPIC GOLDS|SINGLES + DOUBLES|n|1.8|Olympic gold|title
ht|HEIGHT|TALLER WINS|h|.6|Height|size''')
add('boxing','''wn|FIGHTS WON|PROFESSIONAL|n|2.6|Fights won/Wins|goal
ko|KNOCKOUTS|PROFESSIONAL|n|3|Knockouts/Lights out. Knockouts|goal
kop|KNOCKOUT RATE|OF ALL WINS|p|2.4|How often did a win end in a knockout|rate
fi|PRO FIGHTS|TOTAL|n|1.6|Professional fights|goal
rc|REACH|IN INCHES|i|1.6|Reach/How long are those arms|reach
ht|HEIGHT|TALLER WINS|h|.9|Height|size
ol|OLYMPIC GOLDS||n|2|Olympic gold|title''')
add('cross','''cht|LEAGUE TITLES|WITH THEIR TEAMS|n|3|League titles, whatever the league/Champions with their team|title
aw|BEST PLAYER AWARDS|BALLON D'OR / MVP|n|3|Best in the business awards, Ballon d'Or or MVP|title
fol|INSTAGRAM FOLLOWERS|MILLIONS|m|2.6|Instagram followers|goal
ol|OLYMPIC GOLDS||n|2|Olympic gold|title
ht|HEIGHT|TALLER WINS|h|1.6|Height. Yes, that counts today|size
yr|FIRST PRO YEAR|EARLIER WINS|y|1.2|Who turned pro first|old''')
SAME=[{'cg','ag'},{'cg','gpg'},{'lg','big'},{'ig','ag'},{'uc','uf'},{'uf','uw'},{'wm','ww'},{'wm','wp'},{'wt','wf'},{'wf','t4'},{'ch','fi'},{'fi','pf'},{'ptd','pyd'},{'wn','fi'},{'rc','ht'},{'ko','kop'},{'ctd','rec'},{'cyd','rec'},{'fi','ko'},{'pts','ppg'}]

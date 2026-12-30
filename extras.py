"""Looks of people who only turn up in record lists. Stylised, like everybody else: skin, hair, beard, shirt colours, number."""
from players import KIT,kit
T=dict(vik='#4f2b80 #f5b921 #ffffff #4f2b80 plain',bill='#1f4fa3 #c4152a #ffffff #1f4fa3 plain',eag='#17503f #c8ccd0 #ffffff #17503f plain',card='#a01f33 #ffffff #ffffff #a01f33 plain',nin='#a5161d #c9a44a #c9a44a #a5161d plain',chg='#7db8e8 #f5b921 #ffffff #1c2c5e plain',bro='#5a3a22 #f0702a #ffffff #5a3a22 plain',pack='#1f4a38 #f5b921 #f5b921 #ffffff plain',clip='#c4152a #1f3a8f #ffffff #c4152a plain',net='#17181c #ffffff #17181c #17181c plain',sac='#5a2d82 #c8ccd0 #17181c #17181c plain',hawk='#c4152a #f5b921 #c4152a #ffffff plain',cel='#14713d #ffffff #14713d #ffffff plain',den='#15294f #f5b921 #15294f #ffffff plain',uta='#24305e #f5b921 #24305e #ffffff plain',gsw='#1f4f9f #f5b921 #1f4f9f #f5b921 plain',por='#17181c #c4152a #17181c #17181c plain',ind='#1c2c5e #f5b921 #1c2c5e #1c2c5e plain',jets='#17503f #ffffff #ffffff #17503f plain',bear='#15233f #e0701c #ffffff #15233f plain',w='#f4f4f0 #1f3a8f #f4f4f0 #ffffff plain',quake='#1f4fa3 #17181c #1f4fa3 #1f4fa3 plain',pan='#2b8fd8 #17181c #c8ccd0 #17181c plain',gia='#1f3a8f #c4152a #c8ccd0 #1f3a8f plain',ste='#17181c #f5b921 #f5b921 #17181c plain',sea='#1c2c5e #7ab648 #1c2c5e #1c2c5e plain',buc='#a5161d #c8ccd0 #c8ccd0 #a5161d plain')
X={}
# key|name|full name|sport|number|skin|hair|hair colour|beard|build|kit (country code or team)|m/w
for l in '''x_daei|ALI DAEI|Ali Daei|soccer|10|2|crop|black|moustache|tall|ir|m
x_chhetri|CHHETRI|Sunil Chhetri|soccer|11|3|crop|black|stubble|short|in|m
x_wondo|WONDOLOWSKI|Chris Wondolowski|soccer|8|0|crop|brown|stubble|lean|quake|m
x_kamara|KEI KAMARA|Kei Kamara|soccer|23|5|braids|black|goatee|tall|sl|m
x_milner|MILNER|James Milner|soccer|7|0|crop|brown|stubble|strong|gb-eng|m
x_gento|PACO GENTO|Paco Gento|soccer|11|1|slick|black||short|es|m
x_giggs|GIGGS|Ryan Giggs|soccer|11|1|curly|black|stubble|lean|gb-wls|m
x_vela|CARLOS VELA|Carlos Vela|soccer|10|1|side|black|stubble|lean|mx|m
x_schloss|LLORIS|Hugo Lloris|soccer|1|1|crop|brown|stubble|tall|fr|m
x_guardado|GUARDADO|Andrés Guardado|soccer|18|2|crop|black|stubble|lean|mx|m
x_cobi|COBI JONES|Cobi Jones|soccer|13|3|dreads|black||lean|us|m
x_bradley|M. BRADLEY|Michael Bradley|soccer|4|0|bald|brown|stubble|strong|us|m
x_altidore|ALTIDORE|Jozy Altidore|soccer|17|5|crop|black|full|strong|us|m
x_ochoa|OCHOA|Guillermo Ochoa|soccer|13|2|curly|black|stubble|tall|mx|m
x_jimenez|R. JIMÉNEZ|Raúl Jiménez|soccer|9|1|side|black|stubble|tall|mx|m
x_godin|GODÍN|Diego Godín|soccer|3|1|side|black|stubble|strong|uy|m
x_alexis|A. SÁNCHEZ|Alexis Sánchez|soccer|7|2|crop|black|stubble|short|cl|m
x_giroud|GIROUD|Olivier Giroud|soccer|9|0|quiff|black|full|tall|fr|m
x_podolski|PODOLSKI|Lukas Podolski|soccer|10|0|crop|blond||strong|de|m
x_riva|GIGI RIVA|Gigi Riva|soccer|11|1|side|black||lean|it|m
x_depay|DEPAY|Memphis Depay|soccer|10|4|crop|black|goatee|strong|nl|m
x_suker|ŠUKER|Davor Šuker|soccer|9|0|side|brown||lean|hr|m
x_perisic|PERIŠIĆ|Ivan Perišić|soccer|4|0|crop|brown|stubble|tall|hr|m
x_mascherano|MASCHERANO|Javier Mascherano|soccer|14|1|bald|black|stubble|short|ar|m
x_yekini|YEKINI|Rashidi Yekini|soccer|9|5|crop|black||strong|ng|m
x_osimhen|OSIMHEN|Victor Osimhen|soccer|9|5|crop|blond||lean|ng|m
x_musa|AHMED MUSA|Ahmed Musa|soccer|7|5|crop|black||short|ng|m
x_jdavid|JONATHAN DAVID|Jonathan David|soccer|10|5|crop|black||lean|ca|m
x_larin|CYLE LARIN|Cyle Larin|soccer|9|5|crop|black|stubble|tall|ca|m
x_hutch|HUTCHINSON|Atiba Hutchinson|soccer|13|4|crop|black|stubble|tall|ca|m
x_cahill|TIM CAHILL|Tim Cahill|soccer|4|2|crop|black||short|au|m
x_endo|ENDŌ|Yasuhito Endō|soccer|7|1|side|black||lean|jp|m
x_kamamoto|KAMAMOTO|Kunishige Kamamoto|soccer|15|1|slick|black||strong|jp|m
x_cha|CHA BUM-KUN|Cha Bum-kun|soccer|11|1|side|black||strong|kr|m
x_eriksen|ERIKSEN|Christian Eriksen|soccer|10|0|crop|blond|stubble|lean|dk|m
x_aboubakar|ABOUBAKAR|Vincent Aboubakar|soccer|10|5|crop|black|stubble|strong|cm|m
x_song|SONG|Rigobert Song|soccer|4|5|dreads|blond||strong|cm|m
x_pauleta|PAULETA|Pauleta|soccer|9|1|side|black||lean|pt|m
x_moutinho|MOUTINHO|João Moutinho|soccer|8|1|crop|black|stubble|short|pt|m
x_rapid|CARVAJAL|Dani Carvajal|soccer|2|1|crop|brown|full|lean|es|m
x_pearce|PEARCE|Christie Pearce|soccer|3|3|ponytail|black||strong|us|w
x_popp|POPP|Alexandra Popp|soccer|11|0|ponytail|blond||strong|de|w
x_paul|CHRIS PAUL|Chris Paul|nba|3|4|crop|black|goatee|short|clip|m
x_kidd|JASON KIDD|Jason Kidd|nba|5|3|bald|black|goatee|strong|net|m
x_hayes|ELVIN HAYES|Elvin Hayes|nba|11|5|crop|black|goatee|tall|ind|m
x_mutombo|MUTOMBO|Dikembe Mutombo|nba|55|5|crop|black||tall|hawk|m
x_eaton|MARK EATON|Mark Eaton|nba|53|0|crop|brown|full|tall|uta|m
x_payton|GARY PAYTON|Gary Payton|nba|20|5|bald|black|goatee|lean|sea|m
x_klay|KLAY THOMPSON|Klay Thompson|nba|11|3|crop|black|goatee|tall|gsw|m
x_rallen|RAY ALLEN|Ray Allen|nba|20|4|bald|black||lean|cel|m
x_lillard|LILLARD|Damian Lillard|nba|0|4|crop|black|full|strong|por|m
x_parish|PARISH|Robert Parish|nba|00|5|crop|black|goatee|tall|cel|m
x_carter|VINCE CARTER|Vince Carter|nba|15|4|bald|black|goatee|strong|net|m
x_adebayo|ADEBAYO|Bam Adebayo|nba|13|5|crop|black|goatee|strong|hawk|m
x_dthompson|D. THOMPSON|David Thompson|nba|33|4|afro|black|moustache|lean|den|m
x_moses|MOSES MALONE|Moses Malone|nba|2|5|crop|black|goatee|strong|clip|m
x_fitz|FITZGERALD|Larry Fitzgerald|nfl|11|4|dreads|black|goatee|strong|card|m
x_owens|TERRELL OWENS|Terrell Owens|nfl|81|5|bald|black|goatee|strong|eag|m
x_bruce|BRUCE SMITH|Bruce Smith|nfl|78|5|crop|black|goatee|strong|bill|m
x_reggie|REGGIE WHITE|Reggie White|nfl|92|4|crop|black|full|strong|pack|m
x_greene|KEVIN GREENE|Kevin Greene|nfl|91|0|long70|blond|full|strong|pan|m
x_peppers|PEPPERS|Julius Peppers|nfl|90|4|bald|black|goatee|tall|pan|m
x_gore|FRANK GORE|Frank Gore|nfl|21|5|dreads|black|goatee|strong|nin|m
x_lt|TOMLINSON|LaDainian Tomlinson|nfl|21|5|crop|black|goatee|strong|chg|m
x_carter2|CRIS CARTER|Cris Carter|nfl|80|4|crop|black||lean|vik|m
x_witten|JASON WITTEN|Jason Witten|nfl|82|0|crop|brown|stubble|strong|gia|m
x_krause|PAUL KRAUSE|Paul Krause|nfl|22|0|side|brown||lean|vik|m
x_tunnell|TUNNELL|Emlen Tunnell|nfl|45|4|crop|black||strong|gia|m
x_woodson|ROD WOODSON|Rod Woodson|nfl|26|3|crop|black|moustache|strong|ste|m
x_jbrown|JIM BROWN|Jim Brown|nfl|32|4|crop|black||strong|bro|m
x_unitas|UNITAS|Johnny Unitas|nfl|19|0|crop|brown||lean|bill|m
x_brad|BRADSHAW|Terry Bradshaw|nfl|12|0|receding|blond||strong|ste|m
x_starr|BART STARR|Bart Starr|nfl|15|0|crop|brown||lean|pack|m
x_court|COURT|Margaret Court|tennis||0|side|brown||tall|w|w
x_wills|WILLS MOODY|Helen Wills Moody|tennis||0|bun|brown||lean|w|w
x_laver|ROD LAVER|Rod Laver|tennis||0|side|ginger||short|w|m
x_emerson|ROY EMERSON|Roy Emerson|tennis||0|slick|black||lean|w|m
x_lendl|IVAN LENDL|Ivan Lendl|tennis||0|side|brown||tall|w|m
x_hewitt|HEWITT|Lleyton Hewitt|tennis||0|shaggy|blond||lean|w|m
x_hingis|HINGIS|Martina Hingis|tennis||0|ponytail|brown||lean|w|w
x_wklit|W. KLITSCHKO|Wladimir Klitschko|boxing||0|crop|brown||tall|bill|m
x_wilder|WILDER|Deontay Wilder|boxing||4|braids|black|full|tall|bear|m'''.split('\n'):
    k,n,f,s,no,sk,h,hc,bd,bu,c,g=l.split('|');X[k]=dict(n=n,full=f,no=no,kit=kit({**KIT,**T,'ir':'#f4f4f0 #c4152a #f4f4f0 #f4f4f0 plain','in':'#3a7fd0 #ffffff #3a7fd0 #3a7fd0 plain','sl':'#1f8a4c #3a7fd0 #ffffff #1f8a4c plain'}[c]),sk=int(sk),hair=h,hc=hc,beard=bd,sport=s,build=bu,role='f',f=g)

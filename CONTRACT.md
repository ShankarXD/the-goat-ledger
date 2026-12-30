# The GOAT Ledger – shared plan (read all of it, build only your part)
Automated Facebook + Instagram page about football (soccer): players, legends, clubs, records, true stories; one reel in four is about US sports (NBA, NFL, boxing, tennis). Viewers: United States, 15+. Runs alone on GitHub Actions for a year. 3 reels a day Mon-Fri, 4 on Sat/Sun, 2 image posts a day.
Signature idea nobody else has: **a giant antique record book with gold edges (the Ledger) lies on the centre circle of a floodlit night stadium. Its pages turn, and sculpted 3D athletes rise out of the page.** Every reel is a numbered entry ("ENTRY 0147"). At the end the winner is stamped/written into the Ledger. Look: cinematic night stadium, warm gold + deep green-black + ivory; premium documentary meets collectible figures. NOT neon, NOT generic AI template, NOT cartoons, no frames/borders round the video, no emojis on screen.

## Hard rules
- Everything true. Numbers are fetched live (Wikipedia/Wikidata) when a reel is made and checked; stories only use facts found in the fetched source text. No scandals, crime, abuse, suicide, health gossip, private life of living people, no betting, no insults. Every athlete treated with respect; "better" always means "more of this number".
- No photos of real people, no club badges, no sponsor/brand logos, no league logos, no copies of official trophies (World Cup, UCL, NBA, Lombardi…): a generic gold cup is used. Kits = plain colours/stripes and a number. Clubs are written as text.
- Figures are stylised generic athletes: skin tone, hair, beard, kit colours, number. No attempt at a real face.
- No "tag a friend / share / save / follow" engagement bait. A real question is fine. 5 hashtags.
- English for US viewers: "soccer" in captions and hashtags; on screen and in the voice avoid the bare word "football" unless obvious.
- Repo is PUBLIC and logs are public: never print keys, tokens, insights. No personal names/e-mails/phone numbers of the owner anywhere.
- 1080x1920, 60 fps, 30-40 s. Safe area: nothing important in the top 220 px, bottom 380 px, right 130 px (below y=900). Smallest text 44 px.
- Code: compact but readable, few files, short comments that say why. No new npm/pip packages without need (three 0.188, playwright-core, meshoptimizer; numpy, scipy, soundfile, kokoro-onnx, faster-whisper).
- First 1.5 s must already show the conflict (the two/more athletes + the question + a moving camera). Something new on screen at least every 2 s. The payoff comes last. The last second must cut cleanly into the first (loop).

## One film = one JSON file `out/<id>.json`  (ids: letters+digits, e.g. d0012)
{ id, format, seed, no (entry number), sport:'soccer'|'nba'|'nfl'|'boxing'|'tennis',
  title:"PELÉ VS MESSI", hook:"WHO SCORED MORE?" (max 5 words), ask:"WHO IS YOUR NUMBER ONE?",
  who:{ key:{ n:"MESSI", full:"Lionel Messi", no:"10", kit:{a:'#shirt',b:'#second',s:'#shorts',k:'#socks',p:'plain'|'stripes'|'hoops'|'halves'|'sash'|'pin'}, sk:0-5 (0 pale..5 very dark), hair:'crop|side|quiff|curly|curlymop|afro|dreads|shoulder|long70|ponytail|bun|mohawk|bald|receding|slick|wavy|shaggy|wedge|braids', hc:'black|brown|blond|ginger|grey', beard:''|'stubble'|'goatee'|'full'|'moustache', sport, build:'lean'|'strong'|'tall'|'short', role:'f|m|d|g|…', f:'m'|'w' } },
  clubs:{ key:{ n:"REAL MADRID", kit:{…}, since:1902, from:"Madrid" } },
  beats:[ { kind, say:"narration line", …data } ],      // say may be "" for silent beats
  caption:{ title, text, tags }, src:["https://…"] }
say.py adds: beat.t0/t1 (s), words:[[word,t0,t1]…], dur, sfx, and writes out/<id>.wav (final mix, 48 kHz stereo). Beat length follows the voice (min lengths below). So: topics.py -> say.py -> render.mjs (film.js) -> run.py posts.

### Beat kinds (the whole visual vocabulary)
hook   {who:[keys] or clubs:[keys], text}             1.6-3 s  all contestants at once, big question, fast camera
intro  {who|club, line}                               1.2-2.5  one rises from the page, name + one line
duel   {label, sub, a:{k,v,txt}, b:{k,v,txt}, win:'a'|'b'|'tie', score:[a,b]}  3.5-6  numbers race up as two physical things (stacks of balls, cups, gold bars, light towers); winner reacts, loser too
count  {label, sub, k, v, txt}                        2-4      one huge number growing in the world
rank   {label, rows:[{k|n,v,txt}] worst first, best last} 4-9  rows/plinths appear one by one, number 1 last
race   {label, times:[…], series:{key:[…]}, txt:{key:"…"}}  8-14  figures run on lanes across the pitch as the years tick
clue   {n, type:'club'|'year'|'country'|'number'|'trophy'|'text', text, sub, kit?}  2-4  guess-the-player: dark unlit statue in the middle, clues land around it
wait   {text, sec:3}                                  2.5-3.5  countdown before the reveal
reveal {k, line}                                      2-4      lights slam on, statue turns to full colour, name
scene  {place, who:[{k,act,x?,kid?:true}], prop?, text?, cam?}  2-5  true story shots. place: stadium|training|street|dressing|tunnel|hospital|home|rain|snow|airport|podium|court|ring|gridiron. act: stand|walk|run|kick|header|save|jump|celebrate|kneel|sit|sad|point|lift|carry|hug|shake|juggle|dribble|dunk|throw|punch|serve|sign|sleep
verdict{win:key|null, score:[a,b], line}              2.5-4.5  winner on the Ledger, gold cup, confetti, stamp
ask    {text}                                         1.8-3    question; camera flows back to the first frame
### Formats (topics.py): duel (2 players, 5 rounds) · clubwar (2 clubs, 5 rounds) · goatrace (3-4 players, race) · guess (guess the player from clubs/years/countries) · story (true story of a player/club/match, 10-14 scenes, twist last) · top (top 5 record list) · whatif/number ("one number that makes no sense") · us (duel/race/guess/top/story with US stars, also cross-sport such as Messi vs LeBron followers/titles)

## JS API (ES modules, served from the repo root; three via /node_modules/three/build/three.module.js in head.html's import map)
figure.js (agent FIGURES):  await loadModels('models.bin'); makeFigure(whoSpec,{kid}) -> { root:Group (feet at y=0, 1.8 m tall, faces +z), act(name, t, k=1) (sets the full pose for time t in s; pure function of t), ball?:Object3D, statue(u) (0 = full colour … 1 = dark bronze silhouette), height }; prop(name) -> Mesh/Group (names in models list: ball basketball gridball glove racket cup crown goldbar plinth ledgerCover ledgerPages quill stamp goat bench suitcase bed door lamp cone goal hoop…); names().
stage.js (agent STAGE): makeStage(renderer) -> { S, C, set(place,opts), ledger:{ open(u), turn(i,u), rise(object,u,x,z), write(text,u) }, board({w,h}) -> {mesh, draw(fn(ctx2d))}, text3d(str,{size,gold}) -> Object3D, stack(kind,{x,z}) -> {to(v,u)}, confetti(t), flash(t), beams(k), crowd(k), focus(obj), cam(pos,look,fov), tick(t), render() }.
film.js (agent FILM): window.TL={fps:60,frames,…}, window.ready, window.draw(f)->dataURL jpeg .92, window.cover()->jpeg 1080x1920 thumbnail. Pure function of the frame number (any frame can be drawn first; 8 machines draw stretches).
Drawing runs on SwiftShader (no GPU): at most ~2.5 s per frame at 1080x1920 on one core, less is better.

## Test here
CHROME=$(ls /opt/pw-browsers/chromium*/chrome-linux*/chrome | head -1 or `find / -name chrome -type f -path '*chrome-linux*' 2>/dev/null | head -1`); `node render.mjs <id> still 0,120,…` writes out/s_<id>_<f>.jpg. Look at every picture yourself (Read tool). The cloud shell cannot reach Wikipedia; DATA tests on the user's Mac through mcp__remote-devices__Desktop_Commander__start_process, only inside /tmp/gl-*, nothing else there may be touched.
Example films for tests: out/ex_duel.json, out/ex_club.json, out/ex_guess.json, out/ex_story.json, out/ex_race.json (timed, so JS agents need no voice).
Commit only your own files: `git add <files> && git commit -m "…"` in /home/claude/gl. Never push, never post, never deploy.

## Interface between DATA / CARDS / POSTING (added)
1. `python3 topics.py list` prints one JSON array, offline and fast: [{"t":"<unique stable id, [A-Za-z0-9_.:-]{1,80}>","format":"duel|clubwar|goatrace|guess|story|top|number","sport":"soccer|nba|nfl|boxing|tennis|mixed","who":["messi","ronaldo"],"text":"one line pitch in English for scoring","d":<planned day 1..365, optional>}]. US entries keep their real format; sport tells that they are US. run.py chooses by viral score, plan.json's day is only a hint (first 14 days are preferred).
2. `python3 topics.py make <t> <id>` writes out/<id>.json, exit 0; any failure = other exit code. Entry number comes in env ENTRY_NO (put it in "no").
3. `python3 cards.py make auto <id>`: env CARD_USED = JSON array of card topic ids already used, CARD_RECENT = JSON array of reel topics of the last 7 days, newest first. out/<id>.card.json = {"topic","caption":{"title","text","tags"},"files":["out/<id>_1.jpg",…]}.

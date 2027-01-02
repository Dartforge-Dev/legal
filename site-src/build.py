#!/usr/bin/env python3
"""Writes the DartForge web pages. Run from the repo root: python3 site-src/build.py
Each page is one dict below. The checkout chart comes from the app itself (site-src/checkouts.txt, ResultSharingTest)."""
import html, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://dartforge-dev.github.io/legal/"
def store(src): return "https://play.google.com/store/apps/details?id=com.selwynsmart.dartforge.cloud&amp;referrer=utm_source%3Dweb%26utm_medium%3D" + src

CSS = """
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#0b1422;--card:#111c2e;--line:#22324d;--blue:#4fa8ff;--btn:#1e6fd0;--text:#e8eaf0;--soft:#a9b4c6;--gold:#ffb300}
body{background:var(--bg);color:var(--text);font:400 17px/1.65 Barlow,system-ui,sans-serif;min-height:100vh}
a{color:var(--blue)}a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
header,main,footer{max-width:860px;margin:0 auto;padding:20px}
header{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}header img{height:30px;display:block}
nav{display:flex;gap:18px;flex-wrap:wrap}nav a{color:var(--soft);text-decoration:none;font-weight:600}nav a:hover{color:var(--text)}
h1,h2{font-family:'Bebas Neue',Impact,sans-serif;font-weight:400;letter-spacing:.02em;line-height:1.05;text-wrap:balance}
h1{font-size:clamp(2.5rem,8vw,4rem);margin:0 0 12px}h2{font-size:1.9rem;margin:36px 0 10px;color:#fff}
p{margin:0 0 14px;max-width:66ch}ul,ol{margin:0 0 16px 22px}li{margin-bottom:6px;max-width:64ch}
.lead{font-size:1.2rem;color:var(--soft)}
.btn{display:inline-block;background:var(--btn);color:#fff;text-decoration:none;font-weight:700;padding:13px 22px;border-radius:10px;border:0;font-size:1.05rem;font-family:inherit;cursor:pointer}
.btn.alt{background:transparent;border:1px solid var(--line);color:var(--text)}.row{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0}
.box{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:20px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;list-style:none;margin:16px 0}
.grid a{display:block;height:100%;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;color:var(--text);text-decoration:none}
.grid a:hover{border-color:var(--blue)}.grid b{display:block;font-size:1.1rem}.grid span{color:var(--soft);font-size:.95rem}
.shots{display:flex;gap:14px;overflow-x:auto;padding:6px 0 14px;margin:18px 0}.shots img{height:440px;width:auto;border-radius:14px;border:1px solid var(--line)}
table{border-collapse:collapse;width:100%}td,th{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left}th{color:var(--soft);font-weight:600}
td:first-child{font-weight:700;font-variant-numeric:tabular-nums;width:4.5em}#rows td:first-child,#result td:first-child{width:2em}#result h2{margin-top:0}.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:0 28px}
footer{color:var(--soft);font-size:.95rem;border-top:1px solid var(--line);margin-top:40px}
""".strip()

def page(path, title, desc, body, src, extra_head="", nav=True):
    depth = "../" if path else ""
    url = BASE + (path + "/" if path else "")
    links = f'<nav><a href="{depth}daily/">Daily</a><a href="{depth}scorer/">Scorer</a><a href="{depth}checkout-chart/">Checkouts</a><a href="{depth}games/">Games</a></nav>' if nav else ""
    t = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/svg+xml" href="{depth}dartforge-icon.svg">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}img/share.png"><meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&amp;family=Barlow:wght@400;600;700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{depth}site.css">
{extra_head}</head>
<body>
<header><a href="{depth or './'}" aria-label="DartForge home"><img src="{depth}dartforge-logo.svg" alt="DartForge"></a>{links}</header>
<main>
{body}
</main>
<footer>DartForge is made in New Zealand by a darts player. <a href="{store(src)}">Get it on Google Play</a> · <a href="{depth}privacy-policy.html">Privacy</a></footer>
</body>
</html>
"""
    out = ROOT / path / "index.html"; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(t)

def get(src, line): return f'<div class="box"><p>{line}</p><div class="row" style="margin-bottom:0"><a class="btn" href="{store(src)}">Get DartForge on Google Play</a><a class="btn alt" href="../scorer/">Score in your browser</a></div></div>'

GAMES = [
 ("bobs-27", "Bob's 27", "Doubles practice that punishes misses", "Bob's 27 rules: how to play the darts doubles game",
  "How to play Bob's 27, the darts doubles practice game: scoring, what happens when you miss, and what a good score is.",
  "<p class=lead>Start with 27 points and throw three darts at every double in turn. Hit it and your score climbs. Miss with all three and it drops.</p><h2>How to play</h2><ol><li>You start on 27.</li><li>Throw three darts at double 1, then three at double 2, all the way to double 20, then the bullseye.</li><li>Every dart that hits adds the value of that double. Two darts in double 4 is 2 × 8, so you gain 16.</li><li>Miss with all three and you lose the value of that double once. Nothing in double 5 costs you 10.</li><li>Some players stop the moment they drop below zero. Others play all 21 rounds whatever happens. Agree first.</li></ol><h2>What is a good score?</h2><p>The most you can score is 1,437, with all 63 darts in. Missing everything goes below zero on double 5. Hitting one dart at every double finishes on 497, so anything near 500 is steady doubling.</p>"),
 ("killer", "Killer", "2 to 12 players, last one standing", "Killer darts rules: how to play with any group",
  "Killer darts rules for 2 to 12 players: getting your number, becoming a killer, taking lives, and common house rules.",
  "<p class=lead>Everyone gets a number. Hit your own to become a killer, then go after everyone else's. Last player standing wins.</p><h2>How to play</h2><ol><li>Each player gets a different number from 1 to 20. Draw them, or throw with your wrong hand.</li><li>Build up by hitting your own number. In DartForge a single is one shield, a double two and a treble three. Fill your shields and you are a killer.</li><li>Killers throw at other players' numbers to strip their shields.</li><li>Once a player's shields are gone, the next hit knocks them out.</li><li>The last player left wins.</li></ol><h2>House rules worth agreeing on</h2><ul><li><b>Doubles only.</b> Many pubs only count doubles, both to become a killer and to take a life. It makes a longer game.</li><li><b>Own goals.</b> A killer who hits their own number loses a life.</li><li><b>Lives.</b> Three is usual. Use five with good players, or one for a quick game.</li></ul>"),
 ("cricket", "Cricket", "Close 15 to 20 and the bull", "Cricket darts rules: marks, closing and scoring",
  "How to play cricket darts: closing numbers with three marks, when you score points, and how to win.",
  "<p class=lead>Close 20, 19, 18, 17, 16, 15 and the bull before the other player, with at least as many points.</p><h2>How to play</h2><ol><li>Three marks close a number. A single is one mark, a double two, a treble three. The outer bull is one and the bullseye two.</li><li>Once you have closed a number and the other player has not, every extra mark scores its value for you. The bull is worth 25 a mark.</li><li>When both of you have closed a number it is dead.</li><li>You win when you have closed everything and you are level or ahead on points.</li></ol><h2>Marks per round</h2><p>Cricket players compare marks per round instead of a three-dart average: all your marks divided by the number of turns. Two or more is solid pub standard.</p><p>With three or four players, try <a href=\"../cut-throat-cricket/\">Cut-Throat</a>.</p>"),
 ("cut-throat-cricket", "Cut-Throat Cricket", "Cricket for 3 or 4, points are bad", "Cut-throat cricket darts rules for 3 or 4 players",
  "Cut-throat cricket rules: three or four players, points go to your opponents, lowest score wins.",
  "<p class=lead>Cricket for three or four, with a twist. The points you score go to everyone else, and you do not want them.</p><h2>How to play</h2><ol><li>Only 15 to 20 and the bull count. Three marks close a number, the same as normal cricket.</li><li>Once you have closed a number, each extra mark gives its value to every player who has not closed it yet.</li><li>When everyone has closed a number it is dead.</li><li>You win when you have closed everything and nobody has fewer points than you.</li></ol><h2>A tip</h2><p>Close what the leader is scoring on first. Points you avoid are worth as much as points you hand out.</p>"),
 ("halve-it", "Halve-It", "Miss the target and lose half", "Halve-It darts rules and round order",
  "Halve-It darts rules: the twelve targets, how scoring works, and what happens when you miss.",
  "<p class=lead>A new target every round. Score nothing on it and your total is cut in half.</p><h2>How to play</h2><ol><li>Everyone throws three darts at the same target, then the round moves on.</li><li>Darts that hit the target add to your score.</li><li>If none of your three count, your total is halved, rounded down.</li><li>The highest total after the last round wins.</li></ol><h2>The rounds in DartForge</h2><p>20, any double, 19, any treble, 18, three different colours, 17, an exact score, 16, three the same colour, 15, bull. Groups change the list all the time, so write yours down first.</p>"),
 ("shanghai", "Shanghai", "Single, double, treble wins on the spot", "Shanghai darts rules: how to win instantly",
  "Shanghai darts rules: one number a round, how to score, and the single, double and treble that wins on the spot.",
  "<p class=lead>Round one is 1s, round two is 2s, and so on. Hit a single, a double and a treble in one turn and the game is over.</p><h2>How to play</h2><ol><li>Play seven rounds, 1 to 7, or the whole board, 1 to 20.</li><li>Only that round's number scores. Doubles count twice, trebles three times.</li><li>A single, a double and a treble of the number in the same turn is a Shanghai. You win straight away.</li><li>If nobody does it, the highest total wins.</li></ol>"),
 ("around-the-clock", "Around the Clock", "Every number in order, then the bull", "Around the Clock darts rules (Around the World)",
  "Around the Clock darts rules, also called Around the World: 1 to 20 then the bull, with doubles and trebles skipping ahead.",
  "<p class=lead>Hit 1, then 2, then 3, all the way to 20 and the bull. Also called Around the World.</p><h2>How to play</h2><ol><li>Throw at 1 until you hit it, then move to 2.</li><li>In DartForge a double moves you on two numbers and a treble three.</li><li>Finish on the bull.</li><li>Fewest darts wins, or race each other.</li></ol><h2>Make it harder</h2><p>Go from 20 down to 1, play a random order, or only count doubles. Doubles only is one of the best practice games there is, and it takes a while.</p>"),
 ("121", "121 Checkout", "Nine darts to finish, then go higher", "121 darts checkout game: rules",
  "The 121 checkout practice game: nine darts to finish from 121, up one when you do it, down one when you don't.",
  "<p class=lead>Nine darts to check out 121. Do it and the next target is 122. Miss and it drops back.</p><h2>How to play</h2><ol><li>Start on 121 with nine darts, three visits.</li><li>Finish on a double or the bullseye.</li><li>Check out and the target goes up by one. Fail and it goes down by one, never below 121.</li><li>Normal bust rules apply. Go below zero, leave 1, or reach zero without a double, and the score goes back to where that visit started.</li></ol><p>The <a href=\"../checkout-chart/\">checkout chart</a> has a route for every target.</p>"),
 ("bubble", "Bubble (Overs)", "Beat the score before you", "Bubble darts game rules (Overs)",
  "Bubble, also called Overs: beat the previous player's three-dart score or lose a life. 2 to 8 players.",
  "<p class=lead>Beat the score the last player threw, or lose a life. Quick, loud and good with beginners.</p><h2>How to play</h2><ol><li>Everyone has three lives. The first player throws three darts to set the score.</li><li>The next player has to beat it. A tie is not enough.</li><li>Whatever you throw is the next score to beat, even if you failed. That is a bubble, and it costs you a life.</li><li>Lose all your lives and you are out. Last one left wins.</li></ol>"),
 ("english-cricket", "English Cricket", "One bats, one bowls", "English cricket darts rules (Bowlers and Batters)",
  "English cricket darts rules: one player bats for runs over 40, the other bowls at the bull for wickets.",
  "<p class=lead>Two players. One bats for runs, the other bowls at the bull for wickets. Then you swap.</p><h2>How to play</h2><ol><li>The batter throws three darts at anything. The total minus 40 is their runs. 40 or less scores nothing.</li><li>The bowler throws three darts at the bull. The outer bull takes one wicket, the bullseye two.</li><li>When ten wickets are down, swap over.</li><li>The second batter chases the first score. Pass it and you win. Level is a tie.</li></ol><p>For a shorter game, count runs over 30 or play to five wickets.</p>"),
]

def build():
    (ROOT / "site.css").write_text(CSS + "\n")
    chart = {}
    for l in (ROOT / "site-src/checkouts.txt").read_text().split("\n"):
        m = re.match(r"CHART (\d+) (.+)", l)
        if m: chart[int(m[1])] = None if "NO" in m[2] else m[2]
    assert sorted(chart) == list(range(2, 171))
    (ROOT / "scorer/checkouts.js").write_text("window.CHECKOUTS=" + json.dumps({k: v for k, v in sorted(chart.items()) if v}, separators=(",", ":")) + ";\n")
    ld = json.dumps({"@context": "https://schema.org", "@type": "MobileApplication", "name": "DartForge", "operatingSystem": "Android", "applicationCategory": "SportsApplication", "url": BASE})
    cards = lambda d: '<ul class="grid">' + "".join(f'<li><a href="{d}{p}/"><b>{html.escape(n)}</b><span>{html.escape(s)}</span></a></li>' for p, n, s, *_ in GAMES) + "</ul>"
    page("", "DartForge: darts scorer, training and ranked online play", "Score X01 and cricket, practise with games like Bob's 27 and 121, play Killer with a group, and climb the ranks online. Android.",
      f"""<h1>Score your darts. Get better. Climb the ranks.</h1>
<p class="lead">DartForge keeps score for two mates or a full pub table, gives you proper practice games, and finds you ranked opponents online.</p>
<div class="row"><a class="btn" href="{store('home')}">Get it on Google Play</a><a class="btn alt" href="scorer/">Score in your browser</a></div>
<div class="shots"><img src="img/score.webp" alt="Scoring an X01 match" width="248" height="440"><img src="img/ranked.webp" alt="Ranked online play" width="248" height="440"><img src="img/party.webp" alt="A Killer game" width="248" height="440"><img src="img/home.webp" alt="Home page with stats" width="248" height="440"></div>
<h2>What you can do with it</h2>
<ul><li>Play X01 and cricket with 2 to 5 players on one phone or tablet. It works without internet.</li><li>Get a checkout route as soon as you are in range.</li><li>Practise alone against computer players, or with games that fix a weak spot.</li><li>Play ranked matches online, with a camera on your board if you like.</li></ul>
<p>You can start without an account. iPhone is not out yet, so use the <a href="scorer/">browser scorer</a> until then.</p>
<div class="box"><p><b>Daily Checkout.</b> One number a day, the same for everyone. Nine darts on your own board to take it out. Play it here on any phone.</p><a class="btn alt" href="daily/">Play today's</a></div>
<h2>Games and rules</h2>{cards('')}""", "home", f'<script type="application/ld+json">{ld}</script>\n')
    page("games", "Darts games and rules: 10 games for two players or a group", "Rules for 10 darts games: Killer, Halve-It, Shanghai, cricket, Bob's 27, 121 and more, with player numbers.",
      f"<h1>Darts games and rules</h1><p class=\"lead\">Short rules for each game, and the house rules people argue about.</p>{cards('../')}" + get("games", "DartForge keeps score for you, so nobody has to do the sums. Cut-Throat is coming in the next update, the rest are there now."), "games")
    for p, n, s, title, desc, body in GAMES:
        page(p, title, desc, f"<h1>{html.escape(n)}</h1>{body}" + get(p, "Cut-Throat is coming to DartForge in the next update. Normal cricket is there now." if p == "cut-throat-cricket" else f"DartForge keeps score for {html.escape(n)} and remembers your best.") + '<p><a href="../games/">More darts games</a></p>', p)
    def tab(a, b): return "<table><thead><tr><th>Left</th><th>Route</th></tr></thead><tbody>" + "".join(f"<tr><td>{k}</td><td>{chart[k] or 'No finish'}</td></tr>" for k in range(a, b - 1, -1)) + "</tbody></table>"
    page("checkout-chart", "Darts checkout chart: every finish from 170 to 2", "Every darts checkout from 170 down to 2, double out, with the route for each and the numbers you can't finish.",
      f"""<h1>Darts checkout chart</h1><p class="lead">A route for every finish from 170 to 2, double out. T is treble, D is double, a plain number is a single.</p>
<div class="box"><label for="q"><b>What have you got left?</b></label><div class="row" style="margin:10px 0 0"><input id="q" inputmode="numeric" maxlength="3" style="width:110px;font:700 1.6rem Barlow,sans-serif;padding:8px 12px;border-radius:10px;border:1px solid var(--line);background:#0b1422;color:#fff"><output id="a" for="q" style="font-size:1.6rem;font-weight:700;align-self:center"></output></div></div>
<h2>Numbers you can't finish</h2><p>169, 168, 166, 165, 163, 162 and 159 have no three-dart finish. If you are about to leave one of them, take a different score.</p>
<h2>170 to 101</h2><div class="cols">{tab(170,136)}{tab(135,101)}</div><h2>100 to 41</h2><div class="cols">{tab(100,71)}{tab(70,41)}</div><h2>40 to 2</h2><div class="cols">{tab(40,21)}{tab(20,2)}</div>
""" + get("checkout-chart", "DartForge shows the route for you as you play.") + """<script src="../scorer/checkouts.js"></script><script>
const q=document.getElementById('q'),a=document.getElementById('a');q.addEventListener('input',()=>{const n=+q.value;a.textContent=!q.value?'':CHECKOUTS[n]||(n>170||n<2?'Out of range':'No finish')});</script>""", "checkout-chart")
    page("r", "Darts result | DartForge", "A darts result shared from DartForge.",
      f"""<div id="has" hidden><h1 id="t"></h1><p class="lead" id="day"></p><div class="box"><table><tbody id="rows"></tbody></table></div>
<div class="row"><button class="btn alt" id="send">Share this</button></div></div>
<div id="none" hidden><h1>No result here</h1><p>The link may have been cut short. Ask for it again.</p></div>
<h2>Want your own stats?</h2><p>DartForge keeps your average, your checkouts and your best games. It's on Android, and you can start without an account.</p>
<div class="row"><a class="btn" href="{store('result_page')}">Get it on Google Play</a><a class="btn alt" href="../scorer/">Score in your browser</a></div>
<script src="result.js"></script><script>
(function(){{const show=()=>{{const r=Result.parse(location.hash);document.getElementById('has').hidden=!r;document.getElementById('none').hidden=!!r;if(!r)return;
const el=(t,s)=>{{const e=document.createElement(t);e.textContent=s;return e}};
document.getElementById('t').textContent=r.title;document.getElementById('day').textContent=r.day?new Date(r.day+'T12:00').toLocaleDateString(undefined,{{day:'numeric',month:'long',year:'numeric'}}):'';
document.getElementById('rows').replaceChildren(...r.rows.map(x=>{{const tr=document.createElement('tr');tr.append(el('td',x.place),el('td',x.name),el('td',x.detail));if(x.place===1)tr.style.color='var(--gold)';return tr}}));}};
addEventListener('hashchange',show);show();
document.getElementById('send').onclick=async e=>{{try{{if(navigator.share)await navigator.share({{title:document.title,url:location.href}});else{{await navigator.clipboard.writeText(location.href);e.target.textContent='Link copied'}}}}catch(x){{}}}};}})();
</script>""", "result_page", '<meta name="robots" content="noindex">\n')
    page("scorer", "Free online darts scorer: 501, 301 and 701 in your browser", "Score 301, 501 or 701 in your browser for 1 to 4 players. Checkout routes, averages and undo. No sign-up, works on iPhone.",
      (ROOT / "site-src/scorer.html").read_text().replace("{STORE}", store("scorer")), "scorer")
    page("daily", "Daily Checkout: one darts finish a day, same for everyone", "A new darts checkout every day, the same number for everyone. Nine darts on your own board, keep your streak, share your result. Free, no sign-up.",
      (ROOT / "site-src/daily.html").read_text().replace("{STORE}", store("daily")), "daily")
    urls = ["", "daily/", "scorer/", "checkout-chart/", "games/"] + [g[0] + "/" for g in GAMES]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
build()

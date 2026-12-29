"""Builds a preview with made-up challengers: python tests/demo.py"""
import datetime as dt, json, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from tracker import stats
from tracker.__main__ import write_site
FILMS = """1|Hard Ticket to Hawaii|1987|Andy Sidaris|Ronn Moss,Dona Speir|US|96
2|Sample 2027 Release|2027|Sample Director|Sample Actor|US|118
3|Blind Fury|1989|Phillip Noyce|Rutger Hauer,Terry O'Quinn|US|86
4|Riki-Oh: The Story of Ricky|1991|Lam Nai-choi|Louis Fan|HK|91
5|American Ninja|1985|Sam Firstenberg|Michael Dudikoff,Steve James|US|95
6|The Man from Nowhere|2010|Lee Jeong-beom|Won Bin|KR|119
7|Undefeatable|1993|Godfrey Ho|Cynthia Rothrock,Don Niam|US,HK|96
8|Bound|1996|The Wachowskis|Gina Gershon,Jennifer Tilly|US|109
9|John Wick: Chapter 2|2017|Chad Stahelski|Keanu Reeves,Franco Nero|US|122
10|Keoma|1976|Enzo G. Castellari|Franco Nero,Woody Strode|IT|101
11|The Killer|1989|John Woo|Chow Yun-fat,Danny Lee|HK|111
12|Showdown in Little Tokyo|1991|Mark L. Lester|Dolph Lundgren,Brandon Lee,Tia Carrere|US|79
13|Ong-Bak|2003|Prachya Pinkaew|Tony Jaa|TH|105
14|Speed 2: Cruise Control|1997|Jan de Bont|Sandra Bullock,Willem Dafoe|US|121
15|Exit Wounds|2001|Andrzej Bartkowiak|Steven Seagal,DMX|US|101
16|Shoot 'Em Up|2007|Michael Davis|Clive Owen,Paul Giamatti|US|86
17|Duel to the Death|1983|Tony Ching Siu-tung|Damian Lau,Norman Chui|HK|86
18|The Fugitive|1993|Andrew Davis|Harrison Ford,Tommy Lee Jones|US|130
19|Commando|1985|Mark L. Lester|Arnold Schwarzenegger,Rae Dawn Chong|US|90
20|Deadly Outlaw: Rekka|2002|Takashi Miike|Riki Takeuchi|JP|96
21|Léon: The Professional|1994|Luc Besson|Jean Reno,Gary Oldman|FR|110
22|Bulletproof|1988|Steve Carver|Gary Busey,Darlanne Fluegel|US|93
23|Face/Off|1997|John Woo|John Travolta,Nicolas Cage|US|138
24|Training Day|2001|Antoine Fuqua|Denzel Washington,Ethan Hawke|US|122
25|BuyBust|2018|Erik Matti|Anne Curtis,Brandon Vera|PH|127
26|Kill Bill: Vol. 1|2003|Quentin Tarantino|Uma Thurman,Sonny Chiba|US|111
27|China O'Brien|1990|Robert Clouse|Cynthia Rothrock,Richard Norton|US|90
28|Steel Dawn|1987|Lance Hool|Patrick Swayze,Lisa Niemi|US|102
29|The Warriors|1979|Walter Hill|Michael Beck,James Remar|US|93
30|Predator|1987|John McTiernan|Arnold Schwarzenegger,Carl Weathers|US|107
31|Gladiator|2000|Ridley Scott|Russell Crowe,Joaquin Phoenix|US,GB|155
32|Six-String Samurai|1998|Lance Mungia|Jeffrey Falcon|US|91
33|District B13|2004|Pierre Morel|David Belle,Cyril Raffaelli|FR|84
34|Licence to Kill|1989|John Glen|Timothy Dalton,Robert Davi|GB,US|133
35|Desperado|1995|Robert Rodriguez|Antonio Banderas,Salma Hayek|US|104
36|Double Team|1997|Tsui Hark|Jean-Claude Van Damme,Dennis Rodman|US|93
37|The Gauntlet|1977|Clint Eastwood|Clint Eastwood,Sondra Locke|US|109
38|Shaft|1971|Gordon Parks|Richard Roundtree|US|100
39|Django|1966|Sergio Corbucci|Franco Nero|IT,ES|91
40|City on Fire|1987|Ringo Lam|Chow Yun-fat,Danny Lee|HK|101
41|Akira|1988|Katsuhiro Otomo|Mitsuo Iwata|JP|124
42|Samurai Cop|1991|Amir Shervan|Mathew Karedas,Robert Z'Dar|US|96
43|Hapkido|1972|Huang Feng|Angela Mao,Sammo Hung|HK|97
44|The Dirty Dozen|1967|Robert Aldrich|Lee Marvin,Charles Bronson|US,GB|150
45|Aliens|1986|James Cameron|Sigourney Weaver,Michael Biehn,Lance Henriksen|US,GB|137
46|Point Break|1991|Kathryn Bigelow|Patrick Swayze,Keanu Reeves,Gary Busey|US|122
47|Turkish Star Wars|1982|Çetin İnanç|Cüneyt Arkın|TR|91
48|Taken|2008|Pierre Morel|Liam Neeson,Famke Janssen|FR|93
49|The Matrix|1999|The Wachowskis|Keanu Reeves,Laurence Fishburne|US|136
50|Fury|2014|David Ayer|Brad Pitt,Shia LaBeouf|US,GB|135
51|The Bridge on the River Kwai|1957|David Lean|William Holden,Alec Guinness|GB,US|161
52|Hard Boiled|1992|John Woo|Chow Yun-fat,Tony Leung|HK|128
53|Eraser|1996|Chuck Russell|Arnold Schwarzenegger,Vanessa Williams|US|115
54|xXx|2002|Rob Cohen|Vin Diesel,Asia Argento|US|124
55|Police Story|1985|Jackie Chan|Jackie Chan,Maggie Cheung|HK|100
56|Lone Wolf McQuade|1983|Steve Carver|Chuck Norris,David Carradine|US|107
57|Only the Strong|1993|Sheldon Lettich|Mark Dacascos|US|99
58|Dredd|2012|Pete Travis|Karl Urban,Olivia Thirlby|GB,ZA|95
59|Executive Decision|1996|Stuart Baird|Kurt Russell,Halle Berry|US|133
60|Code of Silence|1985|Andrew Davis|Chuck Norris|US|101
61|Dirty Harry|1971|Don Siegel|Clint Eastwood|US|102
62|Get Carter|1971|Mike Hodges|Michael Caine|GB|112
63|The Killer Elite|1975|Sam Peckinpah|James Caan,Robert Duvall|US|122
64|The Hunt for Red October|1990|John McTiernan|Sean Connery,Sam Neill|US|135
65|Logan|2017|James Mangold|Hugh Jackman,Patrick Stewart|US|137
66|Hard Target|1993|John Woo|Jean-Claude Van Damme,Lance Henriksen|US|97
67|Rapid Fire|1992|Dwight H. Little|Brandon Lee,Powers Boothe,Al Leong|US|95
68|Big Trouble in Little China|1986|John Carpenter|Kurt Russell,James Hong,Al Leong,James Lew|US|99
69|Bloodsport|1988|Newt Arnold|Jean-Claude Van Damme,Donald Gibb|US|92
70|Ninja Terminator|1986|Godfrey Ho|Richard Harrison|HK|91
71|Kung Fu Hustle|2004|Stephen Chow|Stephen Chow,Bruce Leung,Yuen Cheung-yan|HK,CN|99
72|Crippled Avengers|1978|Chang Cheh|Chen Kuan-tai,Philip Kwok|HK|107
73|The Miracle Fighters|1982|Yuen Woo-ping|Yuen Cheung-yan|HK|100
74|The Scorpion King|2002|Chuck Russell|Dwayne Johnson|US|92
75|Raw Deal|1986|John Irvin|Arnold Schwarzenegger,Robert Davi|US|105"""
NAMES = dict(US="United States", HK="Hong Kong", IT="Italy", KR="South Korea", TH="Thailand", FR="France", JP="Japan", PH="Philippines", GB="United Kingdom", ES="Spain", TR="Turkey", ZA="South Africa", CN="China")
def make(dest, today=dt.date(2027, 9, 18)):
    cfg, spec = json.loads((ROOT / "config.json").read_text("utf-8")), json.loads((ROOT / "prompts.json").read_text("utf-8"))
    rnd, films = random.Random(52), {}
    for line in FILMS.splitlines():
        n, t, y, d, a, c, m = line.split("|")
        films[f"movie/{n}"] = {"title": t, "year": y, "runtime": int(m), "poster": "", "votes": int(10 ** rnd.uniform(1, 4)), "countries": [[k, NAMES[k]] for k in c.split(",")], "directors": [d], "actors": a.split(","), "cinematographers": [], "stunts": []}
    people = [{"name": n, "username": u} for n, u in [("Sample Sam", "sam"), ("Demo Dana", "dana"), ("Mockup Mike", "mike"), ("Pretend Priya", "priya"), ("Testy Tess", "tess"), ("Fake Frankie", "frankie")]]
    store, i, span = {}, 0, (today - dt.date(2027, 1, 1)).days
    for (u, share, taste) in [("sam", 1, 3.6), ("dana", .62, 4.1), ("mike", .45, 2.6), ("priya", .7, 3.4), ("tess", .3, 3.9), ("frankie", .12, 3)]:
        ns = [n for n in range(1, 76) if rnd.random() < share or (u == "dana" and 53 <= n <= 59)]
        rnd.shuffle(ns)
        for j, n in enumerate(ns):
            d = dt.date(2027, 1, 1) + dt.timedelta(int((j + rnd.random()) / len(ns) * span)); d -= dt.timedelta((d.weekday() - 5) % 7 if rnd.random() < .35 else 0); d = max(d, dt.date(2027, 1, 1)); i += 1
            store[str(i)] = {"user": u, "film": f"movie/{n}", "title": films[f"movie/{n}"]["title"], "year": films[f"movie/{n}"]["year"], "watched": d.isoformat(), "published": dt.datetime(d.year, d.month, d.day).timestamp() + i, "rating": min(5, max(.5, round((taste + rnd.gauss(0, .9)) * 2) / 2)), "prompt": None if u == "mike" and j == 4 else n, "watchalong": rnd.random() < .2, "link": "https://letterboxd.com/", "posted": True}
    out = stats.build(cfg, spec, people, store, films, today); out["demo"] = True; write_site(out, pathlib.Path(dest)); return out
if __name__ == "__main__": make(ROOT / "_demo"); print("Open _demo/index.html")

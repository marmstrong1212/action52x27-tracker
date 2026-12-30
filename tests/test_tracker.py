import datetime as dt, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from tracker import discord, feeds, stats, tmdb
CFG, SPEC = json.loads((ROOT / "config.json").read_text()), json.loads((ROOT / "prompts.json").read_text())

def item(i, text, film="Aliens", mid=679, day="2027-01-05", kind="review", rating="4.5", title=""):
    return f"""<item><title>{film}{title}</title><link>https://letterboxd.com/kim/film/x{i}/</link><guid isPermaLink="false">letterboxd-{kind}-{i}</guid><pubDate>Wed, 6 Jan 2027 0{i % 10}:47:29 +1300</pubDate><letterboxd:watchedDate>{day}</letterboxd:watchedDate><letterboxd:filmTitle>{film}</letterboxd:filmTitle><letterboxd:filmYear>1986</letterboxd:filmYear><letterboxd:memberRating>{rating}</letterboxd:memberRating><tmdb:movieId>{mid}</tmdb:movieId><description><![CDATA[ <p><img src="https://a.ltrbxd.com/x.jpg?v=1#22"/></p> <p>{text}</p> ]]></description></item>"""
feed = lambda *items: f'<rss xmlns:letterboxd="https://letterboxd.com" xmlns:tmdb="https://themoviedb.org"><channel>{"".join(items)}</channel></rss>'.encode()
def go(store, *items): return feeds.merge(store, "kim", feeds.parse(feed(*items)), CFG, 75)

def test_prompt_numbers():
    for text, want in {"Great. #actionx527 #14": 14, "actionx527 14": 14, "#ActionX527, #7": 7, "#actionx527 (#5)": 5, "#30 #actionx527": 30, "#actionx527 prompt 9": 9,
                       "Prompt #12 was fun #actionx527": 12, "#actionx527": None, "#actionx527 #99": None, "#actionx527 #0": None, "#actionx527 1987 classic": None, "#actionx527 10/10": None, "#actionx527 #14.": 14,
                       "#actionx52 #actionx527 #45": 45, "Best of the 80s. #actionx527\n#watchalong #52": 52}.items():
        assert feeds.prompt_number(text, "actionx527", 75) == want, text

def test_feed_filtering():
    s = {}
    go(s, item(1, "Loved it #actionx527 #45"), item(2, "No tag"), item(3, "#actionx5271 #4"), item(4, "#actionx527 #3", day="2026-12-31"),
       item(5, "x", kind="list"), item(6, "It&#039;s fun &#035;actionx527 &#035;66 #watchalong", rating=""))
    assert set(s) == {"1", "6"} and s["1"]["prompt"] == 45 and s["6"]["prompt"] == 66 and s["6"]["watchalong"] and s["6"]["rating"] is None

def test_challenge_name_as_hashtag():
    s = {}; t = go(s, item(1, "Wow #Action52X27 #14"), item(2, "#action52x27 #actionx527 #7"), item(3, "My Action52X27 list so far"), item(4, "#action52x26 #3"), item(5, "#actionx52 #3"))
    assert {k: v["prompt"] for k, v in s.items()} == {"1": 14, "2": 7} and discord.clean(t["1"][0], CFG) == "Wow"

def test_edit_and_scroll_off():
    s = {}; go(s, item(1, "#actionx527"), item(2, "#actionx527 #2")); assert s["1"]["prompt"] is None
    s["1"]["posted"] = True; go(s, item(1, "#actionx527 #45")); assert s["1"]["prompt"] == 45 and s["1"]["posted"] and "2" in s
    go(s, item(1, "changed my mind")); assert set(s) == {"2"}

def entry(i, user, film, prompt, day="2027-01-02", rating=3.0): return {"user": user, "film": film, "prompt": prompt, "watched": day, "published": i, "rating": rating, "title": film, "year": "1986", "link": "https://letterboxd.com/x/", "watchalong": False, "posted": True}
F = {"movie/1": {"title": "Aliens", "year": "1986", "runtime": 137, "votes": 900, "poster": "", "countries": [["US", "United States"]], "directors": ["James Cameron"], "actors": ["Lance Henriksen"], "cinematographers": [], "stunts": ["Paul Weston"]},
     "movie/2": {"title": "True Lies", "year": "1994", "runtime": 141, "votes": 400, "poster": "", "countries": [["US", "United States"]], "directors": ["James Cameron"], "actors": ["Arnold Schwarzenegger"], "cinematographers": [], "stunts": []}}
PP = [{"name": "Kim", "username": "kim"}, {"name": "Lee", "username": "lee"}]
def build(store, day=dt.date(2027, 1, 20)): return stats.build(CFG, SPEC, PP, store, F, day)

def test_hide_prompt_picks():
    d = build({"a": entry(1, "kim", "movie/1", 45), "b": entry(2, "lee", "movie/1", 66), "c": entry(3, "kim", "movie/2", 19)})
    r = {x[0]: x[1:3] for k in ("directors", "actors") for x in d["ranks"][k]}
    assert r == {"James Cameron": [3, 2], "Lance Henriksen": [2, 1], "Arnold Schwarzenegger": [1, 0]}

def test_board_rules():
    d = build({"a": entry(1, "kim", "movie/1", 45), "b": entry(2, "kim", "movie/2", 45), "c": entry(3, "kim", "movie/1", 66), "d": entry(4, "kim", "movie/9", None)})
    k = d["people"][0]; assert k["squares"] == {"45": "a"} and [i[1] for i in k["issues"]] == ["#45 is already filled", "Film already used for #45", "Needs a prompt number"]
    assert {x[0]: x[1] for x in d["ranks"]["films"]}["movie/1"] == 1

def test_legends_and_stamps():
    s = {f"k{n}": entry(200 - n, "kim", f"movie/{100+n}", n) for n in range(1, 76)} | {f"l{n}": entry(n, "lee", f"movie/{100+n}", n) for n in range(1, 76)}
    k, l = build(s)["people"]; assert l["legend"] == 1 and k["legend"] == 2 and set(k["finished"]) == {"main", "spell", "memoriam"}
    del s["k60"]; k = build(s)["people"][0]; assert "legend" not in k and set(k["finished"]) == {"main", "spell"}

def test_streaks_and_pace():
    s = {str(i): entry(i, "kim", f"movie/{i}", i, d) for i, d in enumerate(["2027-01-01", "2027-01-08", "2027-01-15", "2027-02-05"], 1)}
    k = build(s, dt.date(2027, 2, 6))["people"][0]; assert (k["best"], k["streak"]) == (3, 1) and k["pace"] == 4 - 5
    assert build(s, dt.date(2027, 3, 30))["people"][0]["streak"] == 0

def test_empty_before_start():
    d = build({}, dt.date(2026, 12, 29)); assert d["totals"]["films"] == 0 and d["people"][0]["pace"] == 0

def test_tmdb_keeps_named_small_parts():
    cast = [{"name": f"A{i}", "order": i} for i in range(30)] + [{"name": "Al Leong", "order": 31}]
    f = tmdb.shape({"title": "Die Hard", "release_date": "1988-07-15", "credits": {"cast": cast, "crew": [{"name": "Charlie Picerni", "job": "Stunt Coordinator"}, {"name": "John McTiernan", "job": "Director"}]}}, {"alleong"}, 10)
    assert len(f["actors"]) == 11 and "Al Leong" in f["actors"] and f["stunts"] == ["Charlie Picerni"]

def test_discord_posts():
    e = entry(1, "kim", "movie/1", 45, rating=4.5); P = {p["n"]: p for p in SPEC["prompts"]}
    p = discord.review(e, "Kim", F["movie/1"], "Best sequel ever @everyone #actionx527 #45 #watchalong", False, CFG, P)
    assert p["embeds"][0]["title"] == "Aliens (1986) ★★★★½" and p["embeds"][0]["description"] == "Best sequel ever @everyone" and p["allowed_mentions"] == {"parse": []}
    assert "twist" not in json.dumps(discord.review(e, "Kim", F["movie/1"], "the twist", True, CFG, P))

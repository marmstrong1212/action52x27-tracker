import datetime as dt, json, pathlib, shutil, time
from tracker import __main__ as run, discord, feeds
from test_tracker import feed, item, ROOT

def test_two_runs(tmp_path, monkeypatch):
    for d in ("site", "data"): shutil.copytree(ROOT / d, tmp_path / d)
    for f in ("config.json", "prompts.json", "corrections.csv", "missed_films.csv"): shutil.copy(ROOT / f, tmp_path)
    for f in ("entries", "films", "state"): (tmp_path / f"data/{f}.json").write_text("{}")
    (tmp_path / "challengers.csv").write_text("name,username\nKim <b>K</b>,https://letterboxd.com/Kim/\nGone,gone\n")
    (tmp_path / "missed_films.csv").write_text("username,tmdb_id,film,year,watched,rating,prompt\nkim,218,The Terminator,1984,2027-01-03,5,19\nkim,oops,Bad,1984,2027-01-03,5,19\n")
    (tmp_path / "corrections.csv").write_text("link,prompt,ignore\nhttps://letterboxd.com/kim/film/x2/,66,\n")
    now = [feed(item(1, "Yes #actionx527 #45"), item(2, "Oops #actionx527", film="Hard Target", mid=2))]
    def get(url, headers=None, tries=3):
        if "gone" in url: raise OSError("404")
        if "letterboxd" in url: return now[0]
        assert "SECRET" in url
        return json.dumps({"title": "Aliens </script>", "release_date": "1986-07-18", "runtime": 137, "credits": {"crew": [{"name": "James Cameron", "job": "Director"}]}}).encode()
    sent = []
    monkeypatch.setattr(run, "ROOT", tmp_path); monkeypatch.setattr(feeds, "get", get); monkeypatch.setattr("tracker.tmdb.get", get); monkeypatch.setattr(time, "sleep", lambda s: None)
    monkeypatch.setattr(time, "time", lambda: dt.datetime(2027, 1, 6, tzinfo=dt.timezone.utc).timestamp())
    monkeypatch.setattr(discord, "send", lambda u, p: sent.append(p) or True)
    monkeypatch.setenv("TMDB_KEY", "SECRET"); monkeypatch.setenv("DISCORD_WEBHOOK", "https://discord.test")
    run.main(); assert len(sent) == 2 and "#66" in json.dumps(sent[1])
    now[0] = feed(item(3, "#actionx527 #22", film="Bulletproof", mid=3)); run.main()
    assert len(sent) == 3
    js = (tmp_path / "_site/data.js").read_text(); d = json.loads(js[len("window.DATA="):-1])
    assert set(d["people"][0]["squares"]) == {"45", "66", "19", "22"} and "</script>" not in js and "SECRET" not in js
    assert "SECRET" not in "".join(p.read_text() for p in (tmp_path / "data").iterdir())

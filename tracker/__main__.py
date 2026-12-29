"""Runs one update: read feeds, look up films, post to Discord, build the page."""
import datetime as dt, json, os, pathlib, re, shutil, time, zoneinfo
from . import discord, feeds, stats, tmdb

ROOT = pathlib.Path(__file__).resolve().parent.parent
load = lambda p: json.loads((ROOT / p).read_text("utf-8"))
def save(p, d): (ROOT / p).write_text(json.dumps(d, indent=1, ensure_ascii=False, sort_keys=True) + "\n", "utf-8")

def main():
    cfg, spec, store, films, state = load("config.json"), load("prompts.json"), load("data/entries.json"), load("data/films.json"), load("data/state.json")
    prompts, top = {p["n"]: p for p in spec["prompts"]}, len(spec["prompts"])
    people, taken = [], set()
    for r in feeds.rows(ROOT / "challengers.csv"):
        u = re.sub(r"^.*letterboxd\.com/", "", r.get("username", "")).strip("/@ ").split("/")[0].lower()
        if u and u not in taken: taken.add(u); people.append({"name": r.get("name") or u, "username": u})
    texts, failed = {}, []
    for p in people:
        try: texts |= feeds.merge(store, p["username"], feeds.parse(feeds.get(f"https://letterboxd.com/{p['username']}/rss/")), cfg, top)
        except Exception as e: failed.append(p["username"]); print(f"::warning::Couldn't read {p['name']}'s feed ({p['username']}): {e}")
        time.sleep(1)
    if people and len(failed) == len(people): print("::error::No feeds could be read. Letterboxd may be blocking or down.")
    for k in [k for k, v in store.items() if v.get("manual")]: del store[k]
    for i, r in enumerate(feeds.rows(ROOT / "missed_films.csv")):
        if not (r.get("username") and r.get("watched")): continue
        try:
            store[f"m{i}"] = {"manual": True, "user": r["username"].lower(), "film": f"movie/{int(r['tmdb_id'])}", "title": r["film"], "year": r["year"], "watched": dt.date.fromisoformat(r["watched"]).isoformat(),
                "rating": float(r["rating"]) if r["rating"] else None, "prompt": int(r["prompt"]) if r["prompt"] else None, "watchalong": False, "posted": True,
                "published": dt.datetime.fromisoformat(r["watched"]).timestamp(), "link": f"https://letterboxd.com/tmdb/{int(r['tmdb_id'])}/"}
        except ValueError as e: print(f"::warning::missed_films.csv row {i + 2} was skipped: {e}")
    fix = {r["link"].rstrip("/"): r for r in feeds.rows(ROOT / "corrections.csv") if r.get("link")}
    for e in store.values():
        r = fix.get(e["link"].rstrip("/")); e.pop("ignore", None)
        if r and r.get("prompt", "").isdigit() and int(r["prompt"]) in prompts: e["prompt"] = int(r["prompt"])
        if r and r.get("ignore", "").lower() in ("yes", "y", "true", "1", "x"): e["ignore"] = True
    token, keep = os.environ.get("TMDB_KEY", "").strip(), {tmdb.norm(m) for p in spec["prompts"] if p["kind"] == "actor" for m in p["match"]}
    if not token: print("::warning::TMDB_KEY is missing, so films have no directors, actors or posters yet.")
    for key in sorted({e["film"] for e in store.values()} - films.keys()):
        if token and not key.startswith("lb/"):
            try: films[key] = tmdb.lookup(key, token, keep, cfg["actors_per_film"])
            except Exception as e: print(f"::warning::Couldn't look up {key}: {type(e).__name__}")
    out = stats.build(cfg, spec, people, store, films, dt.datetime.now(zoneinfo.ZoneInfo(cfg["timezone"])).date())
    hook = os.environ.get("DISCORD_WEBHOOK", "").strip(); hall = os.environ.get("DISCORD_HALL_WEBHOOK", "").strip() or hook
    names = {p["username"]: p["name"] for p in people}
    for k, e in sorted(store.items(), key=lambda x: x[1]["published"]):
        if hook and not e["posted"] and not e.get("ignore") and k in texts:
            if time.time() - e["published"] > 3 * 86400: e["posted"] = True   # don't flood the channel with old reviews
            else: e["posted"] = discord.send(hook, discord.review(e, names[e["user"]], films.get(e["film"], {}), *texts[k], cfg, prompts))
    told = state.setdefault("told", [])
    for p in out["people"]:
        for b in spec["boards"]:
            tag = f"{p['user']}:{b['id']}"
            if b["id"] in p["finished"] and tag not in told and hall and discord.send(hall, discord.cheer(p["name"], b["name"])): told.append(tag)
        tag = f"{p['user']}:legend"
        if p.get("legend") and tag not in told and hall and discord.send(hall, discord.cheer(p["name"], "", p["legend"])): told.append(tag)
    save("data/entries.json", store); save("data/films.json", films); save("data/state.json", state)
    write_site(out, ROOT / "_site")
    print(f"{len(people)} challengers, {out['totals']['films']} films logged, {len(failed)} feeds failed")

def write_site(out, dest):
    shutil.rmtree(dest, ignore_errors=True); shutil.copytree(ROOT / "site", dest)
    body = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    (dest / "data.js").write_text("window.DATA=" + body + ";", "utf-8")

if __name__ == "__main__": main()

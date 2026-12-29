"""Turns the saved reviews into everything the page shows."""
import datetime as dt
from collections import defaultdict
from itertools import combinations
from statistics import mean, median
from .tmdb import norm

KINDS = {"directors": "director", "actors": "actor", "countries": "country", "decades": "decade",
         "cinematographers": "cinematographer", "stunts": "", "films": ""}

def boards(entries, spec):
    """First film keeps the square. A repeat number or repeat film is flagged instead."""
    squares, issues, used = {}, [], {}
    for e in sorted(entries, key=lambda e: (e["watched"], e["published"])):
        n = e["prompt"]
        if n is None: issues.append([e["id"], "Needs a prompt number"])
        elif n in squares: issues.append([e["id"], f"#{n} is already filled"])
        elif e["film"] in used: issues.append([e["id"], f"Film already used for #{used[e['film']]}"])
        else: squares[n] = e["id"]; used[e["film"]] = n
    count = {b["id"]: sum(b["from"] <= n <= b["to"] for n in squares) for b in spec["boards"]}
    return squares, issues, count

def finished(squares, ids, lo, hi):
    """When the last square of a finished stretch was filled, or None."""
    if any(n not in squares for n in range(lo, hi + 1)): return None
    return max((ids[squares[n]] for n in range(lo, hi + 1)), key=lambda e: e["published"])

def streaks(entries, start, today):
    wk = lambda d: (dt.date.fromisoformat(d) - start).days // 7
    weeks, best, run, prev = sorted({wk(e["watched"]) for e in entries}), 0, 0, None
    for w in weeks:
        run = run + 1 if prev is not None and w == prev + 1 else 1
        best, prev = max(best, run), w
    now = wk(today.isoformat())
    return best, run if prev is not None and prev >= now - 1 else 0

def keys(kind, e, f):
    if kind == "decades":
        y = f.get("year") or e["year"]
        return [y[:3] + "0s"] if y[:4].isdigit() else []
    if kind == "films": return [e["film"]]
    if kind == "countries": return [c[0] for c in f.get("countries", [])]
    return f.get(kind, [])

def rank(entries, films, prompts, kind, top=50):
    """Counts each film once per person. 'own' leaves out films a prompt asked for by that name."""
    seen, own, shown = defaultdict(set), defaultdict(set), {}
    for e in entries:
        p = prompts.get(e["prompt"] or 0, {})
        asked = {norm(m) for m in p.get("match", [])} if KINDS[kind] and p.get("kind") == KINDS[kind] else set()
        for k in keys(kind, e, films.get(e["film"], {})):
            i = k if kind == "films" else norm(k); shown.setdefault(i, k)
            seen[i].add((e["user"], e["film"]))
            if i not in asked: own[i].add((e["user"], e["film"]))
    out = [[shown[i], len(s), len(own[i]), sorted({f for _, f in s}, key=lambda f: -sum(x[1] == f for x in s))[:12]] for i, s in seen.items()]
    first, second = sorted(out, key=lambda r: (-r[1], r[0]))[:top], sorted(out, key=lambda r: (-r[2], r[0]))[:top]
    return first + [r for r in second if r not in first]

def build(cfg, spec, people, store, films, today):
    start, end = dt.date.fromisoformat(cfg["start"]), dt.date.fromisoformat(cfg["end"])
    prompts = {p["n"]: p for p in spec["prompts"]}
    known = {p["username"] for p in people}
    ids = {k: {**v, "id": k} for k, v in store.items() if v["user"] in known and not v.get("ignore")}
    allE = sorted(ids.values(), key=lambda e: (e["watched"], e["published"]))
    mins = lambda es: sum(films.get(e["film"], {}).get("runtime", 0) for e in es)
    rated = lambda es: [e["rating"] for e in es if e["rating"]]
    main = spec["boards"][0]; size = main["to"] - main["from"] + 1; total = len(spec["prompts"])
    span = min(max((today - start).days + 1, 0), (end - start).days + 1) / ((end - start).days + 1)
    ppl = []
    for p in people:
        es = [e for e in allE if e["user"] == p["username"]]
        sq, iss, cnt = boards(es, spec)
        done = {b["id"]: finished(sq, ids, b["from"], b["to"]) for b in spec["boards"]}
        best, cur = streaks(es, start, today)
        r, v = rated(es), [films[e["film"]]["votes"] for e in es if films.get(e["film"], {}).get("votes")]
        ppl.append({"name": p["name"], "user": p["username"], "squares": {str(n): i for n, i in sq.items()}, "issues": iss, "count": cnt,
            "total": len(sq), "finished": {k: x["watched"] for k, x in done.items() if x}, "films": len({e["film"] for e in es}),
            "minutes": mins(es), "avg": round(mean(r), 2) if r else None, "ratings": len(r), "best": best, "streak": cur,
            "pace": cnt[main["id"]] - int(size * span), "deep": int(median(v)) if len(v) >= cfg["min_films_for_deep_cuts"] else None,
            "nights": len({(e["watched"], e["film"]) for e in es if e["watchalong"]}), "last": es[-1]["id"] if es else None,
            "_legend": (lambda x: x["published"] if x else None)(finished(sq, ids, 1, total)),
            "top": {k: [x[:2] for x in rank(es, films, prompts, k, 5)[:5]] for k in ("directors", "actors", "countries")}})
    for i, p in enumerate(sorted((p for p in ppl if p["_legend"]), key=lambda p: p["_legend"]), 1): p["legend"] = i
    for p in ppl: p.pop("_legend")
    seen, by = {}, defaultdict(dict)
    for e in allE:
        seen.setdefault(e["user"], set()).add(e["film"])
        if e["rating"]: by[e["film"]][e["user"]] = e["rating"]
    names = {p["username"]: p["name"] for p in people}
    twins = sorted(([a, b, sorted(seen[a] & seen[b]), len(seen[a] & seen[b]) / len(seen[a] | seen[b])] for a, b in combinations(sorted(seen), 2)), key=lambda t: (-len(t[2]), -t[3]))
    split = sorted(([f, max(r.values()) - min(r.values()), len(r), max(r, key=r.get), max(r.values()), min(r, key=r.get), min(r.values())] for f, r in by.items() if len(r) > 1), key=lambda x: (-x[1], -x[2]))
    pstat = []
    for n in prompts:
        c = defaultdict(int)
        for p in ppl:
            if str(n) in p["squares"]: c[ids[p["squares"][str(n)]]["film"]] += 1
        pstat.append([n, sum(c.values()), sorted(c.items(), key=lambda x: -x[1])[:3]])
    used = {e["film"] for e in allE}
    info = {k: films.get(k) or {} for k in used}
    pool = {k: {"title": f.get("title") or next(e["title"] for e in allE if e["film"] == k), "year": f.get("year") or next(e["year"] for e in allE if e["film"] == k),
                "poster": f.get("poster", ""), "runtime": f.get("runtime", 0), "votes": f.get("votes", 0)} for k, f in info.items()}
    timed = sorted((k for k in used if pool[k]["runtime"]), key=lambda k: pool[k]["runtime"])
    r = rated(allE)
    return {"title": cfg["title"], "start": cfg["start"], "end": cfg["end"], "today": today.isoformat(), "post": cfg["post_url"], "discord": cfg["discord_url"], "tag": cfg["tag"],
        "minCritic": cfg["min_films_for_critics"], "boards": spec["boards"], "prompts": [[p["n"], p["label"]] for p in spec["prompts"]],
        "entries": {k: [e["user"], e["film"], e["watched"], e["rating"], e["prompt"], e["link"]] for k, e in ids.items()}, "films": pool, "people": ppl,
        "totals": {"films": len(allE), "unique": len(used), "minutes": mins(allE), "avg": round(mean(r), 2) if r else None, "countries": len({c[0] for f in info.values() for c in f.get("countries", [])})},
        "ranks": {k: rank(allE, films, prompts, k) for k in KINDS}, "countryNames": {c[0]: c[1] for f in info.values() for c in f.get("countries", [])},
        "promptStats": pstat, "split": split[:10], "twins": [[a, b, s] for a, b, s, _ in twins if s][:10],
        "deepFilms": sorted((k for k in used if pool[k]["votes"]), key=lambda k: pool[k]["votes"])[:10], "longest": timed[-1] if timed else None, "shortest": timed[0] if timed else None, "names": names}

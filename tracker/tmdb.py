"""Looks up film details on TMDB. Each film is only looked up once."""
import json, urllib.parse
from .feeds import get

STUNTS = {"Stunt Coordinator", "Supervising Stunt Coordinator", "Co-Stunt Coordinator", "Fight Choreographer",
          "Martial Arts Choreographer", "Action Director", "Fight Coordinator"}
norm = lambda s: "".join(c for c in s.lower() if c.isalnum())

def lookup(key, token, keep, limit):
    url, head = f"https://api.themoviedb.org/3/{key}?append_to_response=credits", {}
    if token.startswith("ey"):
        head["Authorization"] = "Bearer " + token
    else:
        url += "&api_key=" + urllib.parse.quote(token)
    return shape(json.loads(get(url, head)), keep, limit)

def shape(d, keep, limit):
    cr = d.get("credits", {})
    crew = lambda jobs: list(dict.fromkeys(c["name"] for c in cr.get("crew", []) if c.get("job") in jobs))
    cast = sorted(cr.get("cast", []), key=lambda c: c.get("order", 999))
    names = [c["name"] for i, c in enumerate(cast) if i < limit or norm(c["name"]) in keep]
    # People named in a prompt count at any billing, and for choreography too.
    names += [n for n in crew(STUNTS) if norm(n) in keep]
    run = d.get("runtime") or next(iter(d.get("episode_run_time") or []), 0)
    return {"title": d.get("title") or d.get("name") or "", "year": (d.get("release_date") or d.get("first_air_date") or "")[:4],
            "runtime": run or 0, "poster": d.get("poster_path") or "", "votes": d.get("vote_count") or 0,
            "countries": [[c["iso_3166_1"], c["name"]] for c in d.get("production_countries", [])],
            "directors": crew({"Director"}) or [c["name"] for c in d.get("created_by", [])],
            "cinematographers": crew({"Director of Photography"}), "stunts": crew(STUNTS), "actors": list(dict.fromkeys(names))}

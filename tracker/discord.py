"""Posts new reviews and finished boards to Discord."""
import json, re, time, urllib.error, urllib.request

stars = lambda r: "★" * int(r) + ("½" if r % 1 else "") if r else ""
def clean(text, cfg):
    text = re.sub(rf"#?(?:{re.escape(cfg['tag'])}|{re.escape(cfg['watchalong_tag'])})(?!\w)|(?<!\w)#\d{{1,2}}(?!\w)", "", text, flags=re.I)
    text = re.sub(r"[ \t]+", " ", text).strip()
    return text if len(text) <= 600 else text[:600].rsplit(" ", 1)[0] + "…"

def review(e, name, film, text, spoiler, cfg, prompts):
    p = prompts.get(e["prompt"] or 0)
    title = f"{film.get('title') or e['title']} ({film.get('year') or e['year']}) {stars(e['rating'])}".strip()
    body = "*This review may contain spoilers. Tap the title to read it.*" if spoiler else clean(text, cfg)
    em = {"title": title[:250], "url": e["link"], "description": body, "color": 0xA32D2D, "author": {"name": name[:200]},
          "footer": {"text": f"#{p['n']} {p['label']}" if p else "No prompt number yet"}}
    if film.get("poster"): em["thumbnail"] = {"url": "https://image.tmdb.org/t/p/w185" + film["poster"]}
    return {"embeds": [em], "allowed_mentions": {"parse": []}}

def cheer(name, what, legend=None):
    t = f"🏆 **{name}** has finished all 75 and is a **CERTIFIED ACTION LEGEND**! Legend No. {legend}" if legend else f"🔴 **{name}** finished **{what}**!"
    return {"content": t, "allowed_mentions": {"parse": []}}

def send(url, payload):
    req = urllib.request.Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json", "User-Agent": "Action52-Tracker (https://github.com, 1.0)"})
    for _ in range(4):
        try:
            urllib.request.urlopen(req, timeout=20).read(); time.sleep(1); return True
        except urllib.error.HTTPError as e:
            if e.code != 429: print(f"::warning::Discord refused a post ({e.code})"); return False
            time.sleep(min(float(e.headers.get("Retry-After", 2)) + 0.5, 30))
        except (urllib.error.URLError, TimeoutError): time.sleep(3)
    return False

"""Reads Letterboxd feeds and finds challenge reviews in them."""
import csv, html, re, time, urllib.error, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

LB, TM = "{https://letterboxd.com}", "{https://themoviedb.org}"
AGENT = "Action52-Challenge-Tracker/1.0 (Letterboxd action movie challenge)"

def get(url, headers=None, tries=3):
    for n in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENT, **(headers or {})})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404) or n == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if n == tries - 1:
                raise
        time.sleep(3 * (n + 1))

def plain(text):
    text = re.sub(r"<img[^>]*>", "", text or "")
    text = re.sub(r"</p>\s*<p>|<br\s*/?>", "\n", text)
    return html.unescape(re.sub(r"<[^>]+>", "", text)).strip()

def has_tag(text, tag):
    return re.search(rf"(?<![\w]){re.escape(tag)}(?![\w])", text, re.I) is not None

def same_tag(text, cfg):
    """Turns the other accepted hashtags, such as #action52x27, into the official one."""
    for other in cfg.get("also_accept", []):
        text = re.sub(rf"(?<!\w)#{re.escape(other)}(?!\w)", "#" + cfg["tag"], text, flags=re.I)
    return text

def prompt_number(text, tag, top):
    """Finds the prompt number: '#actionx527 #14', '#actionx527 14' or '#14 #actionx527'."""
    t = re.escape(tag)
    for pat in (rf"#?{t}(?!\w)[\s,:;.\-–—(]*(?:prompt\s*)?#?\s*(\d{{1,2}})(?![\d%]|\s*/\s*\d|\.\d)",
                rf"#(\d{{1,2}})[\s,:;.\-–—)]*#?{t}(?!\w)",
                r"prompt\s*#?\s*(\d{1,2})(?!\d)",
                r"(?<!\w)#(\d{1,2})(?!\w)"):
        for m in re.finditer(pat, text, re.I):
            if 1 <= int(m[1]) <= top:
                return int(m[1])
    return None

def parse(xml):
    """Returns every diary entry in a feed, newest first. Lists are skipped."""
    out = []
    for it in ET.fromstring(xml).iter("item"):
        m = re.search(r"letterboxd-(?:review|watch)-(\d+)", it.findtext("guid") or "")
        if not m:
            continue
        g = lambda k: (it.findtext(LB + k) or "").strip()
        movie, tv = it.findtext(TM + "movieId"), it.findtext(TM + "tvId")
        out.append({
            "id": m[1], "link": (it.findtext("link") or "").strip(),
            "published": parsedate_to_datetime(it.findtext("pubDate")).timestamp(),
            "watched": g("watchedDate"), "title": g("filmTitle"), "year": g("filmYear"),
            "rating": float(g("memberRating")) if g("memberRating") else None,
            "film": f"movie/{movie}" if movie else f"tv/{tv}" if tv else "lb/" + g("filmTitle") + " " + g("filmYear"),
            "spoiler": "(contains spoilers)" in (it.findtext("title") or ""),
            "text": plain(it.findtext("description"))})
    return out

def merge(store, user, feed, cfg, top):
    """Adds new challenge reviews, updates edited ones, and drops any whose tag was removed.
    A review that has scrolled out of the feed is always kept."""
    import datetime as dt, zoneinfo
    texts = {}
    for e in feed:
        text = same_tag(e["text"], cfg)
        day = e["watched"] or dt.datetime.fromtimestamp(e["published"], zoneinfo.ZoneInfo(cfg["timezone"])).date().isoformat()
        if not has_tag(text, cfg["tag"]) or not cfg["start"] <= day <= cfg["end"]:
            store.pop(e["id"], None)
            continue
        old = store.get(e["id"], {})
        store[e["id"]] = {**{k: e[k] for k in ("link", "published", "title", "year", "rating", "film")},
            "watched": day, "user": user, "prompt": prompt_number(text, cfg["tag"], top),
            "watchalong": has_tag(text, cfg["watchalong_tag"]), "posted": old.get("posted", False)}
        texts[e["id"]] = (text, e["spoiler"])
    return texts

def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{(k or "").strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]

"""Channel analytics -> compact report Claude can read cheaply (analytics/report.md).

Sources (any or both):
  pull     YouTube Data + Analytics API (OAuth, read-only). Needs secrets/client_secret.json.
  import   CSV exported from YouTube Studio (Analytics > Advanced mode > Export).
Joined with videos/*/script.yaml (topic, format, hook_type, cta, duration) via youtube_id.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import re
from collections import defaultdict
from pathlib import Path

import yaml

from .config import ANALYTICS, SECRETS, VIDEOS

LATEST = ANALYTICS / "latest.csv"
SCOPES = ["https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/yt-analytics.readonly"]
FIELDS = ["youtube_id", "title", "published", "views", "engaged_views", "avg_view_s", "avg_view_pct",
          "likes", "comments", "shares", "subs_gained", "watch_min"]


def _creds():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    tok = SECRETS / "token.json"
    creds = Credentials.from_authorized_user_file(str(tok), SCOPES) if tok.exists() else None
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        cs = SECRETS / "client_secret.json"
        if not cs.exists():
            raise SystemExit("Missing secrets/client_secret.json. See docs/analytics-setup.md")
        creds = InstalledAppFlow.from_client_secrets_file(str(cs), SCOPES).run_local_server(port=0)
    tok.write_text(creds.to_json())
    return creds


def pull():
    from googleapiclient.discovery import build
    creds = _creds()
    yt = build("youtube", "v3", credentials=creds)
    ya = build("youtubeAnalytics", "v2", credentials=creds)
    ch = yt.channels().list(part="contentDetails,statistics,snippet", mine=True).execute()["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    vids, tok = {}, None
    while True:
        r = yt.playlistItems().list(part="contentDetails,snippet", playlistId=uploads, maxResults=50,
                                    pageToken=tok).execute()
        for it in r["items"]:
            vids[it["contentDetails"]["videoId"]] = {"title": it["snippet"]["title"],
                                                     "published": it["contentDetails"].get("videoPublishedAt", "")[:10]}
        tok = r.get("nextPageToken")
        if not tok:
            break
    today = dt.date.today().isoformat()
    base = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained"
    rows, cols = [], []
    for metrics in ("engagedViews," + base, base):
        try:
            rep = ya.reports().query(ids="channel==MINE", startDate="2020-01-01", endDate=today, metrics=metrics,
                                     dimensions="video", sort="-views", maxResults=200).execute()
            cols = [c["name"] for c in rep["columnHeaders"]]
            rows = rep.get("rows", [])
            break
        except Exception as e:  # engagedViews may be unavailable
            last = e
    else:
        raise SystemExit(f"analytics query failed: {last}")
    (ANALYTICS / "raw").mkdir(parents=True, exist_ok=True)
    (ANALYTICS / "raw" / f"{today}.json").write_text(json.dumps({"channel": ch, "cols": cols, "rows": rows}))
    out = []
    for r in rows:
        d = dict(zip(cols, r))
        v = vids.get(d["video"], {})
        out.append({"youtube_id": d["video"], "title": v.get("title", ""), "published": v.get("published", ""),
                    "views": d.get("views", 0), "engaged_views": d.get("engagedViews", ""),
                    "avg_view_s": d.get("averageViewDuration", 0), "avg_view_pct": d.get("averageViewPercentage", 0),
                    "likes": d.get("likes", 0), "comments": d.get("comments", 0), "shares": d.get("shares", 0),
                    "subs_gained": d.get("subscribersGained", 0), "watch_min": d.get("estimatedMinutesWatched", 0)})
    _write(out)
    s = ch["statistics"]
    print(f"pulled {len(out)} videos; channel subs={s.get('subscriberCount')} views={s.get('viewCount')}")


def _num(x):
    if x in (None, ""):
        return ""
    x = str(x).replace("%", "").replace(",", "").strip()
    if re.fullmatch(r"\d+:\d{2}(:\d{2})?", x):  # h:mm:ss or m:ss
        parts = [int(p) for p in x.split(":")]
        return sum(p * 60 ** i for i, p in enumerate(reversed(parts)))
    try:
        return float(x)
    except ValueError:
        return x


def import_csv(path: str):
    """Map YouTube Studio export columns (EN or DE UI) onto FIELDS."""
    alias = {
        "youtube_id": ["Content", "Inhalt", "Video", "Videos"],
        "title": ["Video title", "Videotitel"],
        "published": ["Video publish time", "Veröffentlichungszeitpunkt des Videos"],
        "views": ["Views", "Aufrufe"],
        "engaged_views": ["Engaged views", "Interaktionsbezogene Aufrufe"],
        "avg_view_s": ["Average view duration", "Durchschnittliche Wiedergabedauer"],
        "avg_view_pct": ["Average percentage viewed (%)", "Durchschnittlich angesehener Prozentsatz (%)"],
        "likes": ["Likes", "Mag ich"],
        "comments": ["Comments added", "Hinzugefügte Kommentare"],
        "shares": ["Shares", "Geteilte Inhalte"],
        "subs_gained": ["Subscribers gained", "Gewonnene Abonnenten", "Subscribers", "Abonnenten"],
        "watch_min": ["Watch time (hours)", "Wiedergabezeit (Stunden)"],
    }
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    out = []
    for r in rows:
        if (r.get("Content") or r.get("Inhalt") or r.get("Video") or r.get("Videos") or "").lower() in ("total", "gesamt", "insgesamt"):
            continue
        o = {}
        for f, names in alias.items():
            for n in names:
                if n in r:
                    o[f] = _num(r[n]) if f not in ("youtube_id", "title", "published") else r[n]
                    break
            else:
                o[f] = ""
        if o.get("watch_min") != "":
            o["watch_min"] = round(float(o["watch_min"]) * 60, 1)
        out.append(o)
    _write(out)
    print(f"imported {len(out)} rows from {path}")


def _write(rows):
    ANALYTICS.mkdir(exist_ok=True)
    with open(LATEST, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    report()


def _title_key(title):
    """Uploaded titles carry hashtags, script titles don't."""
    return "title:" + re.sub(r"\s*#\S+", "", title).strip().lower()


def _local_videos():
    m = {}
    for sy in VIDEOS.glob("*/script.yaml"):
        sc = yaml.safe_load(sy.read_text()) or {}
        tj = sy.parent / "build" / "timings.json"
        dur = round(json.loads(tj.read_text())["duration"], 1) if tj.exists() else ""
        info = {"folder": sy.parent.name, "topic": sc.get("topic", ""), "format": sc.get("format", ""),
                "hook_type": sc.get("hook_type", ""), "cta": sc.get("cta", ""), "dur": dur, "title": (sc.get("meta") or {}).get("title", "")}
        if sc.get("youtube_id"):
            m[sc["youtube_id"]] = info
        m[_title_key(info["title"])] = info
    return m


def report():
    if not LATEST.exists():
        raise SystemExit("no analytics yet: run `./sk stats pull` or `./sk stats import <csv>`")
    rows = list(csv.DictReader(open(LATEST)))
    local = _local_videos()
    for r in rows:
        info = local.get(r["youtube_id"]) or local.get(_title_key(r["title"])) or {}
        r.update({k: info.get(k, "") for k in ("folder", "topic", "format", "hook_type", "cta", "dur")})
    f = lambda r, k: float(r[k]) if r.get(k) not in ("", None) else 0.0
    n = lambda r, k: f"{f(r, k):.0f}" if r.get(k) not in ("", None) else "–"   # – = not in the export
    rows.sort(key=lambda r: -f(r, "views"))
    lines = [f"# Analytics report ({dt.date.today()})", "",
             "| # | folder | views | avg% | avg s | dur | subs | likes | shares | topic | format | hook |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        lines.append(f"| {i} | {r['folder'] or r['title'][:28]} | {f(r,'views'):.0f} | {n(r,'avg_view_pct')} | "
                     f"{n(r,'avg_view_s')} | {r['dur']} | {n(r,'subs_gained')} | {n(r,'likes')} | "
                     f"{n(r,'shares')} | {r['topic']} | {r['format']} | {r['hook_type']} |")
    for dim in ("topic", "format", "hook_type", "cta"):
        g = defaultdict(list)
        for r in rows:
            if r[dim]:
                g[r[dim]].append(r)
        if not g:
            continue
        lines += ["", f"## by {dim}", "| value | n | median views | avg % viewed | subs/1k views |", "|---|---|---|---|---|"]
        stats = []
        for k, rs in g.items():
            vs = sorted(f(r, "views") for r in rs)
            med = vs[len(vs) // 2]
            pct = sum(f(r, "avg_view_pct") for r in rs) / len(rs)
            tv = sum(vs) or 1
            spk = sum(f(r, "subs_gained") for r in rs) / tv * 1000
            stats.append((med, f"| {k} | {len(rs)} | {med:.0f} | {pct:.0f} | {spk:.1f} |"))
        lines += [s for _, s in sorted(stats, reverse=True)]
    unmatched = [r["title"] for r in rows if not r["folder"]]
    if unmatched:
        lines += ["", f"_unmatched (no local folder / youtube_id): {len(unmatched)}_"]
    (ANALYTICS / "report.md").write_text("\n".join(lines) + "\n")
    print(f"wrote analytics/report.md ({len(rows)} videos)")

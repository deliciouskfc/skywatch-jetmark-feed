#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SkyWatch 手机订阅 feed 的云端生成器（GitHub Actions 用）。

- 读环境变量 JETMARK_TOKEN（GitHub repo secret）
- 调 JetMark 公开的机场表 + 登录态 /v1/flights（今天/明天，全部机场）
- 生成与 SkyWatch `parseFlightPack` 兼容的 jetmark.json（放在仓库根）
- 不写 token；不依赖电脑

本地也可直接跑（设 JETMARK_TOKEN）；写 output 默认 jetmark.json。
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

TZ8 = dt.timezone(dt.timedelta(hours=8))
BASE = "https://mini-api.jetmark.cn"
UA = "SkyWatch JetMark feed updater (github actions)"
RARITY = {"exceptional": "极少", "rare": "稀有", "uncommon": "少见",
          "common": "常见", "ordinary": "普通"}
NUMBER_RE = re.compile(r"^[A-Z0-9]{2,3}\d{1,5}[A-Z]?$")
TIME_RE = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$")
REG_RE = re.compile(r"^(?=.*[A-Z])[A-Z0-9]+(?:-[A-Z0-9]+)?$")
MODEL_RE = re.compile(r"^[A-Z0-9][A-Z0-9 -]{1,13}$")
CATEGORIES = {"paint", "sticker", "special", ""}
GRADES = {"极少", "稀有", "少见", "常见", "普通", "数据不足", ""}


def clean(v, limit=80):
    s = str(v or "").strip()
    if s in ("--", "-", "未知", "N/A"):
        return ""
    return s[:limit]


def grade_of(rv):
    if not isinstance(rv, dict) or not rv:
        return ""
    l = str(rv.get("l") or "").strip()
    if rv.get("a") == 1 and l:
        return RARITY.get(l, "数据不足")
    return "数据不足"


def get(url, token=None, timeout=40, tries=3):
    last = None
    for i in range(tries):
        try:
            h = {"User-Agent": UA, "Accept": "application/json"}
            if token:
                h["Authorization"] = "Bearer " + token
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(1.5 * (i + 1))
    raise last


def main():
    token = os.environ.get("JETMARK_TOKEN", "").strip()
    if not token:
        raise SystemExit("JETMARK_TOKEN secret is missing")
    out_path = pathlib.Path(os.environ.get("FEED_OUT", "jetmark.json"))
    now = dt.datetime.now(TZ8)
    dates = [now.date().isoformat(), (now.date() + dt.timedelta(days=1)).isoformat()]
    codes = [str(x).upper() for x in get("https://jetmark.xyz/api/airports") if str(x).strip()]
    codes = [c for c in codes if re.fullmatch(r"[A-Z]{3}", c) and c != "TEST"]

    jobs = [(c, d) for d in dates for c in codes]

    def one(job):
        c, d = job
        url = BASE + "/v1/flights?" + urllib.parse.urlencode({"airport": c, "date": d})
        j = get(url, token)
        return c, d, (j or {}).get("fl") or []

    results = {}
    errors = []
    with cf.ThreadPoolExecutor(max_workers=6) as pool:
        for c, d, fl in pool.map(one, jobs):
            results[(c, d)] = fl
    rows, seen, skipped = [], set(), 0
    for (c, d) in jobs:
        fl = results.get((c, d), [])
        for x in fl:
            day = str(x.get("fd") or d)[:10]
            airport = str(x.get("ap") or c).upper()
            number = re.sub(r"\s+", "", str(x.get("fn") or "").upper())
            direction = "arrival" if x.get("ia") else "departure"
            tm = str(x.get("tm") or "")
            if not TIME_RE.match(tm):
                tm = ""
            reg = clean(x.get("rg"), 10).upper()
            model = clean(x.get("md"), 14).upper().replace(" ", "")
            if day not in dates or airport not in codes or not NUMBER_RE.match(number):
                skipped += 1; continue
            if reg and (not REG_RE.match(reg) or len(re.sub(r"[^A-Z0-9]", "", reg)) < 3):
                skipped += 1; continue
            if model and not MODEL_RE.match(model):
                skipped += 1; continue
            cat = str(x.get("paintCategory") or "")
            grade = grade_of(x.get("rv"))
            if cat not in CATEGORIES or grade not in GRADES:
                skipped += 1; continue
            key = (day, airport, number, direction)
            if key in seen:
                skipped += 1; continue
            seen.add(key)
            rows.append({"day": day, "airport": airport, "number": number,
                         "direction": direction, "time": tm, "reg": reg,
                         "type": model, "other": clean(x.get("og"), 65),
                         "carrier": clean(x.get("al"), 66),
                         "paint": clean(x.get("pt"), 80), "category": cat,
                         "grade": grade, "stamp": ""})
    # sort for determinism
    rows.sort(key=lambda r: (r["day"], r["airport"], r["time"], r["number"], r["direction"]))
    text = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))
    if len(text.encode("utf-8")) > 4 * 1024 * 1024:
        raise SystemExit("feed exceeds 4MB")
    out_path.write_text(text, encoding="utf-8")
    print(json.dumps({"rows": len(rows), "bytes": len(text.encode("utf-8")),
                      "dates": dates, "airports": len(codes), "skipped": skipped,
                      "errors": errors}, ensure_ascii=False))
    try:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(f"JetMark feed: {len(rows)} rows, {len(text.encode('utf-8'))} bytes, dates {dates}\n")
    except Exception:
        pass


if __name__ == "__main__":
    main()

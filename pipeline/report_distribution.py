#!/usr/bin/env python3
"""统计已完成学者的机构 / 国家分布，输出可追溯的日报快照。

口径：
  - 样本 = batch_001/checkpoint.json 中 wp2 已完成的学者（命中本人且抓完论文）；
  - 国家/机构 = 命中作者（candidates 中 author_id == checkpoint.oa_author_id）的
    last_known_institutions；主机构取第一条，兼职机构单列，避免混算；
  - 名单原始国家 = source_scholar.jsonl 的 raw_payload.cntry_iso3，仅作对照。

输出（写到 <root>/output/distribution/）：
  - country_distribution.csv   主机构国家分布 + 含兼职国家分布 + 名单口径
  - institution_distribution.csv  主机构 / 含兼职机构 Count
  - latest.md                  人看的简报（含人数、时间戳与两张表）
  - history.csv                每次运行追加一行快照，便于看跨天趋势

用法：
  python3 pipeline/report_distribution.py [--root /path/to/OpenAlex] [--tag auto|manual|done]
只读数据文件，不联网、不改跑批数据。
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path

BATCH = "batch_001"
OUT = "output/distribution"


def load_jsonl(path: Path):
    out = []
    if not path.exists():
        return out
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return out


def fmt_ts() -> str:
    return datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M:%S")


def main() -> int:
    ap = argparse.ArgumentParser(description="统计已完成学者的机构/国家分布")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--tag", default="manual", help="触发来源标记，写入 history.csv")
    args = ap.parse_args()

    root = Path(args.root)
    base = root / "pipeline" / "data" / BATCH
    outdir = root / OUT
    outdir.mkdir(parents=True, exist_ok=True)

    cp_path = base / "checkpoint.json"
    if not cp_path.exists():
        print(f"[SKIP] 无 checkpoint：{cp_path}")
        return 0
    cp = json.loads(cp_path.read_text(encoding="utf-8"))
    done = [sid for sid, v in cp.items() if isinstance(v, dict) and v.get("wp2")]

    source = {str(r["src_id"]): r for r in load_jsonl(base / "source_scholar.jsonl")}
    cands = {str(r["src_id"]): r for r in load_jsonl(base / "candidates.jsonl")}

    country_main: Counter = Counter()
    country_all: Counter = Counter()
    inst_main: Counter = Counter()
    inst_all: Counter = Counter()
    roster_country: Counter = Counter()
    no_inst = 0
    missing_cc = 0
    multi = 0

    for sid in done:
        st = cp[sid]
        aaid = st.get("oa_author_id", "")
        top = None
        for x in (cands.get(sid, {}).get("candidates") or []):
            if isinstance(x, dict) and x.get("author_id") == aaid:
                top = x
                break
        if top is None:
            cl = cands.get(sid, {}).get("candidates") or []
            if cl and isinstance(cl[0], dict):
                top = cl[0]

        insts = [y for y in ((top or {}).get("last_known_institutions") or [])
                 if isinstance(y, dict)]
        if not insts:
            no_inst += 1
        else:
            if len(insts) > 1:
                multi += 1
            main = insts[0]
            nm = main.get("display_name")
            if nm:
                inst_main[nm] += 1
            cc = main.get("country_code")
            if cc:
                country_main[cc] += 1
            else:
                missing_cc += 1
            seen = set()
            for y in insts:
                yn = y.get("display_name")
                if yn:
                    inst_all[yn] += 1
                yc = y.get("country_code")
                if yc and yc not in seen:
                    country_all[yc] += 1
                    seen.add(yc)

        s = source.get(sid, {})
        iso = (s.get("raw_payload") or {}).get("cntry_iso3") or s.get("cntry")
        if iso:
            roster_country[str(iso).upper()] += 1

    n = len(done)
    ts = fmt_ts()

    # ---- CSV：国家 ----
    with (outdir / "country_distribution.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["country_code", "primary_count", "primary_pct",
                    "all_inst_count", "all_inst_pct", "roster_count", "roster_pct"])
        codes = sorted(set(country_main) | set(country_all) | set(roster_country))
        for c in sorted(codes, key=lambda x: -country_main.get(x, 0)):
            a, b, r = country_main.get(c, 0), country_all.get(c, 0), roster_country.get(c, 0)
            w.writerow([c, a, f"{a/n:.2%}" if n else "", b, f"{b/n:.2%}" if n else "",
                        r, f"{r/n:.2%}" if n else ""])

    # ---- CSV：机构 ----
    with (outdir / "institution_distribution.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["institution", "primary_count", "primary_pct", "all_count", "all_pct"])
        names = sorted(set(inst_main) | set(inst_all),
                       key=lambda x: -(inst_main.get(x, 0) + inst_all.get(x, 0)))
        for nm in names:
            a, b = inst_main.get(nm, 0), inst_all.get(nm, 0)
            w.writerow([nm, a, f"{a/n:.2%}" if n else "", b, f"{b/n:.2%}" if n else ""])

    # ---- Markdown 日报 ----
    def md_table(ctr: Counter, total: int, topn: int = 20) -> list[str]:
        rows = ["| 类别 | 数量 | 占比 |", "|---|---:|---:|"]
        for k, v in ctr.most_common(topn):
            rows.append(f"| {k} | {v} | {v/n:.1%} |" if n else f"| {k} | {v} | - |")
        return rows

    lines = [
        f"# 学者机构 / 国家分布（截至 {ts}）", "",
        f"- 已完成学者：**{n} / 5000**",
        f"- 命中作者无机构信息：{no_inst} 人；主机构缺国家码：{missing_cc} 人",
        f"- 多机构任职（跨国/多校）：{multi} 人（{multi/n:.1%}）" if n else "- 多机构任职：0",
        "", "## 国家分布（主机构）", "",
        *md_table(country_main, n), "",
        "## 国家分布（含兼职机构，按学者去重计国家）", "",
        *md_table(country_all, n), "",
        "## 主机构 Top 15", "",
        *md_table(inst_main, n, 15), "",
        "## 全部机构 Top 20（含兼职）", "",
        *md_table(inst_all, n, 20), "",
        "---", "",
        "口径：样本为 checkpoint 中 wp2 完成的学者；国家/机构取 OpenAlex 命中作者的",
        "last_known_institutions（主机构取第一条，兼职单列）。名单原始 cntry_iso3 对照见",
        "country_distribution.csv。", "",
    ]
    (outdir / "latest.md").write_text("\n".join(lines), encoding="utf-8")

    # ---- history：一人次一行 ----
    hist = outdir / "history.csv"
    new = not hist.exists()
    with hist.open("a", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["ts", "tag", "done", "country_n", "us_pct", "gb_pct", "cn_pct",
                        "multi_pct", "no_inst"])
        w.writerow([ts, args.tag, n, len(country_main),
                    f"{country_main.get('US',0)/n:.2%}" if n else "",
                    f"{country_main.get('GB',0)/n:.2%}" if n else "",
                    f"{country_main.get('CN',0)/n:.2%}" if n else "",
                    f"{multi/n:.2%}" if n else "", no_inst])

    print(f"[DIST] {ts} 已完成 {n} 人 | 国家 {len(country_main)} 个 | "
          f"US {country_main.get('US',0)} GB {country_main.get('GB',0)} CN {country_main.get('CN',0)}")
    print(f"[DIST] 报告：{outdir/'latest.md'}；数据：country_distribution.csv / "
          f"institution_distribution.csv；趋势：history.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

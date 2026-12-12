#!/usr/bin/env bash
# 5,000 人智能续跑（无人值守，供每日定时触发）
#
# 行为：
#   1) 读 batch_001/checkpoint.json 统计 wp2 已完成人数；
#   2) 未完成 -> 检查是否有剩余额度 -> 续抓（--no-fresh，保留断点）；
#   3) 已完成 -> 进入落库阶段（--stage db），重建快照与工作簿；
#   4) 每天额度耗尽时脚本会干净退出（退出码 3），次日再次触发即可。
#
# 关键点：
#   - 成本账本 cost_ledger.json 在首次 --fresh 时继承了旧 1000 人的 $1.9621，
#     故本脚本把闸门提到 $13（覆盖继承值），确保 5000 人全量能跑满。
#   - 全程 --no-fresh / --no-backup：不重建子集、不重复备份已发布文件。
#   - 日志追加到 ~/openalex-logs，便于跨天追溯。
#   - 每次运行结束都会调用 pipeline/report_distribution.py 更新分布日报
#     （output/distribution/ 下的 latest.md / *.csv / history.csv），无论本轮是
#     续抓、落库还是等待额度，便于逐日跟踪国家与机构结构。
#
# 用法：
#   bash design/auto_continue_5000.sh            # 正常运行（抓或落库）
#   bash design/auto_continue_5000.sh --status   # 只看状态，不做任何动作

set -uo pipefail

ROOT="${OPENALEX_ROOT:-/mnt/c/Users/Administrator/Desktop/OpenAlex}"
ENV_DIR="${ENV_DIR:-/home/v/.openalex_env}"
PY="${PY:-/home/v/.venvs/openalex/bin/python}"
LOG_DIR="${LOG_DIR:-/home/v/openalex-logs}"
BACKUP_DIR="${BACKUP_DIR:-/home/v/openalex-archives}"
SUBSET="${OA_SUBSET_SIZE:-5000}"
CAP="${OA_COST_CAP_USD:-13.00}"   # 覆盖继承的旧账本，确保跑满 5000 人
BASE="$ROOT/pipeline/data/batch_001"
mkdir -p "$LOG_DIR"

STATUS_ONLY=0
[[ "${1:-}" == "--status" ]] && STATUS_ONLY=1

# ---------- 退出时更新分布日报（覆盖所有正常退出路径；--status 只读不写） ----------
report_dist() {
    [[ $STATUS_ONLY -eq 1 ]] && return 0
    local tag="auto"
    [[ -f "$BASE/5000_DONE.flag" ]] && tag="done"
    if [[ -f "$ROOT/pipeline/report_distribution.py" ]]; then
        "$PY" "$ROOT/pipeline/report_distribution.py" --root "$ROOT" --tag "$tag" \
            >> "$LOG_DIR/auto_5000_dist.log" 2>&1 || echo "[WARN] 分布统计失败（不影响跑批）"
    fi
}
trap report_dist EXIT

# ---------- 全局完成标记（落库成功后写入，避免后续触发重复落库） ----------
FLAG="$BASE/5000_DONE.flag"
if [[ -f "$FLAG" && $STATUS_ONLY -eq 0 ]]; then
    echo "[DONE] 检测到完成标记 $FLAG，5000 人全链路已完成，无需操作"
    exit 0
fi

# ---------- 完成度 ----------
DONE=$(python3 - "$BASE/checkpoint.json" <<'PY'
import json, os, sys
p = sys.argv[1]
if not os.path.exists(p):
    print(0); raise SystemExit
d = json.load(open(p))
print(sum(1 for v in d.values()
          if isinstance(v, dict) and v.get("wp2")))
PY
)
echo "[STATUS] wp2 完成 $DONE / $SUBSET"

if [[ $STATUS_ONLY -eq 1 ]]; then
    tail -5 "$LOG_DIR"/*fetch*.log 2>/dev/null | tail -20
    exit 0
fi

if (( DONE >= SUBSET )); then
    echo "[ROUTE] 抓取已完成 -> 落库/分析/导出"
    cd "$ROOT" || exit 2
    OPENALEX_ROOT="$ROOT" ENV_DIR="$ENV_DIR" PY="$PY" LOG_DIR="$LOG_DIR" \
    BACKUP_DIR="$BACKUP_DIR" OA_SUBSET_SIZE="$SUBSET" OA_COST_CAP_USD="$CAP" \
    bash design/run_rerun_5000.sh --stage db --no-fresh --no-backup 2>&1 \
        | tee -a "$LOG_DIR/auto_5000_db.log"
    rc=${PIPESTATUS[0]}
    if [[ $rc -eq 0 ]]; then
        date -Is > "$FLAG"
        echo "[DONE] 已写入完成标记 $FLAG"
    fi
    exit "$rc"
fi

# ---------- 进程锁：已有抓取进程在跑则不重复启动（避免并发写同一 checkpoint） ----------
# 注意：放在落库分支之后，抓完要落库时不受此锁影响。
if pgrep -f "rerun_1000.py.*--stage fetch" >/dev/null 2>&1; then
    echo "[SKIP] 检测到已有抓取进程在运行，本次只更新分布日报，不重复启动"
    exit 0
fi

# ---------- 额度预检（两把 key 至少一把有余额） ----------
QUOTA_OK=$(python3 - "$ENV_DIR/api.env" <<'PY'
import json, os, sys, urllib.request, urllib.error
env = {}
p = sys.argv[1]
if os.path.exists(p):
    for line in open(p, encoding="utf-8"):
        s = line.strip()
        if s and not s.startswith("#") and "=" in s:
            k, v = s.split("=", 1); env[k.strip()] = v.strip().strip("'\"")
keys = [env.get(f"OPENALEX_API_KEY_{i}", "") for i in range(1, 9)]
keys = [k for k in keys if k]
if not keys:
    print("nokey"); raise SystemExit
for k in keys:
    try:
        req = urllib.request.Request(
            "https://api.openalex.org/rate-limit",
            headers={"Authorization": f"Bearer {k}", "User-Agent": "oa-quota/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            d = json.loads(r.read().decode())
        rl = d.get("rate_limit", {})
        if float(rl.get("daily_remaining_usd") or 0) > 0 or float(rl.get("prepaid_balance_usd") or 0) > 0:
            print("ok"); raise SystemExit
    except Exception:
        continue
print("empty")
PY
)
echo "[QUOTA] $QUOTA_OK"

if [[ "$QUOTA_OK" != "ok" ]]; then
    echo "[WAIT] 当前两把 key 均无当日额度，等待下次重置（北京时间 08:00）"
    exit 3
fi

# ---------- 续抓 ----------
echo "[ROUTE] 未完成 -> 续抓（--no-fresh，成本闸门 \$$CAP）"
cd "$ROOT" || exit 2
OPENALEX_ROOT="$ROOT" ENV_DIR="$ENV_DIR" PY="$PY" LOG_DIR="$LOG_DIR" \
BACKUP_DIR="$BACKUP_DIR" OA_SUBSET_SIZE="$SUBSET" OA_COST_CAP_USD="$CAP" \
bash design/run_rerun_5000.sh --stage fetch --no-fresh --no-backup 2>&1 \
    | tee -a "$LOG_DIR/auto_5000_fetch.log"
exit ${PIPESTATUS[0]}

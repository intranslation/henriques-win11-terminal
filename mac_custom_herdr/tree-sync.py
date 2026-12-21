#!/usr/bin/env python3
"""Report each workspace's agents as tokens so the Spaces sidebar block renders a tree.

Per workspace: $wait (blocked count). Per agent slot N: $aN (name + time in state),
$tN (title), $iN (tab, model, context tokens).
"""
import glob, json, os, re, subprocess, sys, threading, time

MAX = 4
TTL = 10000
SRC = "tree-sync"
GLYPH = {"working": "◑", "idle": "○", "done": "●", "blocked": "▲"}
METRIC_ROWS = 6
STATE_FILE = os.path.expanduser("~/.config/herdr/tree-sync.state.json")
TAIL = 400_000

def herdr(*args):
    r = subprocess.run(["herdr", *args], capture_output=True, text=True)
    return json.loads(r.stdout)["result"] if r.stdout.strip() else {}

def fmt_age(sec):
    sec = int(sec)
    if sec < 60: return f"{sec}s"
    if sec < 3600: return f"{sec // 60}m"
    if sec < 86400: return f"{sec // 3600}h{(sec % 3600) // 60:02d}m"
    return f"{sec // 86400}d"

def fmt_tokens(n):
    return f"{n / 1000:.0f}k" if n < 1_000_000 else f"{n / 1_000_000:.1f}M"

_tx_cache = {}  # session id -> (path, mtime, (model, ctx))
def model_ctx(session_id):
    if not session_id: return None
    path = _tx_cache.get(session_id, (None,))[0]
    if not path or not os.path.exists(path):
        hits = glob.glob(os.path.expanduser(f"~/.claude/projects/*/{session_id}.jsonl"))
        if not hits: return None
        path = hits[0]
    mtime = os.path.getmtime(path)
    c = _tx_cache.get(session_id)
    if c and c[1] == mtime: return c[2]
    result = None
    with open(path, "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - TAIL))
        for line in f.read().decode("utf-8", "ignore").splitlines():
            try: o = json.loads(line)
            except Exception: continue
            m = o.get("message")
            if o.get("type") == "assistant" and isinstance(m, dict) and m.get("usage"):
                u = m["usage"]
                ctx = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                result = (str(m.get("model", "")).removeprefix("claude-"), ctx)
    _tx_cache[session_id] = (path, mtime, result)
    return result

def load_state():
    try: return json.load(open(STATE_FILE))
    except Exception: return {}

def sh(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    return r.stdout if r.returncode == 0 else ""

_cpu = {"v": None}
def _cpu_loop():
    while True:
        try:
            lines = [l for l in sh("top", "-l", "2", "-s", "1", "-n", "0").splitlines() if "CPU usage" in l]
            _cpu["v"] = 100 - float(re.search(r"([\d.]+)% idle", lines[-1]).group(1))
        except Exception:
            pass
        time.sleep(3)

def ram():
    vm = sh("vm_stat")
    ps = int(re.search(r"page size of (\d+)", vm).group(1))
    g = lambda k: int(re.search(rf"{k}:\s+(\d+)", vm).group(1))
    used = (g("Anonymous pages") + g("Pages wired down") + g("Pages occupied by compressor")) * ps
    return used, int(sh("sysctl", "-n", "hw.memsize"))

_commits = {"t": 0, "v": (0, 0)}
def commits(agents):
    """Commits made today by the git user, across the repos the agents are working in."""
    if time.time() - _commits["t"] < 30: return _commits["v"]
    tops = set()
    for a in agents:
        t = sh("git", "-C", a.get("cwd") or ".", "rev-parse", "--show-toplevel").strip()
        if t: tops.add(t)
    who = sh("git", "config", "user.name").strip()
    hashes = set()
    for t in tops:
        cmd = ["git", "-C", t, "log", "--all", "--since=midnight", "--format=%H"]
        if who: cmd.append(f"--author={who}")
        hashes.update(sh(*cmd).split())
    _commits.update(t=time.time(), v=(len(hashes), len(tops)))
    return _commits["v"]

def gauge(pct):
    glyph = "●" if pct < 60 else "◐" if pct < 85 else "◉"
    n = max(0, min(10, round(pct / 10)))
    return glyph, "█" * n + "░" * (10 - n)

def report_metrics(agents, wss, tabs, st):
    """Attach metric tokens to one live agent pane so the Agents sidebar block renders them."""
    host = min((a["pane_id"] for a in agents), default=None)
    prev = st.get("host")
    if prev and prev != host:
        clear = []
        for k in ["nh"] + [f"m{i+1}" for i in range(METRIC_ROWS)]: clear += ["--clear-token", k]
        herdr("pane", "report-metadata", prev, "--source", "notes", *clear)
    st["host"] = host
    if not host: return
    for a in agents:
        if a["pane_id"] != host:
            herdr("pane", "report-metadata", a["pane_id"], "--source", "notes", "--ttl-ms", str(TTL),
                  "--token", "nh=\u2800")
    rows = []
    cpu = _cpu["v"]
    if cpu is not None:
        g, b = gauge(cpu)
        rows.append(f"{g} CPU  {b} {cpu:.0f}%")
    try:
        used, total = ram()
        g, b = gauge(100 * used / total)
        rows.append(f"{g} RAM  {b} {used / 2**30:.0f}/{total / 2**30:.0f}G")
    except Exception:
        pass
    n, repos = commits(agents)
    rows.append(f"▸ commits today  {n} · {repos} repo{'s' if repos != 1 else ''}")
    c = {}
    for a in agents: c[a.get("agent_status")] = c.get(a.get("agent_status"), 0) + 1
    detail = " · ".join(f"{c[k]} {k}" for k in ("working", "blocked", "done", "idle") if c.get(k))
    rows.append(f"▸ agents  {len(agents)}" + (f" · {detail}" if detail else ""))
    rows.append(f"▸ terminals  {sum(w.get('pane_count', 0) for w in wss)} panes")
    rows.append(f"▸ tabs {len(tabs)} · spaces {len(wss)}")
    st["seq"] = st.get("seq", int(time.time() * 1000)) + 1
    args = ["pane", "report-metadata", host, "--source", "notes", "--seq", str(st["seq"]),
            "--ttl-ms", str(TTL), "--token", "nh=metrics"]
    for i in range(METRIC_ROWS):
        k = f"m{i+1}"
        if i < len(rows): args += ["--token", f"{k}={rows[i]}"[:80]]
        else: args += ["--clear-token", k]
    herdr(*args)

def main():
    nstate = {}
    threading.Thread(target=_cpu_loop, daemon=True).start()
    seq = int(time.time() * 1000)
    state = load_state()  # pane_id -> [status, since_epoch]
    while True:
        try:
            now = time.time()
            wss = herdr("workspace", "list").get("workspaces", [])
            agents = herdr("agent", "list").get("agents", [])
            tabs = {t["tab_id"]: t["number"] for t in herdr("tab", "list").get("tabs", [])}
            live = set()
            for a in agents:
                pid, st = a["pane_id"], a.get("agent_status")
                live.add(pid)
                if pid not in state or state[pid][0] != st:
                    state[pid] = [st, now]
            state = {k: v for k, v in state.items() if k in live}
            json.dump(state, open(STATE_FILE, "w"))

            by_ws = {}
            for a in agents:
                by_ws.setdefault(a["workspace_id"], []).append(a)
            seq += 1
            for ws in wss:
                kids_all = sorted(by_ws.get(ws["workspace_id"], []), key=lambda a: a["pane_id"])
                kids = kids_all[:MAX]
                args = ["workspace", "report-metadata", ws["workspace_id"], "--source", SRC,
                        "--seq", str(seq), "--ttl-ms", str(TTL)]
                blocked = sum(1 for a in kids_all if a.get("agent_status") == "blocked")
                if blocked: args += ["--token", f"wait=▲ {blocked} waiting"]
                else: args += ["--clear-token", "wait"]
                for i in range(MAX):
                    n, t, f = f"a{i+1}", f"t{i+1}", f"i{i+1}"
                    if i >= len(kids):
                        args += ["--clear-token", n, "--clear-token", t, "--clear-token", f]
                        if i < MAX - 1: args += ["--clear-token", f"s{i+1}"]
                        continue
                    a = kids[i]
                    last = i == len(kids) - 1
                    st = a.get("agent_status")
                    g = GLYPH.get(st, "?")
                    since = state.get(a["pane_id"], [st, now])[1]
                    pipe = " " if last else "│"
                    args += ["--token", f"{n}={'└' if last else '├'} {g} {a['agent']} · {fmt_age(now - since)}"[:80]]
                    args += ["--token", f"{t}={pipe}   {a.get('terminal_title_stripped') or ''}"[:80]]
                    parts = [f"tab {tabs.get(a['tab_id'], '?')}"]
                    mc = model_ctx((a.get("agent_session") or {}).get("value"))
                    if mc:
                        parts += [mc[0], fmt_tokens(mc[1])]
                    args += ["--token", f"{f}={pipe}   {' · '.join(parts)}"[:80]]
                    if i < MAX - 1:
                        if last: args += ["--clear-token", f"s{i+1}"]
                        else: args += ["--token", f"s{i+1}=│"]
                herdr(*args)
            report_metrics(agents, wss, tabs, nstate)
        except Exception as e:
            print("tree-sync error:", e, file=sys.stderr)
        time.sleep(2)

main()

#!/usr/bin/env python3
"""Generate an interactive offline HTML LeetCode activity heatmap from git history.

Scans every commit touching *.ipynb files (plus uncommitted working-tree
notebooks unless --no-uncommitted is passed), enriches problems with
data/lc_metadata.json and PROGRESS.md when available, and writes a
self-contained HTML dashboard to analysis/leetcode-heatmap.html.
"""

from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import re
import subprocess
import sys
from pathlib import Path

LC_HEADING_RE = re.compile(r"^##\s*LC[\s\-_]*(\d+)\b(.*)$", re.IGNORECASE)
H1_RE = re.compile(r"^#\s+")
H3_TEST_RE = re.compile(r"^###\s*Tests?\b", re.IGNORECASE)
H3_TIMEIT_RE = re.compile(r"^###\s*(?:Timeits?|Benchmarks?)\b", re.IGNORECASE)
H3_RE = re.compile(r"^###\s+")
TODO_BODY_RE = re.compile(
    r"throw\s+new\s+UnsupportedOperationException|raise\s+NotImplementedError|generated:\s*todo",
    re.IGNORECASE,
)
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(repo), *args],
        text=True,
        errors="replace",
    )


def lang_for_path(path: str) -> str:
    return "Java" if path.endswith(".java.ipynb") else "Python"


def topic_from_path(path: str) -> str:
    stem = Path(path).name
    for suffix in (".java.ipynb", ".ipynb"):
        if stem.endswith(suffix):
            stem = stem[: -len(suffix)]
            break
    return stem.strip() or "Other"


def clean_heading_title(raw_rest: str) -> str:
    title = raw_rest.strip().lstrip("—–-:").strip()
    title = MD_LINK_RE.sub(r"\1", title)
    title = re.sub(r"\s*\((?:Easy|Medium|Hard)\)\s*$", "", title, flags=re.IGNORECASE)
    return title.strip()


def strip_comments(src: str) -> list[str]:
    code_lines: list[str] = []
    in_block = False
    for line in src.splitlines():
        s = line.strip()
        if not s:
            continue
        if in_block:
            if "*/" in s:
                in_block = False
            continue
        if s.startswith("/*"):
            if "*/" not in s:
                in_block = True
            continue
        if s.startswith("//") or s.startswith("#"):
            continue
        code_lines.append(s)
    return code_lines


def is_stub_code(src: str) -> bool:
    stripped = src.strip()
    if not stripped:
        return True
    if TODO_BODY_RE.search(stripped):
        return True

    code_lines = strip_comments(stripped)
    if not code_lines:
        return True

    joined = " ".join(code_lines)

    # Single-method Java/JShell stub returning a trivial constant
    if len(code_lines) <= 4 and re.fullmatch(
        r"[^;{}]+\{\s*(return\s+(null|0|false|true|-1|\"\"|new\s+[\w<>\[\]]+\{\}|new\s+[\w<>\[\]]+\[0\])\s*;)?\s*\}",
        joined,
    ):
        return True

    # Interface/class scaffold whose only method is a trivial TODO stub
    if (
        len(code_lines) <= 8
        and re.search(r"\b(?:TODO|todo)\b", stripped)
        and re.search(r"\breturn\s+(?:null|0|false|true|-1|\"\")\s*;", joined)
    ):
        return True

    # Trivial Python stub (pass / ... / empty return)
    if len(code_lines) <= 2 and re.fullmatch(
        r"def\s+\w+\([^)]*\)[^:]*:\s*(pass|\.\.\.|return(\s+(None|0|False|True|\[\]|\{\}|\"\"))?)",
        joined,
    ):
        return True
    if len(code_lines) <= 3 and re.search(r"^\s*(?:pass|\.\.\.)\s*$", stripped, re.MULTILINE):
        return True

    return False


def is_harness_code(src: str) -> bool:
    return bool(
        re.search(
            r"\bRUN_TESTS\b|\bRUN_TIMEITS\b|\bbenchmarkSink_\d+|\binterface\s+Fn_\d+|\bfns_\d+\s*=|\btests_\d+\s*=",
            src,
        )
    )


def parse_notebook_sections(nb_text: str, path: str) -> dict[int, dict]:
    try:
        nb = json.loads(nb_text)
    except (json.JSONDecodeError, TypeError):
        return {}

    lang = lang_for_path(path)
    topic_guess = topic_from_path(path)
    sections: dict[int, dict] = {}
    current_lc: int | None = None
    in_test_or_timeit = False

    for cell in nb.get("cells", []):
        ctype = cell.get("cell_type")
        src = "".join(cell.get("source", []))
        if ctype == "markdown":
            for line in src.splitlines():
                s = line.strip()
                m = LC_HEADING_RE.match(s)
                if m:
                    current_lc = int(m.group(1))
                    in_test_or_timeit = False
                    title = clean_heading_title(m.group(2))
                    if current_lc not in sections:
                        sections[current_lc] = {
                            "lc": current_lc,
                            "title": title,
                            "lang": lang,
                            "topic_guess": topic_guess,
                            "sol_count": 0,
                            "stub_count": 0,
                            "sol_text": [],
                        }
                    elif title and not sections[current_lc]["title"]:
                        sections[current_lc]["title"] = title
                    break
                if H1_RE.match(s):
                    current_lc = None
                    in_test_or_timeit = False
                    break
                if H3_TEST_RE.match(s) or H3_TIMEIT_RE.match(s):
                    in_test_or_timeit = True
                    break
                if H3_RE.match(s):
                    in_test_or_timeit = False
                    break
        elif ctype == "code" and current_lc is not None and not in_test_or_timeit:
            if not src.strip() or is_harness_code(src):
                continue
            sec = sections[current_lc]
            if is_stub_code(src):
                sec["stub_count"] += 1
            else:
                sec["sol_count"] += 1
                sec["sol_text"].append(src.strip())

    return sections


def load_metadata(repo: Path) -> dict[int, dict]:
    meta_path = repo / "data" / "lc_metadata.json"
    if not meta_path.is_file():
        return {}
    try:
        raw = json.loads(meta_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}

    diff_map = {1: "Easy", 2: "Medium", 3: "Hard"}
    out: dict[int, dict] = {}
    for item in raw.get("stat_status_pairs", []):
        stat = item.get("stat", {})
        fid = stat.get("frontend_question_id")
        if fid is None:
            continue
        out[int(fid)] = {
            "title": stat.get("question__title", ""),
            "diff": diff_map.get(item.get("difficulty", {}).get("level"), "Unknown"),
        }
    return out


def load_progress_map(repo: Path) -> dict[int, dict]:
    prog_path = repo / "PROGRESS.md"
    if not prog_path.is_file():
        return {}

    out: dict[int, dict] = {}
    current_topic: str | None = None
    in_bonus = False
    skip_sections = {"Summary", "Cold re-derive log", "Weak patterns to drill", "How to use"}

    for line in prog_path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("## "):
            heading = s[3:].strip()
            in_bonus = False
            current_topic = None if heading in skip_sections else heading
            continue
        if s.startswith("**Bonus"):
            in_bonus = True
            continue
        if current_topic and s.startswith("|"):
            parts = [p.strip() for p in s.split("|")]
            if len(parts) >= 8 and parts[1].isdigit():
                lc = int(parts[1])
                title = parts[2]
                diff = parts[7] if parts[7] in {"Easy", "Medium", "Hard"} else ""
                topic = f"{current_topic} (Bonus)" if in_bonus else current_topic
                out[lc] = {"topic": topic, "title": title, "diff": diff, "bonus": in_bonus}
    return out


def scan_repo(repo: Path, include_uncommitted: bool, today_iso: str) -> tuple[list[dict], list[int]]:
    log_out = git(repo, "log", "--reverse", "--date=short", "--format=%H\t%ad\t%s")
    commits: list[tuple[str, str, str]] = []
    for line in log_out.splitlines():
        if line.strip():
            h, d, msg = line.split("\t", 2)
            commits.append((h, d, msg))

    prev_by_path: dict[str, dict[int, dict]] = {}
    first_solved: dict[int, dict] = {}
    lang_first_solved: dict[tuple[int, str], tuple[str, str]] = {}
    latest_sol_change: dict[int, tuple[str, str]] = {}

    for h, d, _msg in commits:
        diff_out = git(
            repo,
            "diff-tree",
            "--no-commit-id",
            "--name-status",
            "-r",
            "--root",
            "-M",
            h,
        )
        ipynb_changes: list[tuple[str, str, str | None]] = []
        for line in diff_out.splitlines():
            parts = line.split("\t")
            status = parts[0]
            if status.startswith("R") and len(parts) >= 3:
                old_path, new_path = parts[1], parts[2]
                if old_path.endswith(".ipynb") or new_path.endswith(".ipynb"):
                    ipynb_changes.append((status, new_path, old_path))
            else:
                path = parts[-1]
                if path.endswith(".ipynb"):
                    ipynb_changes.append((status, path, None))

        for status, path, old_path in ipynb_changes:
            if status.startswith("D"):
                prev_by_path.pop(path, None)
                continue
            if old_path:
                prev_sec_map = prev_by_path.pop(old_path, {})
            else:
                prev_sec_map = prev_by_path.get(path, {})

            try:
                nb_text = git(repo, "show", f"{h}:{path}")
            except subprocess.CalledProcessError:
                continue

            secs = parse_notebook_sections(nb_text, path)
            for lc, info in secs.items():
                if info["sol_count"] <= 0:
                    continue
                prev = prev_sec_map.get(lc)
                lang = info["lang"]
                if lc not in first_solved:
                    first_solved[lc] = {
                        "date": d,
                        "commit": h[:7],
                        "lang": lang,
                    }
                if (lc, lang) not in lang_first_solved:
                    lang_first_solved[(lc, lang)] = (d, h[:7])
                if prev is None or info["sol_count"] != prev["sol_count"] or info["sol_text"] != prev["sol_text"]:
                    latest_sol_change[lc] = (d, h[:7])
            prev_by_path[path] = secs

    # Snapshot HEAD state across all tracked notebooks
    head_state: dict[int, dict] = {}
    head_files = [f for f in git(repo, "ls-files", "*.ipynb").splitlines() if f]
    for path in head_files:
        try:
            nb_text = git(repo, "show", f"HEAD:{path}")
        except subprocess.CalledProcessError:
            continue
        for lc, info in parse_notebook_sections(nb_text, path).items():
            entry = head_state.setdefault(
                lc,
                {"langs_sol": set(), "sol_max": 0, "stubs": 0, "title": "", "topic_guess": ""},
            )
            if info["title"] and not entry["title"]:
                entry["title"] = info["title"]
            if info["topic_guess"] and not entry["topic_guess"]:
                entry["topic_guess"] = info["topic_guess"]
            if info["sol_count"] > 0:
                entry["langs_sol"].add(info["lang"])
                entry["sol_max"] = max(entry["sol_max"], info["sol_count"])
            entry["stubs"] += info["stub_count"]

    # Snapshot working tree state (for uncommitted solves or newly edited notebooks)
    wt_state: dict[int, dict] = {}
    for abs_path in sorted(glob.glob(str(repo / "notebooks" / "*.ipynb"))):
        rel = str(Path(abs_path).relative_to(repo))
        try:
            nb_text = Path(abs_path).read_text(encoding="utf-8")
        except OSError:
            continue
        for lc, info in parse_notebook_sections(nb_text, rel).items():
            entry = wt_state.setdefault(
                lc,
                {"langs_sol": set(), "sol_max": 0, "stubs": 0, "title": "", "topic_guess": ""},
            )
            if info["title"] and not entry["title"]:
                entry["title"] = info["title"]
            if info["topic_guess"] and not entry["topic_guess"]:
                entry["topic_guess"] = info["topic_guess"]
            if info["sol_count"] > 0:
                entry["langs_sol"].add(info["lang"])
                entry["sol_max"] = max(entry["sol_max"], info["sol_count"])
            entry["stubs"] += info["stub_count"]

    meta = load_metadata(repo)
    prog = load_progress_map(repo)

    active_state = wt_state if include_uncommitted else head_state
    all_seen_lcs = sorted(set(first_solved) | set(head_state) | set(active_state))

    problems: list[dict] = []
    excluded_todos: list[int] = []

    for lc in all_seen_lcs:
        cur = active_state.get(lc)
        h_info = head_state.get(lc)
        fs = first_solved.get(lc)

        # Determine whether the problem is currently solved (or was solved in history)
        is_solved_now = bool(cur and cur["langs_sol"])
        is_solved_head = bool(h_info and h_info["langs_sol"])
        if not is_solved_now and not is_solved_head:
            # Skip problems that are only TODO/WIP stubs
            if (cur and cur["stubs"] > 0) or (h_info and h_info["stubs"] > 0):
                excluded_todos.append(lc)
            continue
        if not is_solved_now and not fs:
            continue

        # Metadata enrichment
        m_info = meta.get(lc, {})
        p_info = prog.get(lc, {})
        title = (
            m_info.get("title")
            or p_info.get("title")
            or (cur["title"] if cur else "")
            or (h_info["title"] if h_info else "")
            or f"LeetCode {lc}"
        )
        diff = m_info.get("diff") or p_info.get("diff") or "Unknown"
        if p_info.get("topic"):
            topic = p_info["topic"]
        else:
            guess = (cur["topic_guess"] if cur else "") or (h_info["topic_guess"] if h_info else "") or "Other"
            topic = f"{guess} (Bonus)" if prog else guess

        committed = bool(fs) and (is_solved_head or not include_uncommitted or lc in first_solved)
        if fs:
            solve_date = fs["date"]
            commit_hash = fs["commit"]
        else:
            solve_date = today_iso
            commit_hash = "working tree"

        # Build languages list (ordered by first commit in that language, then working tree)
        lang_set = set()
        if cur:
            lang_set |= cur["langs_sol"]
        if not lang_set and h_info:
            lang_set |= h_info["langs_sol"]
        if not lang_set and fs:
            lang_set.add(fs["lang"])
        langs = sorted(
            lang_set,
            key=lambda l: (lang_first_solved.get((lc, l), (today_iso, ""))[0], l),
        )

        # Notes
        notes: list[str] = []
        sol_count = cur["sol_max"] if cur else (h_info["sol_max"] if h_info else 1)
        if sol_count > 1:
            notes.append(f"{sol_count} approaches")
        if cur and cur["stubs"] > 0:
            notes.append(f"{cur['stubs']} TODO variant{'s' if cur['stubs'] != 1 else ''}")
        if not committed:
            notes.append("Uncommitted")
        else:
            for l in langs:
                ld = lang_first_solved.get((lc, l))
                if ld and ld[0] != solve_date:
                    notes.append(f"{l} added {ld[0]}")
            if not any("added " in n for n in notes):
                latest = latest_sol_change.get(lc)
                if latest and latest[0] != solve_date:
                    notes.append(f"Updated {latest[0]}")

        problems.append(
            {
                "lc": lc,
                "title": title,
                "diff": diff,
                "topic": topic,
                "langs": langs,
                "lang": ", ".join(langs),
                "date": solve_date,
                "commit": commit_hash,
                "note": " · ".join(notes),
                "committed": committed,
            }
        )

    problems.sort(key=lambda p: (p["date"], p["lc"]))
    return problems, sorted(set(excluded_todos))


HTML_TEMPLATE = r"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>LeetCode Activity Heatmap — neetcode-150</title>
  <style>
    :root {
      --bg: #0d1117;
      --surface: #161b22;
      --surface-2: #1f252e;
      --border: #30363d;
      --text: #e6edf3;
      --muted: #8b949e;
      --accent: #39d353;
      --link: #58a6ff;
      --lvl-0: #1b222c;
      --lvl-1: #0e4429;
      --lvl-2: #006d32;
      --lvl-3: #26a641;
      --lvl-4: #39d353;
      --cell-outline: rgba(255, 255, 255, 0.05);
      --uncommitted: #f0b72f;
      --easy: #3fb950;
      --easy-bg: rgba(63, 185, 80, 0.14);
      --medium: #d29922;
      --medium-bg: rgba(210, 153, 34, 0.15);
      --hard: #f85149;
      --hard-bg: rgba(248, 81, 73, 0.15);
      --shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }

    html[data-theme="light"] {
      --bg: #f6f8fa;
      --surface: #ffffff;
      --surface-2: #f0f3f6;
      --border: #d0d7de;
      --text: #1f2328;
      --muted: #656d76;
      --accent: #1a7f37;
      --link: #0969da;
      --lvl-0: #ebedf0;
      --lvl-1: #9be9a8;
      --lvl-2: #40c463;
      --lvl-3: #30a14e;
      --lvl-4: #216e39;
      --cell-outline: rgba(31, 35, 40, 0.06);
      --uncommitted: #bf8700;
      --easy: #1a7f37;
      --easy-bg: rgba(26, 127, 55, 0.1);
      --medium: #9a6700;
      --medium-bg: rgba(154, 103, 0, 0.1);
      --hard: #cf222e;
      --hard-bg: rgba(207, 34, 46, 0.1);
      --shadow: 0 10px 28px rgba(31, 35, 40, 0.16);
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      font-family: ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 28px 20px 56px;
    }

    .container { max-width: 1120px; margin: 0 auto; }

    header {
      display: flex;
      flex-wrap: wrap;
      align-items: flex-end;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 20px;
    }

    h1 { margin: 0; font-size: 1.55rem; letter-spacing: -0.02em; }
    .subtitle { margin: 4px 0 0; color: var(--muted); font-size: 0.9rem; }

    .controls { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }

    button, .toggle-label {
      appearance: none;
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 7px;
      padding: 6px 11px;
      font-size: 0.82rem;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    button:hover, .toggle-label:hover { background: var(--surface-2); }
    button.active { border-color: var(--accent); background: var(--surface-2); font-weight: 600; }
    .toggle-label input { accent-color: var(--uncommitted); margin: 0; cursor: pointer; }

    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
      gap: 12px;
      margin-bottom: 18px;
    }

    .stat-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 16px;
    }

    .stat-label { color: var(--muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; }
    .stat-value { font-size: 1.6rem; font-weight: 700; margin-top: 2px; letter-spacing: -0.02em; }
    .stat-detail { color: var(--muted); font-size: 0.78rem; margin-top: 2px; }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
      margin-bottom: 18px;
    }

    .card-header {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 14px;
    }

    .card-title { margin: 0; font-size: 0.98rem; font-weight: 600; }
    .filter-row { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-bottom: 14px; }
    .filter-pill { padding: 4px 10px; font-size: 0.78rem; border-radius: 999px; }
    .filter-pill.active { border-color: var(--accent); color: var(--text); }

    .heatmap-scroll { overflow-x: auto; padding-bottom: 6px; }
    .heatmap-grid-wrap {
      display: inline-grid;
      grid-template-columns: 34px auto;
      gap: 6px;
      align-items: start;
      min-width: fit-content;
    }

    .months-row { grid-column: 2; position: relative; height: 18px; font-size: 0.75rem; color: var(--muted); }
    .month-label { position: absolute; top: 0; white-space: nowrap; }

    .day-labels {
      display: grid;
      grid-template-rows: repeat(7, var(--cell-size));
      gap: var(--cell-gap);
      font-size: 0.7rem;
      color: var(--muted);
      align-items: center;
      text-align: right;
      padding-right: 4px;
    }

    .weeks-grid {
      display: grid;
      grid-auto-flow: column;
      grid-template-rows: repeat(7, var(--cell-size));
      gap: var(--cell-gap);
    }

    .cell {
      width: var(--cell-size);
      height: var(--cell-size);
      border-radius: 4px;
      background: var(--lvl-0);
      outline: 1px solid var(--cell-outline);
      outline-offset: -1px;
      cursor: pointer;
      transition: transform 0.08s ease, outline-color 0.12s ease;
    }

    .cell.out-of-range { background: transparent; outline: none; cursor: default; pointer-events: none; }
    .cell.lvl-1 { background: var(--lvl-1); }
    .cell.lvl-2 { background: var(--lvl-2); }
    .cell.lvl-3 { background: var(--lvl-3); }
    .cell.lvl-4 { background: var(--lvl-4); }
    .cell.has-uncommitted { outline: 2px dashed var(--uncommitted); outline-offset: -1px; }
    .cell.selected { outline: 2px solid var(--link); outline-offset: 1px; z-index: 2; }
    .cell:not(.out-of-range):hover { transform: scale(1.12); outline: 2px solid var(--text); outline-offset: 0; position: relative; z-index: 3; }

    .heatmap-footer {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-top: 12px;
      font-size: 0.78rem;
      color: var(--muted);
    }

    .legend { display: inline-flex; align-items: center; gap: 5px; }
    .legend-swatch { width: 13px; height: 13px; border-radius: 3px; outline: 1px solid var(--cell-outline); outline-offset: -1px; }
    .legend-swatch.uncommitted { background: var(--lvl-1); outline: 2px dashed var(--uncommitted); outline-offset: -1px; }

    .split-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 18px; }
    @media (max-width: 780px) { .split-grid { grid-template-columns: 1fr; } }

    .bar-list { display: flex; flex-direction: column; gap: 10px; }
    .bar-row { display: grid; grid-template-columns: 155px 1fr 32px; align-items: center; gap: 10px; font-size: 0.84rem; }
    .bar-name { color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .bar-track { height: 9px; background: var(--lvl-0); border-radius: 999px; overflow: hidden; }
    .bar-fill { height: 100%; border-radius: 999px; background: var(--lvl-3); transition: width 0.25s ease; }
    .bar-fill.easy { background: var(--easy); }
    .bar-fill.medium { background: var(--medium); }
    .bar-fill.hard { background: var(--hard); }
    .bar-count { text-align: right; color: var(--muted); font-variant-numeric: tabular-nums; font-size: 0.82rem; }

    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 0.86rem; }
    th, td { padding: 9px 10px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: middle; }
    th { color: var(--muted); font-weight: 600; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; }
    tbody tr:last-child td { border-bottom: none; }
    tbody tr:hover { background: var(--surface-2); }

    .lc-num { font-weight: 700; font-variant-numeric: tabular-nums; white-space: nowrap; }
    .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 0.8rem; color: var(--muted); white-space: nowrap; }

    .badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.73rem; font-weight: 600; white-space: nowrap; }
    .badge-easy { color: var(--easy); background: var(--easy-bg); }
    .badge-medium { color: var(--medium); background: var(--medium-bg); }
    .badge-hard { color: var(--hard); background: var(--hard-bg); }
    .badge-unknown { color: var(--muted); background: var(--surface-2); }
    .badge-wip { color: var(--uncommitted); background: rgba(240, 183, 47, 0.14); margin-left: 6px; }
    .badge-lang { border: 1px solid var(--border); color: var(--muted); background: transparent; font-weight: 500; margin-right: 4px; }
    .note-text { color: var(--muted); font-size: 0.78rem; }

    .tooltip {
      position: fixed;
      pointer-events: none;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 10px 12px;
      box-shadow: var(--shadow);
      max-width: 340px;
      font-size: 0.8rem;
      z-index: 100;
      opacity: 0;
      transform: translateY(4px);
      transition: opacity 0.08s ease;
    }

    .tooltip.visible { opacity: 1; transform: translateY(0); }
    .tooltip-date { font-weight: 700; margin-bottom: 2px; }
    .tooltip-count { color: var(--muted); font-size: 0.76rem; margin-bottom: 6px; }
    .tooltip-list { margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 4px; }
    .tooltip-item { display: flex; align-items: baseline; gap: 6px; line-height: 1.35; }
    .dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; transform: translateY(-1px); }
    .dot.easy { background: var(--easy); }
    .dot.medium { background: var(--medium); }
    .dot.hard { background: var(--hard); }
    .dot.unknown { background: var(--muted); }

    footer { color: var(--muted); font-size: 0.78rem; line-height: 1.6; margin-top: 8px; }
    .empty-row { color: var(--muted); text-align: center; padding: 20px; }
    .clear-btn { font-size: 0.76rem; padding: 3px 9px; border-color: var(--link); color: var(--link); }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>LeetCode Activity Heatmap</h1>
        <p class="subtitle" id="subtitle"></p>
      </div>
      <div class="controls">
        <button id="range-active" class="active" type="button"></button>
        <button id="range-full" type="button"></button>
        <label class="toggle-label" id="uncommitted-wrap">
          <input id="toggle-uncommitted" type="checkbox" checked>
          <span id="uncommitted-label">Include uncommitted</span>
        </label>
        <button id="toggle-theme" type="button" aria-label="Toggle light or dark theme">Light mode</button>
      </div>
    </header>

    <section class="stats-grid" id="stats-grid"></section>

    <section class="card">
      <div class="card-header">
        <h2 class="card-title">Daily solves</h2>
        <div class="filter-row" style="margin-bottom: 0;" id="difficulty-filters"></div>
      </div>
      <div class="filter-row" id="topic-filters"></div>

      <div class="heatmap-scroll">
        <div class="heatmap-grid-wrap" id="heatmap-wrap"></div>
      </div>

      <div class="heatmap-footer">
        <span>Hover any square for details. Click a day to filter the table below.</span>
        <span class="legend">
          <span>Less</span>
          <span class="legend-swatch" style="background: var(--lvl-0);"></span>
          <span class="legend-swatch" style="background: var(--lvl-1);" title="1 problem"></span>
          <span class="legend-swatch" style="background: var(--lvl-2);" title="2 problems"></span>
          <span class="legend-swatch" style="background: var(--lvl-3);" title="3 problems"></span>
          <span class="legend-swatch" style="background: var(--lvl-4);" title="4+ problems"></span>
          <span>More</span>
          <span style="margin-left: 10px; display: inline-flex; align-items: center; gap: 5px;">
            <span class="legend-swatch uncommitted"></span>
            Uncommitted
          </span>
        </span>
      </div>
    </section>

    <section class="split-grid">
      <div class="card" style="margin-bottom: 0;">
        <div class="card-header"><h2 class="card-title">By topic</h2></div>
        <div class="bar-list" id="topic-bars"></div>
      </div>
      <div class="card" style="margin-bottom: 0;">
        <div class="card-header"><h2 class="card-title">By difficulty &amp; month</h2></div>
        <div class="bar-list" id="diff-bars" style="margin-bottom: 16px;"></div>
        <div class="bar-list" id="month-bars"></div>
      </div>
    </section>

    <section class="card" style="margin-top: 18px;">
      <div class="card-header">
        <h2 class="card-title" id="table-title">Solved problems</h2>
        <button id="clear-date" class="clear-btn" type="button" style="display: none;">Clear day filter</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Problem</th>
              <th>Title</th>
              <th>Difficulty</th>
              <th>Topic</th>
              <th>Lang</th>
              <th>First Solved</th>
              <th>Commit</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody id="problem-tbody"></tbody>
        </table>
      </div>
    </section>

    <footer id="footer"></footer>
  </div>

  <div class="tooltip" id="tooltip" role="tooltip"></div>

  <script>
    const DATA = __PAYLOAD_JSON__;
    const PROBLEMS = DATA.problems;
    const EXCLUDED_TODOS = DATA.excludedTodos;

    const state = {
      range: "active",
      includeUncommitted: true,
      diffFilter: "All",
      topicFilter: "All",
      selectedDate: null
    };

    const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    const MONTHS_LONG = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
    const DAYS_LONG = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
    const DAY_MS = 86400000;

    function toISO(ms) {
      const d = new Date(ms);
      return `${d.getUTCFullYear()}-${String(d.getUTCMonth() + 1).padStart(2, "0")}-${String(d.getUTCDate()).padStart(2, "0")}`;
    }

    function parseISO(iso) {
      const [y, m, d] = iso.split("-").map(Number);
      return Date.UTC(y, m - 1, d);
    }

    function formatDisplayDate(iso) {
      const d = new Date(parseISO(iso));
      return `${DAYS_LONG[d.getUTCDay()]}, ${MONTHS[d.getUTCMonth()]} ${d.getUTCDate()}, ${d.getUTCFullYear()}`;
    }

    function monthLabel(ym, longFmt = false) {
      const [y, m] = ym.split("-").map(Number);
      return `${(longFmt ? MONTHS_LONG : MONTHS)[m - 1]} ${y}`;
    }

    function escapeHtml(str) {
      return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function getFilteredProblems() {
      return PROBLEMS.filter(p => {
        if (!state.includeUncommitted && !p.committed) return false;
        if (state.diffFilter !== "All" && p.diff !== state.diffFilter) return false;
        if (state.topicFilter !== "All" && p.topic !== state.topicFilter) return false;
        return true;
      });
    }

    function getBounds() {
      const dates = PROBLEMS.map(p => p.date).sort();
      const firstIso = dates[0] || DATA.generatedAt;
      const lastIso = dates[dates.length - 1] || DATA.generatedAt;
      const firstDate = new Date(parseISO(firstIso));
      const lastDate = new Date(parseISO(lastIso));
      const startYear = firstDate.getUTCFullYear();
      const endYear = lastDate.getUTCFullYear();
      const activeStart = Date.UTC(startYear, firstDate.getUTCMonth(), 1);
      const activeEnd = Date.UTC(endYear, lastDate.getUTCMonth() + 1, 0);
      const fullStart = Date.UTC(startYear, 0, 1);
      const fullEnd = Date.UTC(endYear, 11, 31);
      return { firstIso, lastIso, startYear, endYear, activeStart, activeEnd, fullStart, fullEnd };
    }

    function initChrome() {
      const b = getBounds();
      document.getElementById("subtitle").innerHTML =
        `Derived from <code>neetcode-150</code> git history (${b.firstIso} to ${b.lastIso}) · generated ${escapeHtml(DATA.generatedAt)}`;

      const activeBtn = document.getElementById("range-active");
      const fullBtn = document.getElementById("range-full");
      const aStart = new Date(b.activeStart);
      const aEnd = new Date(b.activeEnd);
      activeBtn.textContent = b.startYear === b.endYear
        ? `${MONTHS[aStart.getUTCMonth()]}–${MONTHS[aEnd.getUTCMonth()]} ${b.endYear}`
        : `${MONTHS[aStart.getUTCMonth()]} ${b.startYear}–${MONTHS[aEnd.getUTCMonth()]} ${b.endYear}`;
      fullBtn.textContent = b.startYear === b.endYear ? `Full ${b.startYear}` : `${b.startYear}–${b.endYear}`;

      const uncommitted = PROBLEMS.filter(p => !p.committed);
      const wrap = document.getElementById("uncommitted-wrap");
      if (uncommitted.length === 0) {
        wrap.style.display = "none";
      } else {
        document.getElementById("uncommitted-label").textContent =
          `Include uncommitted (${uncommitted.map(p => `LC ${p.lc}`).join(", ")})`;
      }

      const todoNote = EXCLUDED_TODOS.length
        ? `Excluded (TODO/WIP stubs only): ${EXCLUDED_TODOS.map(n => `LC ${n}`).join(", ")}.`
        : "No TODO-only stubs excluded.";
      document.getElementById("footer").innerHTML =
        `Dates reflect the first commit containing a working solution (upper bounds for batched commits).<br>${escapeHtml(todoNote)}`;
    }

    function levelForCount(n) {
      if (n <= 0) return 0;
      if (n === 1) return 1;
      if (n === 2) return 2;
      if (n === 3) return 3;
      return 4;
    }

    function computeLongestStreak(sortedDates) {
      if (sortedDates.length === 0) return { len: 0, start: null, end: null };
      let bestLen = 1, bestStart = sortedDates[0], bestEnd = sortedDates[0];
      let curLen = 1, curStart = sortedDates[0];
      for (let i = 1; i < sortedDates.length; i++) {
        if (parseISO(sortedDates[i]) - parseISO(sortedDates[i - 1]) === DAY_MS) {
          curLen++;
        } else {
          curLen = 1;
          curStart = sortedDates[i];
        }
        if (curLen >= bestLen) {
          bestLen = curLen;
          bestStart = curStart;
          bestEnd = sortedDates[i];
        }
      }
      return { len: bestLen, start: bestStart, end: bestEnd };
    }

    function renderFilters() {
      const diffs = ["All", "Easy", "Medium", "Hard"];
      const diffEl = document.getElementById("difficulty-filters");
      diffEl.innerHTML = diffs.map(d =>
        `<button type="button" class="filter-pill ${state.diffFilter === d ? "active" : ""}" data-diff="${d}">${d}</button>`
      ).join("");
      diffEl.querySelectorAll("button").forEach(btn => {
        btn.addEventListener("click", () => {
          state.diffFilter = btn.dataset.diff;
          render();
        });
      });

      const topics = ["All", ...new Set(PROBLEMS.map(p => p.topic))];
      const topicEl = document.getElementById("topic-filters");
      topicEl.innerHTML = topics.map(t =>
        `<button type="button" class="filter-pill ${state.topicFilter === t ? "active" : ""}" data-topic="${escapeHtml(t)}">${escapeHtml(t)}</button>`
      ).join("");
      topicEl.querySelectorAll("button").forEach(btn => {
        btn.addEventListener("click", () => {
          state.topicFilter = btn.dataset.topic;
          render();
        });
      });
    }

    function renderStats(items, byDate) {
      const activeDates = [...byDate.keys()].sort();
      const total = items.length;
      const uncommittedCount = items.filter(p => !p.committed).length;
      const bestDay = activeDates.reduce((best, d) => {
        const count = byDate.get(d).length;
        return !best || count > best.count ? { date: d, count } : best;
      }, null);
      const bestDaysAll = bestDay ? activeDates.filter(d => byDate.get(d).length === bestDay.count) : [];
      const streak = computeLongestStreak(activeDates);

      const pyCount = items.filter(p => p.langs.includes("Python")).length;
      const javaCount = items.filter(p => p.langs.includes("Java")).length;

      document.getElementById("stats-grid").innerHTML = `
        <div class="stat-card">
          <div class="stat-label">Problems Solved</div>
          <div class="stat-value">${total}</div>
          <div class="stat-detail">${uncommittedCount ? `includes ${uncommittedCount} uncommitted` : "all committed"}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Active Days</div>
          <div class="stat-value">${activeDates.length}</div>
          <div class="stat-detail">${activeDates.length ? `${activeDates[0]} to ${activeDates[activeDates.length - 1]}` : "no matching days"}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Best Day</div>
          <div class="stat-value">${bestDay ? bestDay.count : 0}</div>
          <div class="stat-detail">${bestDaysAll.length ? bestDaysAll.map(d => d.slice(5)).join(", ") : "—"}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Longest Streak</div>
          <div class="stat-value">${streak.len}${streak.len === 1 ? " day" : " days"}</div>
          <div class="stat-detail">${streak.start ? `${streak.start.slice(5)} → ${streak.end.slice(5)}` : "—"}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Coverage</div>
          <div class="stat-value">${javaCount}J / ${pyCount}P</div>
          <div class="stat-detail">Java ${javaCount} · Python ${pyCount} (overlap ok)</div>
        </div>
      `;
    }

    function renderHeatmap(byDate) {
      const b = getBounds();
      const wrap = document.getElementById("heatmap-wrap");
      const isActiveRange = state.range === "active";
      const startMs = isActiveRange ? b.activeStart : b.fullStart;
      const endMs = isActiveRange ? b.activeEnd : b.fullEnd;

      const approxWeeks = Math.ceil((endMs - startMs) / (7 * DAY_MS)) + 1;
      const cellSize = approxWeeks <= 34 ? 22 : approxWeeks <= 56 ? 14 : 11;
      const cellGap = approxWeeks <= 34 ? 5 : 4;
      wrap.style.setProperty("--cell-size", `${cellSize}px`);
      wrap.style.setProperty("--cell-gap", `${cellGap}px`);

      const gridStartMs = startMs - new Date(startMs).getUTCDay() * DAY_MS;
      const gridEndMs = endMs + (6 - new Date(endMs).getUTCDay()) * DAY_MS;
      const numWeeks = Math.ceil((Math.round((gridEndMs - gridStartMs) / DAY_MS) + 1) / 7);

      const monthPositions = [];
      let prevKey = "";
      for (let w = 0; w < numWeeks; w++) {
        const ms = gridStartMs + w * 7 * DAY_MS;
        const sampleMs = ms < startMs ? startMs : ms;
        if (sampleMs > endMs) break;
        const d = new Date(sampleMs);
        const key = `${d.getUTCFullYear()}-${d.getUTCMonth()}`;
        if (key !== prevKey && (d.getUTCDate() <= 7 || w === 0)) {
          const text = b.startYear !== b.endYear && d.getUTCMonth() === 0
            ? `${MONTHS[0]} '${String(d.getUTCFullYear()).slice(2)}`
            : MONTHS[d.getUTCMonth()];
          monthPositions.push({ text, week: w });
          prevKey = key;
        }
      }

      const monthHtml = monthPositions.map(({ text, week }) =>
        `<span class="month-label" style="left: ${week * (cellSize + cellGap)}px;">${text}</span>`
      ).join("");
      const dayLabelsHtml = ["", "Mon", "", "Wed", "", "Fri", ""].map(l => `<span>${l}</span>`).join("");

      const cellsHtml = [];
      for (let w = 0; w < numWeeks; w++) {
        for (let dow = 0; dow < 7; dow++) {
          const ms = gridStartMs + (w * 7 + dow) * DAY_MS;
          if (ms < startMs || ms > endMs) {
            cellsHtml.push(`<div class="cell out-of-range"></div>`);
            continue;
          }
          const iso = toISO(ms);
          const list = byDate.get(iso) || [];
          const lvl = levelForCount(list.length);
          const cls = [
            "cell",
            lvl ? `lvl-${lvl}` : "",
            list.some(p => !p.committed) ? "has-uncommitted" : "",
            state.selectedDate === iso ? "selected" : ""
          ].filter(Boolean).join(" ");
          cellsHtml.push(`<div class="${cls}" data-date="${iso}" aria-label="${iso}: ${list.length} solved"></div>`);
        }
      }

      wrap.innerHTML = `
        <div class="months-row" style="width: ${numWeeks * (cellSize + cellGap) - cellGap}px;">${monthHtml}</div>
        <div class="day-labels">${dayLabelsHtml}</div>
        <div class="weeks-grid">${cellsHtml.join("")}</div>
      `;

      const tooltip = document.getElementById("tooltip");
      wrap.querySelectorAll(".cell[data-date]").forEach(cell => {
        const iso = cell.dataset.date;
        cell.addEventListener("mouseenter", e => showTooltip(e, iso, byDate.get(iso) || []));
        cell.addEventListener("mousemove", moveTooltip);
        cell.addEventListener("mouseleave", () => tooltip.classList.remove("visible"));
        cell.addEventListener("click", () => {
          state.selectedDate = state.selectedDate === iso ? null : iso;
          render();
        });
      });
    }

    function showTooltip(event, iso, list) {
      const tooltip = document.getElementById("tooltip");
      const countText = list.length === 0 ? "No problems solved" : `${list.length} ${list.length === 1 ? "problem" : "problems"}`;
      const itemsHtml = list.length === 0 ? "" : `<ul class="tooltip-list">${list.map(p => `
        <li class="tooltip-item">
          <span class="dot ${p.diff.toLowerCase()}"></span>
          <span>
            <strong>LC ${p.lc}</strong> · ${escapeHtml(p.title)}
            <span style="color: var(--muted);">(${escapeHtml(p.lang)}${p.committed ? "" : ", uncommitted"})</span>
          </span>
        </li>
      `).join("")}</ul>`;
      tooltip.innerHTML = `
        <div class="tooltip-date">${formatDisplayDate(iso)}</div>
        <div class="tooltip-count">${countText}</div>
        ${itemsHtml}
      `;
      tooltip.classList.add("visible");
      moveTooltip(event);
    }

    function moveTooltip(event) {
      const tooltip = document.getElementById("tooltip");
      const pad = 14;
      const rect = tooltip.getBoundingClientRect();
      let x = event.clientX + pad;
      let y = event.clientY + pad;
      if (x + rect.width > window.innerWidth - 10) x = event.clientX - rect.width - pad;
      if (y + rect.height > window.innerHeight - 10) y = event.clientY - rect.height - pad;
      tooltip.style.left = `${Math.max(8, x)}px`;
      tooltip.style.top = `${Math.max(8, y)}px`;
    }

    function renderBars(items) {
      const topicCounts = new Map();
      for (const p of items) topicCounts.set(p.topic, (topicCounts.get(p.topic) || 0) + 1);
      const topicEntries = [...topicCounts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
      const maxTopic = Math.max(1, ...topicEntries.map(e => e[1]));
      document.getElementById("topic-bars").innerHTML = topicEntries.length
        ? topicEntries.map(([name, count]) => `
            <div class="bar-row">
              <span class="bar-name" title="${escapeHtml(name)}">${escapeHtml(name)}</span>
              <div class="bar-track"><div class="bar-fill" style="width: ${(count / maxTopic) * 100}%;"></div></div>
              <span class="bar-count">${count}</span>
            </div>
          `).join("")
        : `<div class="note-text">No matching problems.</div>`;

      const diffs = ["Easy", "Medium", "Hard"];
      const diffCounts = diffs.map(d => [d, items.filter(p => p.diff === d).length]);
      const maxDiff = Math.max(1, ...diffCounts.map(e => e[1]));
      document.getElementById("diff-bars").innerHTML = diffCounts.map(([name, count]) => `
        <div class="bar-row">
          <span class="bar-name">${name}</span>
          <div class="bar-track"><div class="bar-fill ${name.toLowerCase()}" style="width: ${(count / maxDiff) * 100}%;"></div></div>
          <span class="bar-count">${count}</span>
        </div>
      `).join("");

      const monthKeys = [...new Set(items.map(p => p.date.slice(0, 7)))].sort();
      const monthCounts = monthKeys.map(k => [monthLabel(k, true), items.filter(p => p.date.startsWith(k)).length]);
      const maxMonth = Math.max(1, ...monthCounts.map(e => e[1]));
      document.getElementById("month-bars").innerHTML = monthCounts.map(([name, count]) => `
        <div class="bar-row">
          <span class="bar-name">${name}</span>
          <div class="bar-track"><div class="bar-fill" style="width: ${(count / maxMonth) * 100}%;"></div></div>
          <span class="bar-count">${count}</span>
        </div>
      `).join("");
    }

    function renderTable(items) {
      const titleEl = document.getElementById("table-title");
      const clearBtn = document.getElementById("clear-date");
      const rows = state.selectedDate ? items.filter(p => p.date === state.selectedDate) : items;

      if (state.selectedDate) {
        titleEl.textContent = `Solved on ${formatDisplayDate(state.selectedDate)} (${rows.length})`;
        clearBtn.style.display = "inline-flex";
      } else {
        titleEl.textContent = `Solved problems (${rows.length})`;
        clearBtn.style.display = "none";
      }

      const tbody = document.getElementById("problem-tbody");
      if (rows.length === 0) {
        tbody.innerHTML = `<tr><td colspan="8" class="empty-row">No solved problems match this filter.</td></tr>`;
        return;
      }

      tbody.innerHTML = rows.map(p => `
        <tr>
          <td class="lc-num">LC ${p.lc}</td>
          <td>${escapeHtml(p.title)}${p.committed ? "" : `<span class="badge badge-wip">Uncommitted</span>`}</td>
          <td><span class="badge badge-${p.diff.toLowerCase()}">${escapeHtml(p.diff)}</span></td>
          <td>${escapeHtml(p.topic)}</td>
          <td>${p.langs.map(l => `<span class="badge badge-lang">${escapeHtml(l)}</span>`).join("")}</td>
          <td class="mono">${p.date}</td>
          <td class="mono">${escapeHtml(p.commit)}</td>
          <td class="note-text">${escapeHtml(p.note)}</td>
        </tr>
      `).join("");
    }

    function render() {
      const items = getFilteredProblems();
      const byDate = new Map();
      for (const p of items) {
        if (!byDate.has(p.date)) byDate.set(p.date, []);
        byDate.get(p.date).push(p);
      }
      renderFilters();
      renderStats(items, byDate);
      renderHeatmap(byDate);
      renderBars(items);
      renderTable(items);
    }

    document.getElementById("range-active").addEventListener("click", () => {
      state.range = "active";
      document.getElementById("range-active").classList.add("active");
      document.getElementById("range-full").classList.remove("active");
      render();
    });

    document.getElementById("range-full").addEventListener("click", () => {
      state.range = "full";
      document.getElementById("range-full").classList.add("active");
      document.getElementById("range-active").classList.remove("active");
      render();
    });

    document.getElementById("toggle-uncommitted").addEventListener("change", e => {
      state.includeUncommitted = e.target.checked;
      render();
    });

    document.getElementById("clear-date").addEventListener("click", () => {
      state.selectedDate = null;
      render();
    });

    document.getElementById("toggle-theme").addEventListener("click", e => {
      const html = document.documentElement;
      const next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
      html.setAttribute("data-theme", next);
      e.target.textContent = next === "dark" ? "Light mode" : "Dark mode";
    });

    initChrome();
    render();
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate analysis/leetcode-heatmap.html from git history and notebooks."
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path.cwd(),
        help="Path to the neetcode-150 git repository (default: cwd).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output HTML path (default: <repo>/analysis/leetcode-heatmap.html).",
    )
    parser.add_argument(
        "--no-uncommitted",
        action="store_true",
        help="Ignore uncommitted working-tree notebook solves.",
    )
    parser.add_argument(
        "--today",
        default=dt.date.today().isoformat(),
        help="Date (YYYY-MM-DD) used for uncommitted solves (default: today).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print extracted summary without writing the HTML file.",
    )
    args = parser.parse_args()

    repo = args.repo.resolve()
    output = args.output.resolve() if args.output else repo / "analysis" / "leetcode-heatmap.html"

    problems, excluded_todos = scan_repo(
        repo=repo,
        include_uncommitted=not args.no_uncommitted,
        today_iso=args.today,
    )

    committed_count = sum(1 for p in problems if p["committed"])
    uncommitted_count = len(problems) - committed_count
    active_days = len({p["date"] for p in problems})
    print(
        f"Found {len(problems)} solved problems "
        f"({committed_count} committed, {uncommitted_count} uncommitted) "
        f"across {active_days} active days."
    )
    if excluded_todos:
        print(f"Excluded TODO-only stubs: {', '.join(f'LC {n}' for n in excluded_todos)}")

    if args.dry_run:
        for p in problems:
            flag = "" if p["committed"] else " [uncommitted]"
            print(f"  {p['date']}  LC {p['lc']:>4d}  [{p['diff']:6s}]  {p['topic']}  ({p['lang']}){flag}")
        return 0

    payload = {
        "generatedAt": args.today,
        "problems": problems,
        "excludedTodos": excluded_todos,
    }
    payload_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__PAYLOAD_JSON__", payload_json)

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

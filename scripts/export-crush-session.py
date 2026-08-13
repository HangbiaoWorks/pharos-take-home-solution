#!/usr/bin/env python3
"""Export a Crush session from the project .crush/crush.db as Markdown.

Usage:
  python3 scripts/export-crush-session.py [session_id_or_prefix] [output.md]

Defaults to the most recently updated session, written to /tmp/exported.md.
Opens the SQLite DB read-only (safe while Crush is running).
"""
import json, os, sqlite3, sys, datetime

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(REPO, ".crush", "crush.db")


def ts(v):
    try:
        v = int(v)
        if v > 1e12:
            v = v / 1000
        return datetime.datetime.fromtimestamp(v).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return str(v)


def fmt_parts(parts_raw):
    try:
        parts = json.loads(parts_raw)
    except Exception:
        return parts_raw
    out = []
    for p in parts:
        t = p.get("type")
        d = p.get("data") or {}
        if t == "text":
            out.append(d.get("text", ""))
        elif t == "reasoning":
            th = (d.get("thinking") or "").strip()
            if th:
                out.append("<details><summary>thinking</summary>\n\n" + th[:800]
                           + ("\u2026" if len(th) > 800 else "") + "\n\n</details>")
        elif t == "tool_call":
            nm = d.get("name")
            inp = d.get("input")
            if isinstance(inp, dict):
                inp = json.dumps(inp, ensure_ascii=False)
            out.append("\n> \U0001f527 `%s`\n>\n> ```\n> %s\n> ```" % (nm, str(inp)[:500]))
        elif t == "tool_result":
            nm = d.get("name", "")
            c = str(d.get("content") or "").strip()
            total = len(c)
            if total > 1200:
                c = c[:1200] + "\n\u2026 (truncated, total %d chars)" % total
            out.append("\n> \U0001f4e6 result of `%s`:\n>\n> ```\n> %s\n> ```" % (nm, c))
        elif t == "finish":
            out.append("\n> \u23f9 finish: " + json.dumps(d, ensure_ascii=False)[:150])
    return "\n\n".join(x for x in out if x)


def main():
    if len(sys.argv) > 3:
        print(__doc__)
        sys.exit(2)
    sid_filter = sys.argv[1] if len(sys.argv) >= 2 else None
    out_path = sys.argv[2] if len(sys.argv) >= 3 else "/tmp/exported.md"

    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    cur = con.cursor()
    if sid_filter:
        cur.execute("SELECT id FROM sessions WHERE id LIKE ? ORDER BY updated_at DESC LIMIT 1",
                    (sid_filter + "%",))
        row = cur.fetchone()
        if not row:
            print("no session matches %r" % sid_filter, file=sys.stderr)
            sys.exit(1)
        sid = row[0]
    else:
        sid = cur.execute("SELECT id FROM sessions ORDER BY updated_at DESC LIMIT 1").fetchone()[0]

    title, todos = cur.execute("SELECT title, todos FROM sessions WHERE id=?", (sid,)).fetchone()
    lines = ["# %s\n\n" % (title or "Untitled"), "Session: `%s`\n" % sid,
             "Exported: %s\n" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
    if todos:
        lines.append("\n## Todos\n")
        for td in json.loads(todos):
            lines.append("- [%s] %s\n" % (td.get("status", ""), td.get("content", "")))

    cur.execute("SELECT created_at, role, parts FROM messages WHERE session_id=? "
                "AND is_summary_message=0 ORDER BY created_at ASC", (sid,))
    for created_at, role, parts in cur.fetchall():
        t = ts(created_at)
        body = fmt_parts(parts)
        if role == "user":
            lines.append("\n---\n\n## \U0001f464 User %s\n\n%s\n" % (t, body))
        elif role == "assistant":
            lines.append("\n---\n\n## \U0001f916 Assistant %s\n\n%s\n" % (t, body))
        else:
            lines.append("\n### \u2699\ufe0f Tool %s\n%s\n" % (t, body))

    with open(out_path, "w") as f:
        f.write("".join(lines))
    print("wrote %s (%d chars) from session %s" % (out_path, sum(len(l) for l in lines), sid))


if __name__ == "__main__":
    main()

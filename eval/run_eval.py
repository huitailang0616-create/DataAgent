#!/usr/bin/env python3
"""NL2SQL execution-accuracy evaluation for DataAgent.

Asks each question through the backend SSE stream (nl2sqlOnly mode),
captures the final executed SQL and its result set, and compares the
result set against the standard SQL executed on a local copy of the
demo data (SQLite). Column names are ignored; row order is ignored;
numeric values compare with tolerance.

Usage: py run_eval.py [label]   e.g. py run_eval.py baseline
Writes results-<label>.json and report-<label>.md next to this script.
"""
import json
import sqlite3
import sys
import time
import urllib.parse
import urllib.request
import uuid
from collections import Counter
from pathlib import Path

BASE = "http://localhost:8065"
AGENT_ID = "1"
HERE = Path(__file__).resolve().parent

# Demo data copied from data-agent-management/src/main/resources/sql/h2/product_data-h2.sql
DEMO_DDL = """
CREATE TABLE users(id INTEGER PRIMARY KEY, username TEXT, email TEXT, created_at TEXT);
CREATE TABLE categories(id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, price REAL, stock INTEGER, created_at TEXT);
CREATE TABLE product_categories(product_id INTEGER, category_id INTEGER);
CREATE TABLE orders(id INTEGER PRIMARY KEY, user_id INTEGER, order_date TEXT, total_amount REAL, status TEXT);
CREATE TABLE order_items(id INTEGER PRIMARY KEY, order_id INTEGER, product_id INTEGER, quantity INTEGER, unit_price REAL);
INSERT INTO users(id,username,email) VALUES (1,'alice','alice@example.com'),(2,'bob','bob@example.com'),(3,'cathy','cathy@example.com'),(4,'daniel','daniel@example.com'),(5,'emily','emily@example.com');
INSERT INTO categories(id,name) VALUES (1,'电子产品'),(2,'服装'),(3,'图书'),(4,'家居用品'),(5,'食品');
INSERT INTO products(id,name,price,stock) VALUES (1,'智能手机',2999.00,100),(2,'T恤衫',89.00,500),(3,'小说',39.00,200),(4,'咖啡机',599.00,50),(5,'牛奶',15.00,300),(6,'笔记本电脑',4999.00,30),(7,'沙发',2599.00,10),(8,'巧克力',25.00,100),(9,'羽绒服',399.00,80),(10,'历史书',69.00,150);
INSERT INTO product_categories VALUES (1,1),(2,2),(3,3),(4,1),(4,4),(5,5),(6,1),(7,4),(8,5),(9,2),(10,3);
INSERT INTO orders(id,user_id,total_amount,status,order_date) VALUES
 (1,1,3088.00,'completed','2025-06-01 10:10:00'),(2,2,39.00,'pending','2025-06-02 09:23:00'),
 (3,3,1204.00,'completed','2025-06-03 13:45:00'),(4,4,65.00,'cancelled','2025-06-04 16:05:00'),
 (5,5,5113.00,'completed','2025-06-05 20:12:00'),(6,1,814.00,'completed','2025-06-05 21:03:00'),
 (7,2,424.00,'pending','2025-06-06 08:10:00'),(8,3,524.00,'completed','2025-06-06 14:48:00'),
 (9,4,399.00,'completed','2025-06-07 10:15:00'),(10,5,129.00,'pending','2025-06-07 18:00:00');
INSERT INTO order_items(order_id,product_id,quantity,unit_price) VALUES
 (1,1,1,2999.00),(1,2,1,89.00),(2,3,1,39.00),(3,4,2,599.00),(3,5,2,3.00),(4,8,2,25.00),
 (4,5,1,15.00),(5,6,1,4999.00),(5,2,1,89.00),(5,5,5,5.00),(5,8,1,25.00),(6,9,2,399.00),
 (6,3,1,16.00),(7,2,2,89.00),(7,3,3,39.00),(8,10,4,69.00),(9,9,1,399.00),(10,8,4,25.00),(10,5,1,29.00);
"""


def expected_rows(conn, q):
    sql = q.get("expected_sql_sqlite") or q["standard_sql"]
    return [list(r) for r in conn.execute(sql).fetchall()]


def ask(question):
    """Run one question via SSE; return (sql_list, last_result_rows, error)."""
    params = {
        "agentId": AGENT_ID,
        "conversationId": "eval-" + uuid.uuid4().hex[:12],
        "query": question,
        "humanFeedback": "false",
        "rejectedPlan": "false",
        "nl2sqlOnly": "true",
    }
    url = BASE + "/api/stream/search?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Accept": "text/event-stream"})
    sqls, last_rows, error = [], None, None
    with urllib.request.urlopen(req, timeout=600) as resp:
        for raw in resp:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            try:
                ev = json.loads(line[5:].strip())
            except Exception:
                continue
            node, ttype, text = ev.get("nodeName"), ev.get("textType"), ev.get("text") or ""
            if ev.get("error"):
                error = text[:500]
            if "NEED_CLARIFICATION" in text:
                error = "NEED_CLARIFICATION: " + text[:300]
            if node == "SqlExecuteNode" and ttype == "SQL" and text.strip():
                sqls.append(text.strip())
            elif node == "SqlExecuteNode" and ttype == "RESULT_SET":
                try:
                    rs = json.loads(text).get("resultSet") or {}
                    if rs.get("errorMsg"):
                        error = str(rs["errorMsg"])[:500]
                    cols = rs.get("column") or []
                    last_rows = [[row.get(c) for c in cols] for row in (rs.get("data") or [])]
                except Exception as e:
                    error = f"result parse: {e}"
    return sqls, last_rows, error


def norm(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return round(float(v), 2)
    s = str(v).strip()
    try:
        return round(float(s), 2)
    except ValueError:
        return s[:19]  # trim timestamps to seconds


def rows_equal(actual, expected):
    """Execution-accuracy match: row order ignored, column names ignored.
    Extra columns in the actual result (e.g. an id column the agent added)
    are tolerated: pass if some column subset of actual, same width as
    expected, matches expected as a multiset of rows."""
    if actual is None or expected is None:
        return False
    if len(actual) != len(expected):
        return False
    if not expected:
        return len(actual) == 0
    width_e = len(expected[0])
    width_a = len(actual[0]) if actual else 0
    if width_a < width_e:
        return False
    nb = Counter(tuple(norm(v) for v in row) for row in expected)
    from itertools import combinations
    for cols in combinations(range(width_a), width_e):
        na = Counter(tuple(norm(row[c]) for c in cols) for row in actual)
        if na == nb:
            return True
    return False


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    only = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
    questions = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    if only:
        questions = [q for q in questions if q["id"] in only]
    conn = sqlite3.connect(":memory:")
    conn.executescript(DEMO_DDL)

    results = []
    for q in questions:
        t0 = time.time()
        exp = expected_rows(conn, q)
        try:
            sqls, rows, error = ask(q["question"])
        except Exception as e:
            sqls, rows, error = [], None, f"request failed: {e}"
        ok = rows_equal(rows, exp)
        results.append({
            "id": q["id"], "tier": q["tier"], "question": q["question"],
            "standard_sql": q["standard_sql"], "agent_sql": sqls[-1] if sqls else None,
            "agent_sql_count": len(sqls), "expected": exp, "actual": rows,
            "pass": ok, "error": error, "seconds": round(time.time() - t0, 1),
        })
        print(f"Q{q['id']:02d} [{q['tier']}] {'PASS' if ok else 'FAIL'} "
              f"({results[-1]['seconds']}s) {q['question']}", flush=True)

    (HERE / f"results-{label}.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    tiers = ["simple", "medium", "complex"]
    lines = [f"# NL2SQL 评测报告 - {label}", "",
             f"执行准确率（结果集一致判定）: **{sum(r['pass'] for r in results)}/{len(results)}"
             f" = {sum(r['pass'] for r in results) / len(results) * 100:.1f}%**", ""]
    for tier in tiers:
        sub = [r for r in results if r["tier"] == tier]
        if sub:
            lines.append(f"- {tier}: {sum(r['pass'] for r in sub)}/{len(sub)}"
                         f" = {sum(r['pass'] for r in sub) / len(sub) * 100:.1f}%")
    lines += ["", "## 逐题结果", ""]
    for r in results:
        lines.append(f"### Q{r['id']} [{r['tier']}] {'PASS' if r['pass'] else 'FAIL'} - {r['question']}")
        lines.append(f"- 标准SQL: `{r['standard_sql']}`")
        lines.append(f"- Agent SQL: `{r['agent_sql']}`")
        lines.append(f"- 期望结果: {r['expected']}")
        lines.append(f"- 实际结果: {r['actual']}")
        if r["error"]:
            lines.append(f"- 错误: {r['error']}")
        lines.append("")
    (HERE / f"report-{label}.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"\nDone: {sum(r['pass'] for r in results)}/{len(results)} passed. "
          f"Report: report-{label}.md")


if __name__ == "__main__":
    main()

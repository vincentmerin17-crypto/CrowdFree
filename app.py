
from flask import Flask, render_template, request, jsonify
from database import init_db, get_db
from prediction import estimate_wait, recommend_counter

app = Flask(__name__)

# Initialize database
init_db()


# HOME DASHBOARD
@app.route("/")
def home():
    return render_template("index.html")


# QUEUE MONITOR PAGE
@app.route("/monitor")
def monitor():
    return render_template("monitor.html")


# ANALYTICS PAGE
@app.route("/analytics")
def analytics():
    return render_template("analytics.html")


# GET ALL QUEUES
@app.get("/api/queues")
def queues():
    db = get_db()

    rows = db.execute(
        "SELECT * FROM counters ORDER BY name"
    ).fetchall()

    result = []

    for r in rows:
        waiting = db.execute(
            "SELECT COUNT(*) FROM tokens WHERE counter_id=? AND status='waiting'",
            (r["id"],)
        ).fetchone()[0]

        result.append({
            "id": r["id"],
            "name": r["name"],
            "rate": r["rate"],
            "open": bool(r["is_open"]),
            "waiting": waiting,
            "wait": estimate_wait(waiting, r["rate"])
        })

    db.close()
    return jsonify(result)


# JOIN QUEUE
@app.post("/api/join")
def join():
    data = request.get_json() or {}

    db = get_db()

    counter = db.execute(
        "SELECT * FROM counters WHERE id=? AND is_open=1",
        (data.get("counter_id"),)
    ).fetchone()

    if not counter:
        db.close()
        return jsonify({"error": "Counter is closed."}), 400

    cur = db.execute(
        "INSERT INTO tokens(counter_id, status) VALUES (?, 'waiting')",
        (counter["id"],)
    )

    db.commit()
    token = cur.lastrowid

    db.close()

    return jsonify({"token": token})


# SERVE NEXT TOKEN
@app.post("/api/serve")
def serve():
    data = request.get_json() or {}

    db = get_db()

    row = db.execute(
        """SELECT id FROM tokens
        WHERE counter_id=? AND status='waiting'
        ORDER BY id LIMIT 1""",
        (data.get("counter_id"),)
    ).fetchone()

    if row:
        db.execute(
            "UPDATE tokens SET status='served' WHERE id=?",
            (row["id"],)
        )
        db.commit()

    db.close()

    return jsonify({"served": bool(row)})


# OPEN OR CLOSE COUNTER
@app.post("/api/toggle")
def toggle():
    data = request.get_json() or {}

    db = get_db()

    db.execute(
        "UPDATE counters SET is_open=1-is_open WHERE id=?",
        (data.get("counter_id"),)
    )

    db.commit()
    db.close()

    return jsonify({"ok": True})


# SMART COUNTER RECOMMENDATION
@app.get("/api/recommend")
def recommend():
    db = get_db()

    rows = db.execute(
        "SELECT * FROM counters WHERE is_open=1"
    ).fetchall()

    choices = []

    for r in rows:
        waiting = db.execute(
            """SELECT COUNT(*) FROM tokens
            WHERE counter_id=? AND status='waiting'""",
            (r["id"],)
        ).fetchone()[0]

        choices.append({
            "id": r["id"],
            "name": r["name"],
            "waiting": waiting,
            "rate": r["rate"]
        })

    db.close()

    return jsonify(recommend_counter(choices))


# ANALYTICS DATA
@app.get("/api/analytics")
def get_analytics():
    db = get_db()

    total = db.execute(
        "SELECT COUNT(*) FROM tokens"
    ).fetchone()[0]

    waiting = db.execute(
        "SELECT COUNT(*) FROM tokens WHERE status='waiting'"
    ).fetchone()[0]

    served = db.execute(
        "SELECT COUNT(*) FROM tokens WHERE status='served'"
    ).fetchone()[0]

    counters = db.execute("""
        SELECT
            c.name,
            COUNT(CASE WHEN t.status='waiting' THEN 1 END) AS waiting,
            COUNT(CASE WHEN t.status='served' THEN 1 END) AS served
        FROM counters c
        LEFT JOIN tokens t ON c.id=t.counter_id
        GROUP BY c.id
        ORDER BY c.name
    """).fetchall()

    result = {
        "total": total,
        "waiting": waiting,
        "served": served,
        "counters": [dict(c) for c in counters]
    }

    db.close()

    return jsonify(result)


# RUN APPLICATION
if __name__ == "__main__":
    app.run(debug=True)

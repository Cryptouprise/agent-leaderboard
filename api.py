#!/usr/bin/env python3
"""
Agent Leaderboard API
Gamification system for tracking agent performance.
Run: python api.py (default port 5007)
"""

import json
import os
import time
from datetime import datetime, timedelta
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
SCORES_FILE = os.path.join(DATA_DIR, "scores.json")
AGENTS_FILE = os.path.join(DATA_DIR, "agents.json")

# --- Scoring Rules ---
SCORE_RULES = {
    "task_complete": 10,
    "task_complete_with_errors": 5,
    "mistake": -3,
    "proactive": 15,
    "organized": 5,
}

# --- Default Agent Profiles ---
DEFAULT_AGENTS = {
    "jarvis": {
        "name": "Jarvis",
        "emoji": "\U0001f916",
        "role": "AI Co-Founder / CLI Agent",
        "color": "#3b82f6",
    },
    "grace": {
        "name": "Grace",
        "emoji": "\U0001f451",
        "role": "Chief of Staff / VPS Agent",
        "color": "#a855f7",
    },
    "rex": {
        "name": "Rex",
        "emoji": "\U0001f3af",
        "role": "Conversion Intelligence Agent",
        "color": "#ef4444",
    },
    "marketing": {
        "name": "Lady Jarvis",
        "emoji": "\U0001f484",
        "role": "Marketing CMO Agent",
        "color": "#ec4899",
    },
}


def ensure_data():
    """Initialize data files if they don't exist."""
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(SCORES_FILE):
        with open(SCORES_FILE, "w") as f:
            json.dump({"events": []}, f)
    if not os.path.exists(AGENTS_FILE):
        with open(AGENTS_FILE, "w") as f:
            json.dump(DEFAULT_AGENTS, f, indent=2)


def load_scores():
    ensure_data()
    with open(SCORES_FILE, "r") as f:
        return json.load(f)


def save_scores(data):
    ensure_data()
    with open(SCORES_FILE, "w") as f:
        json.dump(data, f, indent=2)


def load_agents():
    ensure_data()
    with open(AGENTS_FILE, "r") as f:
        return json.load(f)


def save_agents(data):
    ensure_data()
    with open(AGENTS_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_today_str():
    return datetime.utcnow().strftime("%Y-%m-%d")


def get_week_start_str():
    today = datetime.utcnow()
    start = today - timedelta(days=today.weekday())
    return start.strftime("%Y-%m-%d")


def compute_leaderboard(events, since=None):
    """Compute leaderboard from events, optionally filtered by date."""
    board = {}
    agents = load_agents()

    # Initialize all known agents at 0
    for agent_id in agents:
        board[agent_id] = {
            "agent_id": agent_id,
            "name": agents[agent_id]["name"],
            "emoji": agents[agent_id]["emoji"],
            "role": agents[agent_id].get("role", ""),
            "color": agents[agent_id].get("color", "#666"),
            "total_points": 0,
            "tasks_completed": 0,
            "mistakes": 0,
            "proactive_actions": 0,
            "organized_actions": 0,
            "streak": 0,
            "trophy": False,
        }

    for ev in events:
        if since and ev.get("date", "") < since:
            continue
        aid = ev["agent_id"]
        if aid not in board:
            board[aid] = {
                "agent_id": aid,
                "name": aid.capitalize(),
                "emoji": "\U0001f916",
                "role": "Unknown Agent",
                "color": "#666",
                "total_points": 0,
                "tasks_completed": 0,
                "mistakes": 0,
                "proactive_actions": 0,
                "organized_actions": 0,
                "streak": 0,
                "trophy": False,
            }
        pts = ev.get("points", 0)
        board[aid]["total_points"] += pts
        etype = ev.get("event_type", "")
        if etype in ("task_complete", "task_complete_with_errors"):
            board[aid]["tasks_completed"] += 1
        elif etype == "mistake":
            board[aid]["mistakes"] += 1
        elif etype == "proactive":
            board[aid]["proactive_actions"] += 1
        elif etype == "organized":
            board[aid]["organized_actions"] += 1

    # Compute streaks (consecutive days with positive score)
    for aid in board:
        agent_events = [e for e in events if e["agent_id"] == aid]
        if agent_events:
            dates_with_positive = set()
            daily_totals = {}
            for e in agent_events:
                d = e.get("date", "")[:10]
                daily_totals[d] = daily_totals.get(d, 0) + e.get("points", 0)
            for d, total in daily_totals.items():
                if total > 0:
                    dates_with_positive.add(d)
            # Count consecutive days ending today
            streak = 0
            check_date = datetime.utcnow().date()
            while check_date.strftime("%Y-%m-%d") in dates_with_positive:
                streak += 1
                check_date -= timedelta(days=1)
            board[aid]["streak"] = streak

    # Sort by total points descending
    ranked = sorted(board.values(), key=lambda x: x["total_points"], reverse=True)

    # Award trophy to daily winner
    if ranked and ranked[0]["total_points"] > 0:
        ranked[0]["trophy"] = True

    # Add rank
    for i, entry in enumerate(ranked):
        entry["rank"] = i + 1

    return ranked


def build_standup(events):
    """Build daily standup summary for each agent."""
    today = get_today_str()
    agents = load_agents()
    standup = {}

    for agent_id in agents:
        today_events = [
            e for e in events
            if e["agent_id"] == agent_id and e.get("date", "")[:10] == today
        ]
        if not today_events:
            standup[agent_id] = {
                "name": agents[agent_id]["name"],
                "emoji": agents[agent_id]["emoji"],
                "summary": "No activity today yet.",
                "events": [],
                "points_today": 0,
            }
        else:
            pts = sum(e.get("points", 0) for e in today_events)
            tasks = [e["description"] for e in today_events if e["event_type"] in ("task_complete", "task_complete_with_errors")]
            proactive = [e["description"] for e in today_events if e["event_type"] == "proactive"]
            mistakes = [e["description"] for e in today_events if e["event_type"] == "mistake"]

            parts = []
            if tasks:
                parts.append(f"Completed {len(tasks)} task(s)")
            if proactive:
                parts.append(f"{len(proactive)} proactive action(s)")
            if mistakes:
                parts.append(f"{len(mistakes)} mistake(s)")
            summary = ". ".join(parts) + "." if parts else "Active today."

            standup[agent_id] = {
                "name": agents[agent_id]["name"],
                "emoji": agents[agent_id]["emoji"],
                "summary": summary,
                "events": [
                    {"type": e["event_type"], "description": e["description"], "points": e.get("points", 0)}
                    for e in today_events
                ],
                "points_today": pts,
            }

    return standup


# ==================== ROUTES ====================


@app.route("/api/leaderboard", methods=["GET"])
def leaderboard():
    """Full all-time leaderboard."""
    data = load_scores()
    ranked = compute_leaderboard(data["events"])
    return jsonify({"leaderboard": ranked, "total_events": len(data["events"])})


@app.route("/api/leaderboard/daily", methods=["GET"])
def leaderboard_daily():
    """Today's leaderboard."""
    data = load_scores()
    today = get_today_str()
    ranked = compute_leaderboard(data["events"], since=today)
    return jsonify({"leaderboard": ranked, "date": today})


@app.route("/api/leaderboard/weekly", methods=["GET"])
def leaderboard_weekly():
    """This week's leaderboard."""
    data = load_scores()
    week_start = get_week_start_str()
    ranked = compute_leaderboard(data["events"], since=week_start)
    return jsonify({"leaderboard": ranked, "week_start": week_start})


@app.route("/api/score", methods=["POST"])
def record_score():
    """Record a score event."""
    body = request.get_json(force=True)
    agent_id = body.get("agent_id", "").lower().strip()
    event_type = body.get("event_type", "").lower().strip()
    description = body.get("description", "")

    if not agent_id:
        return jsonify({"error": "agent_id required"}), 400
    if event_type not in SCORE_RULES:
        return jsonify({
            "error": f"Invalid event_type. Must be one of: {list(SCORE_RULES.keys())}"
        }), 400

    # Allow custom points override, otherwise use rules
    points = body.get("points", SCORE_RULES[event_type])

    event = {
        "agent_id": agent_id,
        "event_type": event_type,
        "description": description,
        "points": points,
        "date": datetime.utcnow().isoformat() + "Z",
        "timestamp": time.time(),
    }

    data = load_scores()
    data["events"].append(event)
    save_scores(data)

    # Register agent if unknown
    agents = load_agents()
    if agent_id not in agents:
        agents[agent_id] = {
            "name": agent_id.capitalize(),
            "emoji": "\U0001f916",
            "role": "Agent",
            "color": "#666",
        }
        save_agents(agents)

    return jsonify({"ok": True, "event": event, "points_awarded": points})


@app.route("/api/activity", methods=["GET"])
def activity_feed():
    """Recent activity feed."""
    limit = request.args.get("limit", 20, type=int)
    data = load_scores()
    agents = load_agents()
    events = data["events"][-limit:]
    events.reverse()  # Newest first

    enriched = []
    for ev in events:
        aid = ev["agent_id"]
        agent_info = agents.get(aid, {"name": aid, "emoji": "\U0001f916", "color": "#666"})
        enriched.append({
            **ev,
            "agent_name": agent_info["name"],
            "agent_emoji": agent_info["emoji"],
            "agent_color": agent_info.get("color", "#666"),
        })

    return jsonify({"activity": enriched, "count": len(enriched)})


@app.route("/api/agents", methods=["GET"])
def agent_profiles():
    """Agent profiles with all-time stats."""
    agents = load_agents()
    data = load_scores()
    ranked = compute_leaderboard(data["events"])
    rank_map = {r["agent_id"]: r for r in ranked}

    profiles = []
    for aid, info in agents.items():
        stats = rank_map.get(aid, {})
        profiles.append({
            "agent_id": aid,
            **info,
            "total_points": stats.get("total_points", 0),
            "tasks_completed": stats.get("tasks_completed", 0),
            "mistakes": stats.get("mistakes", 0),
            "proactive_actions": stats.get("proactive_actions", 0),
            "organized_actions": stats.get("organized_actions", 0),
            "streak": stats.get("streak", 0),
            "rank": stats.get("rank", 99),
            "trophy": stats.get("trophy", False),
        })

    profiles.sort(key=lambda x: x["rank"])
    return jsonify({"agents": profiles})


@app.route("/api/standup", methods=["GET"])
def daily_standup():
    """Daily standup summary for all agents."""
    data = load_scores()
    standup = build_standup(data["events"])
    return jsonify({"standup": standup, "date": get_today_str()})


@app.route("/api/stats", methods=["GET"])
def global_stats():
    """Global stats."""
    data = load_scores()
    events = data["events"]
    today = get_today_str()
    today_events = [e for e in events if e.get("date", "")[:10] == today]

    return jsonify({
        "total_events": len(events),
        "events_today": len(today_events),
        "points_today": sum(e.get("points", 0) for e in today_events),
        "points_alltime": sum(e.get("points", 0) for e in events),
        "agents_active": len(set(e["agent_id"] for e in events)),
    })


@app.route("/api/kanban", methods=["GET"])
def kanban_board():
    """Kanban board data — reads from kanban.json or projects-kanban."""
    kanban_file = os.path.join(DATA_DIR, "kanban.json")
    if os.path.exists(kanban_file):
        with open(kanban_file) as f:
            return jsonify(json.load(f))
    # Return empty structure
    return jsonify({
        "columns": {"backlog": [], "in_progress": [], "blocked": [], "done": []},
        "focus": "No focus set. Update via API or agents."
    })


@app.route("/api/kanban", methods=["POST"])
def update_kanban():
    """Update kanban board. Agents can add/move tasks."""
    kanban_file = os.path.join(DATA_DIR, "kanban.json")
    body = request.json
    action = body.get("action", "add")

    if os.path.exists(kanban_file):
        with open(kanban_file) as f:
            kanban = json.load(f)
    else:
        kanban = {"columns": {"backlog": [], "in_progress": [], "blocked": [], "done": []}, "focus": ""}

    if action == "add":
        col = body.get("column", "backlog")
        task = {
            "title": body.get("title", "Untitled"),
            "assigned_to": body.get("assigned_to", ""),
            "priority": body.get("priority", "medium"),
            "created": datetime.utcnow().isoformat() + "Z",
        }
        kanban["columns"].setdefault(col, []).append(task)
    elif action == "focus":
        kanban["focus"] = body.get("focus", "")
    elif action == "move":
        title = body.get("title", "")
        to_col = body.get("to", "done")
        for col in kanban["columns"]:
            kanban["columns"][col] = [t for t in kanban["columns"][col] if t.get("title") != title]
        kanban["columns"].setdefault(to_col, []).append({"title": title, "assigned_to": body.get("assigned_to", ""), "priority": body.get("priority", "medium"), "created": datetime.utcnow().isoformat() + "Z"})

    with open(kanban_file, "w") as f:
        json.dump(kanban, f, indent=2)
    return jsonify({"ok": True})


@app.route("/api/comms", methods=["GET"])
def comms_feed():
    """Inter-agent communication feed."""
    comms_file = os.path.join(DATA_DIR, "comms.json")
    if os.path.exists(comms_file):
        with open(comms_file) as f:
            data = json.load(f)
    else:
        data = {"messages": []}
    limit = request.args.get("limit", 30, type=int)
    msgs = data["messages"][-limit:]
    msgs.reverse()
    return jsonify({"messages": msgs, "count": len(msgs)})


@app.route("/api/comms", methods=["POST"])
def post_comms():
    """Post an inter-agent message."""
    comms_file = os.path.join(DATA_DIR, "comms.json")
    body = request.json

    if os.path.exists(comms_file):
        with open(comms_file) as f:
            data = json.load(f)
    else:
        data = {"messages": []}

    agents = load_agents()
    from_agent = agents.get(body.get("from", ""), {})
    to_agent = agents.get(body.get("to", ""), {})

    msg = {
        "from": body.get("from", "unknown"),
        "from_name": from_agent.get("name", body.get("from", "Unknown")),
        "to": body.get("to", ""),
        "to_name": to_agent.get("name", body.get("to", "")),
        "type": body.get("type", "message"),
        "message": body.get("message", ""),
        "date": datetime.utcnow().isoformat() + "Z",
    }
    data["messages"].append(msg)

    # Keep last 200 messages
    if len(data["messages"]) > 200:
        data["messages"] = data["messages"][-200:]

    with open(comms_file, "w") as f:
        json.dump(data, f, indent=2)
    return jsonify({"ok": True, "message": msg})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "agent-leaderboard", "version": "1.1.0"})


if __name__ == "__main__":
    ensure_data()
    print("Agent Leaderboard API v1.1 starting on port 5007...")
    print("Endpoints:")
    print("  GET  /api/leaderboard[/daily|/weekly]")
    print("  POST /api/score")
    print("  GET  /api/activity")
    print("  GET  /api/agents")
    print("  GET  /api/standup")
    print("  GET  /api/stats")
    print("  GET/POST /api/kanban")
    print("  GET/POST /api/comms")
    print("  GET  /health")
    app.run(host="0.0.0.0", port=5007, debug=False)

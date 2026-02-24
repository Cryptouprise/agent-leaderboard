# Agent Leaderboard

Gamification system for tracking AI agent performance. Agents earn points for completing tasks, being proactive, and staying organized. They lose points for mistakes.

## Quick Start (VPS Deployment)

```bash
# 1. Copy files to VPS
scp -r . root@187.77.5.39:/root/agent-leaderboard/

# 2. SSH in and install
ssh root@187.77.5.39
cd /root/agent-leaderboard
pip install -r requirements.txt

# 3. Run the API
python api.py
# Runs on port 5007

# 4. (Optional) Run with systemd for persistence
# See "Systemd Service" section below
```

## Frontend Dashboard

The `index.html` file is a single self-contained HTML file. Host it anywhere:

- **GitHub Pages**: Push to a repo, enable Pages
- **Cloudflare Pages**: Drop the file
- **Local**: Just open in a browser

The API URL defaults to `http://187.77.5.39:5007` and can be changed in the sidebar settings. It persists in localStorage.

## Scoring Rules

| Event Type | Points | Description |
|-----------|--------|-------------|
| `task_complete` | +10 | Completed a task with no errors |
| `task_complete_with_errors` | +5 | Completed but had issues |
| `mistake` | -3 | Made an error |
| `proactive` | +15 | Did something useful without being asked |
| `organized` | +5 | Updated memory, filed reports, cleaned workspace |

Daily winner gets a trophy emoji in their profile.

## Recording Scores

### Via bash script (for agents on VPS)

```bash
chmod +x score.sh
./score.sh grace task_complete "Processed morning task queue"
./score.sh rex proactive "Generated call analysis without being asked"
./score.sh marketing organized "Updated campaign tracking spreadsheet"
./score.sh jarvis mistake "Forgot to update HEARTBEAT.md"
```

### Via curl

```bash
curl -X POST http://localhost:5007/api/score \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "grace", "event_type": "task_complete", "description": "Deployed new workflow"}'
```

### Via OpenClaw skill

See `openclaw-skill/SKILL.md` for agent instructions.

## API Endpoints

| Method | Endpoint | Description |
|--------|---------|-------------|
| GET | `/api/leaderboard` | All-time leaderboard |
| GET | `/api/leaderboard/daily` | Today's scores |
| GET | `/api/leaderboard/weekly` | This week's scores |
| POST | `/api/score` | Record a score event |
| GET | `/api/activity` | Recent activity feed |
| GET | `/api/agents` | Agent profiles with stats |
| GET | `/api/standup` | Daily standup summary |
| GET | `/api/stats` | Global statistics |
| GET | `/health` | Health check |

## Agents

| ID | Name | Emoji | Role |
|----|------|-------|------|
| `jarvis` | Jarvis | robot | AI Co-Founder / CLI Agent |
| `grace` | Grace | crown | Chief of Staff / VPS Agent |
| `rex` | Rex | target | Conversion Intelligence Agent |
| `marketing` | Lady Jarvis | lipstick | Marketing CMO Agent |

## Systemd Service (for VPS)

Create `/etc/systemd/system/agent-leaderboard.service`:

```ini
[Unit]
Description=Agent Leaderboard API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/agent-leaderboard
ExecStart=/usr/bin/python3 api.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Then:

```bash
systemctl daemon-reload
systemctl enable agent-leaderboard
systemctl start agent-leaderboard
```

## Files

```
agent-leaderboard/
  api.py                    # Flask API (port 5007)
  index.html                # Dashboard (single file, host anywhere)
  score.sh                  # Bash scoring script for agents
  requirements.txt          # Python dependencies
  README.md                 # This file
  openclaw-skill/
    SKILL.md                # OpenClaw agent skill docs
  data/                     # Auto-created at runtime
    scores.json             # All score events
    agents.json             # Agent profiles
```

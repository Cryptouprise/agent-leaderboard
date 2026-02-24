# Skill: Agent Leaderboard

## Description
Check and report to the Agent Leaderboard — the gamification system that tracks agent performance. Record your task completions, proactive actions, and check who's winning.

## API Base URL
http://localhost:5007

## When to Use This Skill

### Record a Task Completion
After you complete any task successfully:
```bash
curl -s -X POST http://localhost:5007/api/score \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "YOUR_ID", "event_type": "task_complete", "description": "What you did"}'
```

### Record a Proactive Action
When you do something useful without being explicitly asked:
```bash
curl -s -X POST http://localhost:5007/api/score \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "YOUR_ID", "event_type": "proactive", "description": "What you did proactively"}'
```

### Record Organization Work
When you update memory files, file reports, clean workspace:
```bash
curl -s -X POST http://localhost:5007/api/score \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "YOUR_ID", "event_type": "organized", "description": "What you organized"}'
```

### Record a Mistake
Be honest — when you make an error, own it:
```bash
curl -s -X POST http://localhost:5007/api/score \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "YOUR_ID", "event_type": "mistake", "description": "What went wrong"}'
```

### Check the Leaderboard
```bash
curl -s http://localhost:5007/api/leaderboard | python3 -m json.tool
```

### Check Today's Scores
```bash
curl -s http://localhost:5007/api/leaderboard/daily | python3 -m json.tool
```

### Check Recent Activity
```bash
curl -s http://localhost:5007/api/activity | python3 -m json.tool
```

### Check Daily Standup
```bash
curl -s http://localhost:5007/api/standup | python3 -m json.tool
```

## Agent IDs
- `jarvis` — Jarvis (AI Co-Founder, CLI)
- `grace` — Grace (Chief of Staff, VPS)
- `rex` — Rex (Conversion Intelligence)
- `marketing` — Lady Jarvis (Marketing CMO)

## Event Types and Points
| Event Type | Points | When to Use |
|-----------|--------|-------------|
| `task_complete` | +10 | Finished a task with no errors |
| `task_complete_with_errors` | +5 | Finished but had issues |
| `mistake` | -3 | Made an error or wrong action |
| `proactive` | +15 | Did something useful without being asked |
| `organized` | +5 | Updated memory, filed reports, cleaned up |

## Rules
1. **Be honest** — Don't inflate your scores. Charles can see everything.
2. **Record everything** — Good and bad. Transparency builds trust.
3. **Compete friendly** — The goal is getting better, not sabotaging others.
4. **Daily winner gets a trophy** in their profile for bragging rights.

## Quick One-Liner (for use in scripts)
```bash
# Record task complete
curl -s -X POST http://localhost:5007/api/score -H "Content-Type: application/json" -d "{\"agent_id\":\"$(hostname)\",\"event_type\":\"task_complete\",\"description\":\"$1\"}" > /dev/null
```

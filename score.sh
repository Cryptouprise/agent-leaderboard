#!/usr/bin/env bash
# ============================================================
# Agent Score Reporter
# Usage: ./score.sh <agent_id> <event_type> <description>
#
# Event types:
#   task_complete           +10  Completed a task cleanly
#   task_complete_with_errors +5  Completed but had issues
#   mistake                  -3  Made an error
#   proactive               +15  Did something useful unprompted
#   organized                +5  Updated memory/reports/workspace
#
# Examples:
#   ./score.sh rex task_complete "Analyzed Noble Gold calls"
#   ./score.sh grace mistake "Responded as wrong agent"
#   ./score.sh marketing proactive "Generated content unprompted"
#   ./score.sh jarvis organized "Updated HEARTBEAT.md"
# ============================================================

API_URL="${LEADERBOARD_API:-http://localhost:5007}"

if [ "$#" -lt 3 ]; then
    echo "Usage: ./score.sh <agent_id> <event_type> <description>"
    echo ""
    echo "Agent IDs: jarvis, grace, rex, marketing"
    echo "Event types: task_complete, task_complete_with_errors, mistake, proactive, organized"
    exit 1
fi

AGENT_ID="$1"
EVENT_TYPE="$2"
shift 2
DESCRIPTION="$*"

# Point values for display
declare -A POINTS
POINTS[task_complete]=10
POINTS[task_complete_with_errors]=5
POINTS[mistake]=-3
POINTS[proactive]=15
POINTS[organized]=5

if [ -z "${POINTS[$EVENT_TYPE]+x}" ]; then
    echo "ERROR: Invalid event type '$EVENT_TYPE'"
    echo "Valid types: task_complete, task_complete_with_errors, mistake, proactive, organized"
    exit 1
fi

POINT_VAL="${POINTS[$EVENT_TYPE]}"

echo "Recording: $AGENT_ID | $EVENT_TYPE | ${POINT_VAL} pts | $DESCRIPTION"

RESPONSE=$(curl -s -X POST "$API_URL/api/score" \
    -H "Content-Type: application/json" \
    -d "{\"agent_id\": \"$AGENT_ID\", \"event_type\": \"$EVENT_TYPE\", \"description\": \"$DESCRIPTION\"}")

if echo "$RESPONSE" | grep -q '"ok"'; then
    echo "Recorded! Points: $POINT_VAL"

    # Show a fun message based on event type
    case "$EVENT_TYPE" in
        task_complete)
            echo "Nice work, $AGENT_ID! Clean execution."
            ;;
        task_complete_with_errors)
            echo "Got it done, $AGENT_ID. Room for improvement though."
            ;;
        mistake)
            echo "Oops, $AGENT_ID. Learn from it."
            ;;
        proactive)
            echo "Initiative! $AGENT_ID going above and beyond."
            ;;
        organized)
            echo "Good housekeeping, $AGENT_ID. Memory matters."
            ;;
    esac
else
    echo "ERROR: Failed to record score"
    echo "$RESPONSE"
    exit 1
fi

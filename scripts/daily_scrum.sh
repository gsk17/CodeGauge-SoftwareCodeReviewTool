#!/usr/bin/env bash
# Record one member's daily scrum and update the burndown data.
#
# The daily scrum is the taught Scrum event: each member answers the three
# questions in fifteen minutes. This script makes the answers a dated,
# committed artifact rather than a conversation nobody can evidence, and it
# writes the remaining-points figure the burndown chart is plotted from.
#
# Run it once per member at the stand-up:
#
#   bash scripts/daily_scrum.sh --sprint 1 --member gunjan \
#        --did "US01 failing tests written and observed failing" \
#        --next "US01 implement classify_line" \
#        --blocked "none" \
#        --remaining 61
#
# --remaining is the points still open across the whole sprint backlog, so the
# last member to report each day sets the figure the chart uses. Everything is
# optional except --sprint and --member; --date defaults to today.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
LOG="$ROOT/docs/scrum/daily-scrum-log.md"
DATA="$ROOT/docs/measurement/burndown-data.csv"

SPRINT=""
MEMBER=""
DID=""
NEXT=""
BLOCKED="none"
REMAINING=""
WHEN="$(date +%Y-%m-%d)"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --sprint)    SPRINT="${2:-}"; shift 2 ;;
    --member)    MEMBER="${2:-}"; shift 2 ;;
    --did)       DID="${2:-}"; shift 2 ;;
    --next)      NEXT="${2:-}"; shift 2 ;;
    --blocked)   BLOCKED="${2:-}"; shift 2 ;;
    --remaining) REMAINING="${2:-}"; shift 2 ;;
    --date)      WHEN="${2:-}"; shift 2 ;;
    -h|--help)
      sed -n '2,25p' "$0"
      exit 0 ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1 ;;
  esac
done

if [ -z "$SPRINT" ] || [ -z "$MEMBER" ]; then
  echo "Usage: bash scripts/daily_scrum.sh --sprint <1|2|3> --member <name> \\" >&2
  echo "         [--did ...] [--next ...] [--blocked ...] [--remaining <points>] [--date YYYY-MM-DD]" >&2
  exit 1
fi

case "$SPRINT" in
  1|2|3) ;;
  *) echo "Sprint must be 1, 2 or 3." >&2; exit 1 ;;
esac

case "$WHEN" in
  [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]) ;;
  *) echo "Date must be YYYY-MM-DD, got '$WHEN'." >&2; exit 1 ;;
esac

if [ -n "$REMAINING" ]; then
  case "$REMAINING" in
    ''|*[!0-9]*) echo "--remaining must be a whole number, got '$REMAINING'." >&2; exit 1 ;;
  esac
fi

# Refuse a date in the future: the daily scrum is a record of a day that has
# happened, and a log that runs ahead of the calendar is not evidence of anything.
TODAY="$(date +%Y-%m-%d)"
if [ "$WHEN" \> "$TODAY" ]; then
  echo "Refusing to log $WHEN: that date has not happened yet." >&2
  exit 1
fi

if [ ! -f "$LOG" ]; then
  {
    echo "# Daily Scrum Log"
    echo ""
    echo "One entry per member per working day, written at the fifteen-minute stand-up."
    echo "Appended by \`scripts/daily_scrum.sh\`; commit it the same day."
    echo ""
  } > "$LOG"
fi

if [ ! -f "$DATA" ]; then
  echo "date,sprint,remaining_points" > "$DATA"
fi

# One date heading per day, then one block per member under it.
if ! grep -q "^## $WHEN " "$LOG" 2>/dev/null; then
  {
    echo "## $WHEN (Sprint $SPRINT)"
    echo ""
  } >> "$LOG"
fi

{
  echo "**$MEMBER**"
  echo ""
  echo "- Yesterday: ${DID:-<not recorded>}"
  echo "- Today: ${NEXT:-<not recorded>}"
  echo "- Impediments: ${BLOCKED}"
  echo ""
} >> "$LOG"

if [ -n "$REMAINING" ]; then
  # Replace any existing row for this date so the last report of the day wins.
  if grep -q "^$WHEN," "$DATA"; then
    grep -v "^$WHEN," "$DATA" > "$DATA.tmp"
    mv "$DATA.tmp" "$DATA"
  fi
  echo "$WHEN,$SPRINT,$REMAINING" >> "$DATA"
  # Keep the header first and the rows in date order.
  {
    head -1 "$DATA"
    tail -n +2 "$DATA" | sort
  } > "$DATA.tmp"
  mv "$DATA.tmp" "$DATA"
fi

echo "Logged $MEMBER for $WHEN (sprint $SPRINT)."
if [ -n "$REMAINING" ]; then
  echo "Burndown: $REMAINING points remaining."
fi
echo
echo "Commit it today, so the log's commit date matches the day it records:"
echo "  git add docs/scrum/daily-scrum-log.md docs/measurement/burndown-data.csv"
echo "  git commit -m \"docs(sprint-$SPRINT): daily scrum $WHEN\""

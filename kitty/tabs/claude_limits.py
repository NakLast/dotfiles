# Claude Code status line command: saves the plan limits Claude Code passes in,
# for tabs/usage.py to draw. Set as `statusLine` in ~/.claude/settings.json.
# It prints nothing, so no status line text shows in Claude.
import json
import os
import sys

SAVE_TO = os.path.join(
    os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"),
    "kitty-claude-limits.json",
)
SESSIONS_KEPT = 20


def main():
    data = json.load(sys.stdin)
    limits = data.get("rate_limits")
    if not limits:  # no reply yet in this session, or not on a subscription
        return
    try:
        with open(SAVE_TO) as file:
            saved = json.load(file)
    except (OSError, ValueError):
        saved = {}

    latest, seen = saved.get("limits", {}), saved.get("seen", {})
    session = data.get("session_id", "")
    previous = seen.pop(session, {})
    for name, window in limits.items():
        # An idle session repeats its old numbers. Skip those, so that they do
        # not replace newer ones from another session.
        if window != previous.get(name):
            latest[name] = window
    seen[session] = limits

    os.makedirs(os.path.dirname(SAVE_TO), exist_ok=True)
    temporary = f"{SAVE_TO}.{os.getpid()}"
    with open(temporary, "w") as file:
        json.dump(
            {"limits": latest, "seen": dict(list(seen.items())[-SESSIONS_KEPT:])}, file
        )
    os.replace(temporary, SAVE_TO)


main()

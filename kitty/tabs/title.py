# Tab title: a circle and the folder, then what the AI in that tab is doing.
# draw_title() fills `{custom}` in tab_title_template. kitty only looks for it in
# a tab_bar.py next to kitty.conf, so the end of this file points it here.
# The status comes from the program itself (kitty's program status protocol).
# Loaded by its own `watcher` line in kitty.conf. Restart kitty after editing.
import os

from kitty import tab_bar
from kitty.fast_data_types import get_boss, wcswidth
from kitty.tab_bar import Formatter, truncate_line

PADDING_X = 2  # empty columns left and right of the title

CIRCLE = "●"  # filled: this tab has an AI status
NO_STATUS_CIRCLE = "○"  # hollow: no AI status (default)

STATUS_IDLE = "#7f849c"  # gray
STATUS_WORKING = "#f9e2af"  # yellow
STATUS_SUCCESS = "#a6e3a1"  # green
STATUS_WAITING = "#89b4fa"  # blue
STATUS_ERROR = "#f38ba8"  # red

# state reported by the program -> (word shown, color of the word and circle)
STATUSES = {
    "idle": ("idle", STATUS_IDLE),
    "working": ("working", STATUS_WORKING),
    "done": ("success", STATUS_SUCCESS),
    "blocked": ("waiting", STATUS_WAITING),
    "error": ("error", STATUS_ERROR),
}
# name reported by the program -> (name shown, its color)
AI_NAMES = {
    "claude-code": "claude",
}


def paint(text, color):
    "Color the text, then go back to the tab's own text color"
    start = getattr(Formatter.fg, "_" + color.lstrip("#"))
    return f"{start}{text}{Formatter.fg.tab}"


def most_urgent_status(tab_id):
    "(record, app name) of the most urgent window in the tab, or None"
    found = []
    for window in get_boss().tab_for_id(tab_id) or ():
        status = window.program_status
        record = status.most_urgent()
        if record is not None and record.state.value in STATUSES:
            found.append((status.rank(record), record, status.app_for(record)))
    if not found:
        return None
    _, record, app = max(found, key=lambda item: item[0])
    return record, app


def short_path(path):
    "Show the home folder as ~"
    home = os.path.expanduser("~")
    if path == home or path.startswith(home + os.sep):
        return "~" + path[len(home) :]
    return path


def fit_path(path, width):
    'Shorten a path that does not fit to ".../last-folder"'
    if width <= 0 or wcswidth(path) <= width:
        return path
    path = ".../" + os.path.basename(path)
    if wcswidth(path) > width:  # the last folder alone is too long
        path = truncate_line(path, width)
    return path


def draw_title(data):
    pad = " " * PADDING_X
    # room for the folder, after "● " and the padding on both sides
    width = data["max_title_length"] - 2 - 2 * PADDING_X
    folder = fit_path(short_path(data["tab"].active_wd), width)

    status = most_urgent_status(data["tab"].tab_id)
    if status is None:
        return f"{pad}{paint(NO_STATUS_CIRCLE, STATUS_IDLE)} {folder}"

    record, app = status
    word, color = STATUSES[record.state.value]
    name = AI_NAMES.get(app, (app or "AI"))
    return (
        f"{pad}{paint(CIRCLE, color)} {folder}\n"
        f"{pad}  {paint(word, color)} {paint("-", color)} {paint(name, color)}"
    )


def use_this_title():
    def load_custom_draw_title(data):
        return tab_bar.CustomDrawTitleFunc(data, draw_title)

    tab_bar.load_custom_draw_title = load_custom_draw_title


use_this_title()

# Claude's plan limit bars, styled like its /usage, at the bottom of a vertical
# tab bar. Shown while the active tab runs Claude; the numbers are saved by
# tabs/claude_limits.py. Loaded by its own `watcher` line in kitty.conf.
# Restart kitty after editing.
import json
import os
import time
from functools import wraps

from kitty import tab_bar
from kitty.fast_data_types import add_timer, get_boss

REFRESH = 3.0  # seconds between checks for new numbers
PADDING_X = 2  # empty columns left and right of the panel
CLAUDE_DIR = os.path.expanduser(os.environ.get("CLAUDE_CONFIG_DIR", "~/.claude"))
LIMITS_FILE = os.path.join(
    os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"),
    "kitty-claude-limits.json",
)
TITLE = "Your usage"
LIMITS = (("five_hour", "Current session"), ("seven_day", "Current week"))

BAR_FILL = 0xB1B9F9  # the two colors of the bars in /usage
BAR_EMPTY = 0x505370
TEXT_ON_FILL = 0x15161E  # the percentage, dark on the filled part of a bar
TEXT_ON_EMPTY = 0xFFFFFF  # and white on the rest
DIM = 0x999999
EIGHTHS = " ▏▎▍▌▋▊▉"  # partly filled cells
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

shown = {}  # os window id -> what its panel last showed


def claude_in_tab(tab_id):
    "Is a Claude session running in the tab?"
    for window in get_boss().tab_for_id(tab_id) or ():
        for process in window.child.foreground_processes:
            # Claude Code keeps a file for each running session, named by pid
            if os.path.exists(f"{CLAUDE_DIR}/sessions/{process['pid']}.json"):
                return True
    return False


def reset_time(seconds):
    "Like /usage: 3pm or 10:59pm, with the date when it is not today"
    # written by hand: strftime would follow the system language
    at = time.localtime(seconds)
    minutes = f":{at.tm_min:02d}" if at.tm_min else ""
    text = f"{at.tm_hour % 12 or 12}{minutes}{'pm' if at.tm_hour >= 12 else 'am'}"
    if at[:3] != time.localtime()[:3]:
        text = f"{MONTHS[at.tm_mon - 1]} {at.tm_mday}, {text}"
    return text


def panel_lines(tab_id):
    """The panel for the tab, as ("rule",), ("blank",), ("title", text),
    ("dim", text) and ("bar", percent) lines"""
    if not claude_in_tab(tab_id):
        return []
    try:
        with open(LIMITS_FILE) as file:
            limits = json.load(file)["limits"]
    except (OSError, ValueError, KeyError):
        return []
    lines = []
    for key, title in LIMITS:
        window = limits.get(key)
        if not window:
            continue
        lines.append(("blank",))
        lines.append(("title", title))
        if window["resets_at"] <= time.time():  # the saved percentage is old
            lines.append(("dim", "Reset, no new data"))
        else:
            lines.append(("bar", int(window["used_percentage"])))
            lines.append(("dim", f"Resets {reset_time(window['resets_at'])}"))
    if lines:
        lines[:0] = [("rule",), ("title", TITLE)]
    return lines


def bar_cells(percent, width):
    """A progress bar like /usage with the percentage inside, one (character,
    text color, background color) per column"""
    label = f"{percent}%"
    start = (width - len(label)) // 2  # centered
    filled = min(max(percent, 0), 100) * width / 100  # in columns
    for x in range(width):
        char = label[x - start] if 0 <= x - start < len(label) else " "
        part = filled - x  # how much of this column is filled
        if char == " " and 0 < part < 1:
            yield EIGHTHS[int(part * 8)], BAR_FILL, BAR_EMPTY
        elif part >= 0.5:
            yield char, TEXT_ON_FILL, BAR_FILL
        else:
            yield char, TEXT_ON_EMPTY, BAR_EMPTY


def draw_panel(bar, data):
    active = next((tab for tab in data if tab.is_active), None)
    lines = panel_lines(active.tab_id) if active else []
    shown[bar.os_window_id] = lines

    screen = bar.screen
    width = screen.columns - 1 - 2 * PADDING_X  # the last column is the border
    last_tab_row = max((extent.y.end for extent in bar.tab_extents), default=-1)
    room = screen.lines - last_tab_row - 1
    if not lines or width < 16 or len(lines) > room:  # the tabs need the room
        return

    def color(value):
        return tab_bar.as_rgb(tab_bar.color_as_int(value))

    options = tab_bar.get_options()
    background = color(bar.draw_data.default_bg)
    text_color = color(options.foreground)
    dim = tab_bar.as_rgb(DIM)

    def write(x, text, fg, bg=background, bold=False):
        screen.cursor.x, screen.cursor.fg = x, fg
        screen.cursor.bg, screen.cursor.bold = bg, bold
        screen.draw(text[:width])

    screen.cursor.reset_display_attrs()
    for y, (kind, *values) in enumerate(lines, screen.lines - len(lines)):
        screen.cursor.y = y
        if kind == "rule":
            write(PADDING_X, "─" * width, color(options.active_border_color))
        elif kind == "title":
            write(PADDING_X, values[0], text_color, bold=True)
        elif kind == "dim":
            write(PADDING_X, values[0], dim)
        elif kind == "bar":
            for x, (char, fg, bg) in enumerate(bar_cells(values[0], width), PADDING_X):
                write(x, char, tab_bar.as_rgb(fg), tab_bar.as_rgb(bg))


def refresh(timer_id):
    "Redraw a tab bar only when its panel has changed"
    for manager in get_boss().all_tab_managers:
        tab = manager.active_tab
        if tab and panel_lines(tab.id) != shown.get(manager.os_window_id):
            manager.mark_tab_bar_dirty()


def add_usage():
    original = tab_bar.TabBar.update
    if getattr(original, "has_usage", False):  # already added
        return

    @wraps(original)
    def update(self, data):
        result = original(self, data)
        if self.is_vertical and self.laid_out_once:
            try:
                draw_panel(self, data)
            except Exception as error:  # never break the tabs themselves
                tab_bar.log_error(f"usage.py: {error!r}")
        return result

    update.has_usage = True
    tab_bar.TabBar.update = update
    add_timer(refresh, REFRESH, True)


add_usage()

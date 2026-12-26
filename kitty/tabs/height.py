# Taller tabs in a vertical tab bar.
# Loaded by its own `watcher` line in kitty.conf, which must stay below the one
# for tab_bar.py. Restart kitty after editing.
from functools import wraps

from kitty import tab_bar

# Height of each tab in text rows. 1 is kitty's normal height; 3 centers the title.
TAB_HEIGHT = 3

# PAD_TOP = (TAB_HEIGHT - 1) // 2
PAD_TOP = 0
PAD_BOTTOM = TAB_HEIGHT - 1 - PAD_TOP


def padded(draw):
    "Wrap a tab drawing function to leave blank rows above and below the title"

    def draw_tab(draw_data, screen, *args):
        screen.cursor.y = min(screen.lines - 1, screen.cursor.y + PAD_TOP)
        end = draw(draw_data, screen, *args)
        # kitty takes the row the cursor ends on as the bottom of the tab
        screen.cursor.y = min(screen.lines - 1, screen.cursor.y + PAD_BOTTOM)
        return end

    return draw_tab


def add_height():
    original = tab_bar.TabBar.update_vertical
    if getattr(original, "has_height", False):  # already added
        return

    @wraps(original)
    def update_vertical(self, data):
        draw, max_lines = self.draw_func, self.max_tab_title_lines
        self.draw_func = padded(draw)
        self.max_tab_title_lines = max(max_lines, TAB_HEIGHT)  # allow the rows
        try:
            return original(self, data)
        finally:
            self.draw_func, self.max_tab_title_lines = draw, max_lines

    update_vertical.has_height = True
    tab_bar.TabBar.update_vertical = update_vertical


add_height()

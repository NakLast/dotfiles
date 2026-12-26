# Border down the right side of a vertical tab bar.
# Loaded by its own `watcher` line in kitty.conf. Restart kitty after editing.
from functools import wraps

from kitty import tab_bar

BORDER = "▕"  # thin line at the right edge of a cell, "▐" is thicker


def draw_right_border(screen):
    # the theme's accent color
    color = tab_bar.color_as_int(tab_bar.get_options().active_border_color)
    x = screen.columns - 1
    for y in range(screen.lines):
        # keep the row's background, so a tab stays colored up to the border
        bg = screen.line(y).cursor_from(x).bg
        screen.cursor.x, screen.cursor.y = x, y
        screen.cursor.bg = bg
        screen.cursor.fg = tab_bar.as_rgb(color)
        screen.draw(BORDER)


def add_border():
    original = tab_bar.TabBar.update
    if getattr(original, "has_border", False):  # already added
        return

    @wraps(original)
    def update(self, data):
        result = original(self, data)
        if self.is_vertical and self.laid_out_once:
            draw_right_border(self.screen)
        return result

    update.has_border = True
    tab_bar.TabBar.update = update


add_border()

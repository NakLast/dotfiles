# Inactive tabs have no box of their own: they use the tab bar's background,
# which follows the theme. This replaces inactive_tab_background.
# Loaded by its own `watcher` line in kitty.conf. Restart kitty after editing.
from functools import wraps

from kitty import bar


def follow_theme():
    original = bar.DrawData.tab_bg
    if getattr(original, "follows_theme", False):  # already patched
        return

    @wraps(original)
    def tab_bg(self, tab):
        # keep the color of an active tab, and one set with set-tab-color
        if tab.is_active or tab.inactive_bg is not None:
            return original(self, tab)
        return int(self.default_bg)

    tab_bg.follows_theme = True
    bar.DrawData.tab_bg = tab_bg


follow_theme()

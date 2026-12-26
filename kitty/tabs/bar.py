# Removes the blank line between tabs in a vertical tab bar.
# kitty hardcodes it (spacing = 1 in TabBar.update_vertical) and has no option
# for it, so patch that one line. Loaded by the `watcher` line in kitty.conf.
import inspect
import textwrap

from kitty import tab_bar


def remove_tab_gap():
    original = tab_bar.TabBar.update_vertical
    if getattr(original, "no_gap", False):  # already patched
        return

    source = textwrap.dedent(inspect.getsource(original))
    line = "spacing = 1\n"
    if source.count(line) != 1:  # kitty changed, leave it alone
        tab_bar.log_error(
            "tab_bar.py: could not remove the tab gap, kitty code changed"
        )
        return

    namespace = {}
    exec(source.replace(line, "spacing = 0\n"), vars(tab_bar), namespace)
    patched = namespace["update_vertical"]
    patched.no_gap = True
    tab_bar.TabBar.update_vertical = patched


remove_tab_gap()

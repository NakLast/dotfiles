# Shows or hides the tab bar of the current OS window. Mapped in kitty.conf.
from kittens.tui.handler import result_handler


def main(args):
    pass


@result_handler(no_ui=True)
def handle_result(args, answer, target_window_id, boss):
    tm = boss.active_tab_manager
    if tm is None:
        return

    tm.tab_bar_hidden = not tm.tab_bar_hidden
    tm.layout_tab_bar()
    tm.resize(only_tabs=True)  # give the freed space to the windows, or take it back

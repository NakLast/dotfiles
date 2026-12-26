# Runs Claude Code in the active window's directory. Mapped in binds.conf; the
# Copilot key binding in ~/.config/hypr/config/binds.lua sends that shortcut.
from kittens.tui.handler import result_handler


def main(args):
    pass


@result_handler(no_ui=True)
def handle_result(args, answer, target_window_id, boss):
    window = boss.window_id_map.get(target_window_id)
    if window is None:
        return

    if window.at_prompt:
        # Ctrl+E, Ctrl+U first, to clear a half-typed command (Ctrl+Y brings it back)
        window.write_to_child(b'\x05\x15claude\r')
    else:
        # busy (nvim, claude, a running command): don't type into it, use a new tab
        boss.launch('--type=tab', f'--source-window=id:{window.id}', '--cwd=current', 'fish', '-c', 'claude')

#!/usr/bin/env python3
"""Interactive menu for the local Java Jupyter server.

Run from the repository root on any platform:
    uv run python menu.py

Uses fzf when it is available on PATH; otherwise uses a built-in arrow-key UI.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

if os.name != "nt":
    import curses


REPO_ROOT = Path(__file__).resolve().parent
STATE_FILE = REPO_ROOT / ".jupyter-java-server" / "server.json"


@dataclass(frozen=True)
class Action:
    icon: str
    label: str
    detail: str
    command: tuple[str, ...] | None


ACTIONS = (
    Action(
        "▶",
        "Start Java Jupyter server",
        "Start the project-local server with IJava enabled.",
        ("uv", "run", "python", "scripts/java_notebook_server.py", "start"),
    ),
    Action(
        "●",
        "Server status",
        "Print the connection URL when the server is running.",
        ("uv", "run", "python", "scripts/java_notebook_server.py", "status"),
    ),
    Action(
        "■",
        "Stop Java Jupyter server",
        "Stop only this repository's project-local server.",
        ("uv", "run", "python", "scripts/java_notebook_server.py", "stop"),
    ),
    Action("×", "Quit", "Leave this menu.", None),
)


APP_TITLE = "NEETCODE 150"
APP_SUBTITLE = "JAVA NOTEBOOK LAB"
ANSI_RESET = "\033[0m"
ANSI_CYAN = "\033[38;5;45m"
ANSI_GREEN = "\033[38;5;82m"
ANSI_MUTED = "\033[38;5;245m"


def process_is_running(pid: int) -> bool:
    """Check a PID without relying on POSIX-only ``os.kill(pid, 0)`` on Windows."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        process_query_limited_information = 0x1000
        still_active = 259
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.GetExitCodeProcess.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
        kernel32.GetExitCodeProcess.restype = wintypes.BOOL
        kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
        kernel32.CloseHandle.restype = wintypes.BOOL
        handle = kernel32.OpenProcess(process_query_limited_information, False, pid)
        if not handle:
            return False
        try:
            exit_code = wintypes.DWORD()
            return bool(kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code))) and exit_code.value == still_active
        finally:
            kernel32.CloseHandle(handle)

    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def server_state() -> tuple[str, str]:
    """Return a compact status label and detail from the local state file."""
    if not STATE_FILE.exists():
        return "OFFLINE", "Java Jupyter server is not running"
    try:
        state = json.loads(STATE_FILE.read_text())
        pid = state["pid"]
        port = state["port"]
        if not isinstance(pid, int) or not isinstance(port, int) or not process_is_running(pid):
            raise ValueError("invalid or stale server state")
    except (KeyError, ValueError, OSError, json.JSONDecodeError):
        return "UNKNOWN", "Server state is stale or unavailable"
    return "ONLINE", f"Listening on port {port}  •  PID {pid}"


def server_summary() -> str:
    """Return a one-line state summary; the Status action remains authoritative."""
    status, detail = server_state()
    return f"{status}  •  {detail}"


def execute_action(action: Action) -> str:
    """Run an existing helper script and keep its normal output visible."""
    assert action.command is not None
    rule = "─" * 64
    print(f"\n{rule}\n  {action.icon}  {action.label}\n{rule}\n")
    try:
        completed = subprocess.run(action.command, cwd=REPO_ROOT, check=False)
    except OSError as error:
        result = f"{action.label}: could not start ({error})"
    else:
        status = "completed" if completed.returncode == 0 else f"exit {completed.returncode}"
        result = f"{action.label}: {status}"
    print(f"\n{rule}\n  {result}\n{rule}\n")
    return result


def wait_for_return() -> None:
    try:
        input("Press Enter to return to the menu…")
    except EOFError:
        pass


def fzf_entries() -> str:
    """Encode menu actions so fzf displays text while returning a stable index."""
    return "\n".join(
        f"{index}\t{action.icon}  {action.label}\t{action.detail}"
        for index, action in enumerate(ACTIONS)
    )


def run_fzf_menu() -> bool:
    """Run the fzf menu, returning False only when fzf itself cannot run."""
    last_result = ""
    while True:
        status, detail = server_state()
        header = f"  {status}  •  {detail}"
        if last_result:
            header = f"{header}\n  {last_result}"
        try:
            completed = subprocess.run(
                [
                    "fzf",
                    "--height=70%",
                    "--min-height=16",
                    "--layout=reverse",
                    "--no-multi",
                    "--no-sort",
                    "--info=hidden",
                    "--pointer=▸",
                    "--prompt=  Choose an action  › ",
                    "--border=rounded",
                    f"--border-label= {APP_TITLE} · {APP_SUBTITLE} ",
                    "--padding=1,2",
                    "--color=border:#00d7d7,label:#00d7d7,prompt:#00d7d7,pointer:#5fff87,hl:#5fff87,header:#a8a8a8",
                    f"--header={header}",
                    "--delimiter=\t",
                    "--with-nth=2,3",
                ],
                cwd=REPO_ROOT,
                input=fzf_entries(),
                stdout=subprocess.PIPE,
                text=True,
                check=False,
            )
        except OSError:
            return False

        if completed.returncode in (1, 130):
            return True
        if completed.returncode != 0:
            return False

        try:
            index = int(completed.stdout.split("\t", 1)[0])
            action = ACTIONS[index]
        except (IndexError, ValueError):
            return False
        if action.command is None:
            return True

        last_result = execute_action(action)
        wait_for_return()


if os.name != "nt":

    COLOR_ACCENT = 1
    COLOR_SUCCESS = 2
    COLOR_WARNING = 3
    COLOR_MUTED = 4


    def initialize_colors() -> None:
        if not curses.has_colors():
            return
        curses.start_color()
        try:
            curses.use_default_colors()
        except curses.error:
            pass
        background = -1
        try:
            curses.init_pair(COLOR_ACCENT, curses.COLOR_CYAN, background)
            curses.init_pair(COLOR_SUCCESS, curses.COLOR_GREEN, background)
            curses.init_pair(COLOR_WARNING, curses.COLOR_YELLOW, background)
            curses.init_pair(COLOR_MUTED, curses.COLOR_WHITE, background)
        except curses.error:
            pass

    def add_line(
        screen: curses.window, row: int, text: str, attributes: int = 0, column: int = 0
    ) -> None:
        """Write one clipped line without failing on narrow terminal windows."""
        height, width = screen.getmaxyx()
        if 0 <= row < height and 0 <= column < width - 1:
            try:
                screen.addnstr(row, column, text, width - column - 1, attributes)
            except curses.error:
                pass


    def color(pair: int) -> int:
        return curses.color_pair(pair) if curses.has_colors() else 0


    def draw_curses(screen: curses.window, selected: int, last_result: str) -> None:
        screen.erase()
        height, width = screen.getmaxyx()
        if width < 40 or height < 19:
            add_line(screen, 0, APP_TITLE, curses.A_BOLD | color(COLOR_ACCENT))
            add_line(screen, 2, "Terminal is too small for the menu.")
            add_line(screen, 3, "Resize to at least 40 × 19.  Press q to quit.", curses.A_DIM)
            screen.refresh()
            return
        panel_width = min(76, max(36, width - 4))
        left = max(0, (width - panel_width) // 2)
        inner = panel_width - 2
        accent = color(COLOR_ACCENT)
        muted = color(COLOR_MUTED) | curses.A_DIM

        add_line(screen, 1, "╭" + "─" * inner + "╮", accent, left)
        title = f"  ◆  {APP_TITLE}"
        subtitle = APP_SUBTITLE
        gap = max(1, inner - len(title) - len(subtitle) - 2)
        add_line(screen, 2, f"│{title}{' ' * gap}{subtitle}  │", curses.A_BOLD, left)
        add_line(screen, 3, "├" + "─" * inner + "┤", accent, left)

        status, detail = server_state()
        status_color = color(COLOR_SUCCESS if status == "ONLINE" else COLOR_WARNING)
        add_line(screen, 4, "│", accent, left)
        add_line(screen, 4, f"  ● {status}", status_color | curses.A_BOLD, left + 1)
        add_line(screen, 4, f"•  {detail}", muted, left + 16)
        add_line(screen, 4, "│", accent, left + panel_width - 1)
        add_line(screen, 5, "├" + "─" * inner + "┤", accent, left)
        add_line(screen, 6, "│  SERVER CONTROL", accent | curses.A_BOLD, left)
        add_line(screen, 6, "│", accent, left + panel_width - 1)

        row = 7
        for index, action in enumerate(ACTIONS):
            is_selected = index == selected
            marker = "▸" if is_selected else " "
            attributes = (curses.A_BOLD | accent) if is_selected else 0
            if action.command is None and not is_selected:
                attributes |= muted
            add_line(screen, row, "│", accent, left)
            add_line(
                screen,
                row,
                f" {marker}  {action.icon}  {action.label}",
                attributes,
                left + 1,
            )
            add_line(screen, row, "│", accent, left + panel_width - 1)
            row += 1
            add_line(screen, row, "│", accent, left)
            detail_text = f"       {action.detail}" if is_selected else ""
            add_line(screen, row, detail_text, muted, left + 1)
            add_line(screen, row, "│", accent, left + panel_width - 1)
            row += 1

        add_line(screen, row, "├" + "─" * inner + "┤", accent, left)
        footer = (
            "  ↑↓ / jk  Navigate    Enter  Select    r  Refresh    q  Quit"
            if inner >= 62
            else "  ↑↓ Move   Enter Select   r Refresh   q Quit"
        )
        add_line(screen, row + 1, f"│{footer:<{inner}}│", muted, left)
        add_line(screen, row + 2, "╰" + "─" * inner + "╯", accent, left)
        if last_result and row + 4 < height:
            message = f"✓  {last_result}" if "completed" in last_result else last_result
            add_line(screen, row + 4, message, color(COLOR_SUCCESS), left + 2)
        screen.refresh()


    def run_curses_action(screen: curses.window, action: Action) -> str:
        screen.erase()
        add_line(screen, 0, action.label, curses.A_BOLD)
        add_line(screen, 2, "Launching command outside the menu…")
        screen.refresh()

        curses.def_prog_mode()
        curses.endwin()
        result = execute_action(action)
        wait_for_return()
        curses.reset_prog_mode()
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        screen.refresh()
        return result


    def run_curses_menu(screen: curses.window) -> None:
        initialize_colors()
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        screen.keypad(True)

        selected = 0
        last_result = ""
        while True:
            draw_curses(screen, selected, last_result)
            key = screen.getch()
            if key in (curses.KEY_UP, ord("k")):
                selected = (selected - 1) % len(ACTIONS)
            elif key in (curses.KEY_DOWN, ord("j")):
                selected = (selected + 1) % len(ACTIONS)
            elif key in (ord("q"), 27):
                return
            elif key == ord("r"):
                last_result = "Refreshed server state."
            elif key in (curses.KEY_ENTER, ord("\n"), ord("\r")):
                action = ACTIONS[selected]
                if action.command is None:
                    return
                last_result = run_curses_action(screen, action)


def enable_windows_ansi() -> bool:
    """Enable ANSI screen clearing on modern Windows consoles when available."""
    if os.name != "nt":
        return False
    import ctypes
    from ctypes import wintypes

    std_output_handle = -11
    enable_virtual_terminal_processing = 0x0004
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetStdHandle.argtypes = (wintypes.DWORD,)
    kernel32.GetStdHandle.restype = wintypes.HANDLE
    kernel32.GetConsoleMode.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
    kernel32.GetConsoleMode.restype = wintypes.BOOL
    kernel32.SetConsoleMode.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    kernel32.SetConsoleMode.restype = wintypes.BOOL
    handle = kernel32.GetStdHandle(std_output_handle)
    mode = wintypes.DWORD()
    if not handle or not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        return False
    return bool(kernel32.SetConsoleMode(handle, mode.value | enable_virtual_terminal_processing))


def clear_windows_console(ansi_enabled: bool) -> None:
    if ansi_enabled:
        sys.stdout.write("\033[2J\033[H")
    else:
        sys.stdout.write("\n" * 40)
    sys.stdout.flush()


def ansi(text: str, code: str, enabled: bool) -> str:
    return f"{code}{text}{ANSI_RESET}" if enabled else text


def draw_windows(selected: int, last_result: str, ansi_enabled: bool) -> None:
    clear_windows_console(ansi_enabled)
    columns = shutil.get_terminal_size((80, 24)).columns
    if columns < 40:
        print(APP_TITLE)
        print("Terminal is too small for the menu. Resize to at least 40 columns.")
        return
    width = min(76, columns - 4)
    inner = width - 2
    border = ANSI_CYAN if ansi_enabled else ""
    status, detail = server_state()

    def fit(text: str) -> str:
        return text[:inner]

    def edge(text: str) -> None:
        print(ansi(text, border, ansi_enabled))

    edge("╭" + "─" * inner + "╮")
    heading = f"  ◆  {APP_TITLE}"
    subtitle = APP_SUBTITLE
    gap = max(1, inner - len(heading) - len(subtitle) - 2)
    heading_line = fit(f"{heading}{' ' * gap}{subtitle}  ")
    print(f"│{heading_line:<{inner}}│")
    edge("├" + "─" * inner + "┤")
    status_text = ansi(f"● {status}", ANSI_GREEN, ansi_enabled)
    status_detail = f"•  {detail}" if inner >= 62 else ""
    plain_status = f"  ● {status}     {status_detail}"
    color_status = (
        f"  {status_text}     {ansi(status_detail, ANSI_MUTED, ansi_enabled)}"
    )
    padding = " " * max(0, inner - len(plain_status))
    print(f"│{color_status}{padding}│")
    edge("├" + "─" * inner + "┤")
    label = "  SERVER CONTROL"
    print(f"│{ansi(label, ANSI_CYAN, ansi_enabled)}{' ' * (inner - len(label))}│")
    for index, action in enumerate(ACTIONS):
        is_selected = index == selected
        prefix = "▸" if is_selected else " "
        item = f"  {prefix}  {action.icon}  {action.label}"
        styled_item = ansi(item, ANSI_CYAN, ansi_enabled) if is_selected else item
        print(f"│{styled_item}{' ' * max(0, inner - len(item))}│")
        item_detail = fit(f"       {action.detail}" if is_selected else "")
        styled_detail = ansi(item_detail, ANSI_MUTED, ansi_enabled)
        print(f"│{styled_detail}{' ' * max(0, inner - len(item_detail))}│")
    edge("├" + "─" * inner + "┤")
    footer = (
        "  ↑↓ / jk  Navigate    Enter  Select    r  Refresh    q  Quit"
        if inner >= 62
        else "  ↑↓ Move   Enter Select   r Refresh   q Quit"
    )
    footer = fit(footer)
    print(f"│{ansi(footer, ANSI_MUTED, ansi_enabled)}{' ' * max(0, inner - len(footer))}│")
    edge("╰" + "─" * inner + "╯")
    if last_result:
        print(f"\n  {ansi(last_result, ANSI_GREEN, ansi_enabled)}")


def read_windows_key() -> str:
    """Map Windows console key sequences to the menu's small key vocabulary."""
    import msvcrt

    key = msvcrt.getwch()
    if key in ("\x00", "\xe0"):
        key = msvcrt.getwch()
        return {"H": "up", "P": "down"}.get(key, "")
    if key in ("\r", "\n"):
        return "enter"
    if key == "\x1b":
        return "quit"
    return key.lower()


def run_windows_menu() -> None:
    ansi_enabled = enable_windows_ansi()
    selected = 0
    last_result = ""
    while True:
        draw_windows(selected, last_result, ansi_enabled)
        key = read_windows_key()
        if key in ("up", "k"):
            selected = (selected - 1) % len(ACTIONS)
        elif key in ("down", "j"):
            selected = (selected + 1) % len(ACTIONS)
        elif key in ("quit", "q"):
            return
        elif key == "r":
            last_result = "Refreshed server state."
        elif key == "enter":
            action = ACTIONS[selected]
            if action.command is None:
                return
            clear_windows_console(ansi_enabled)
            last_result = execute_action(action)
            wait_for_return()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-fzf",
        action="store_true",
        help="use the built-in arrow-key interface even when fzf is installed",
    )
    arguments = parser.parse_args()
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        parser.error("menu requires an interactive terminal")
    try:
        if not arguments.no_fzf and shutil.which("fzf") and run_fzf_menu():
            return
        if os.name == "nt":
            run_windows_menu()
        else:
            curses.wrapper(run_curses_menu)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

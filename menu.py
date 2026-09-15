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
    label: str
    detail: str
    command: tuple[str, ...] | None


ACTIONS = (
    Action(
        "Start Java Jupyter server",
        "Start the project-local server with IJava enabled.",
        ("uv", "run", "python", "scripts/java_notebook_server.py", "start"),
    ),
    Action(
        "Server status",
        "Print the connection URL when the server is running.",
        ("uv", "run", "python", "scripts/java_notebook_server.py", "status"),
    ),
    Action(
        "Stop Java Jupyter server",
        "Stop only this repository's project-local server.",
        ("uv", "run", "python", "scripts/java_notebook_server.py", "stop"),
    ),
    Action("Quit", "Leave this menu.", None),
)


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


def server_summary() -> str:
    """Return a quick state-file summary; the Status action remains authoritative."""
    if not STATE_FILE.exists():
        return "Java Jupyter server: not running"
    try:
        state = json.loads(STATE_FILE.read_text())
        pid = state["pid"]
        port = state["port"]
        if not isinstance(pid, int) or not isinstance(port, int) or not process_is_running(pid):
            raise ValueError("invalid or stale server state")
    except (KeyError, ValueError, OSError, json.JSONDecodeError):
        return "Java Jupyter server: state is stale or unavailable"
    return f"Java Jupyter server: running on port {port} (PID {pid})"


def execute_action(action: Action) -> str:
    """Run an existing helper script and keep its normal output visible."""
    assert action.command is not None
    print(f"\n== {action.label} ==")
    try:
        completed = subprocess.run(action.command, cwd=REPO_ROOT, check=False)
    except OSError as error:
        result = f"{action.label}: could not start ({error})"
    else:
        status = "completed" if completed.returncode == 0 else f"exit {completed.returncode}"
        result = f"{action.label}: {status}"
    print(result)
    return result


def wait_for_return() -> None:
    try:
        input("Press Enter to return to the menu…")
    except EOFError:
        pass


def fzf_entries() -> str:
    """Encode menu actions so fzf displays text while returning a stable index."""
    return "\n".join(
        f"{index}\t{action.label} — {action.detail}" for index, action in enumerate(ACTIONS)
    )


def run_fzf_menu() -> bool:
    """Run the fzf menu, returning False only when fzf itself cannot run."""
    last_result = ""
    while True:
        header = server_summary()
        if last_result:
            header = f"{header}  |  {last_result}"
        try:
            completed = subprocess.run(
                [
                    "fzf",
                    "--height=12",
                    "--reverse",
                    "--no-multi",
                    "--info=inline",
                    "--pointer=›",
                    "--prompt=NeetCode 150 › ",
                    f"--header={header}",
                    "--delimiter=\t",
                    "--with-nth=2..",
                ],
                cwd=REPO_ROOT,
                input=fzf_entries(),
                capture_output=True,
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


def section_for(index: int) -> str | None:
    if index == 0:
        return "Jupyter server"
    if index == len(ACTIONS) - 1:
        return ""
    return None


if os.name != "nt":

    def add_line(screen: curses.window, row: int, text: str, attributes: int = 0) -> None:
        """Write one clipped line without failing on narrow terminal windows."""
        height, width = screen.getmaxyx()
        if 0 <= row < height and width > 1:
            screen.addnstr(row, 0, text, width - 1, attributes)


    def draw_curses(screen: curses.window, selected: int, last_result: str) -> None:
        screen.erase()
        add_line(screen, 0, "NeetCode 150", curses.A_BOLD)
        add_line(screen, 1, server_summary())
        add_line(screen, 3, "↑/↓ select  •  Enter run  •  r refresh  •  q/Esc quit")

        row = 5
        for index, action in enumerate(ACTIONS):
            section = section_for(index)
            if section is not None:
                row += 1
                if section:
                    add_line(screen, row, section, curses.A_BOLD)
                    row += 1
            prefix = "› " if index == selected else "  "
            attributes = curses.A_REVERSE if index == selected else 0
            add_line(screen, row, f"{prefix}{action.label}", attributes)
            row += 1
            if index == selected:
                add_line(screen, row, f"    {action.detail}")
                row += 1

        height, _ = screen.getmaxyx()
        if last_result:
            add_line(screen, height - 2, last_result)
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


def draw_windows(selected: int, last_result: str, ansi_enabled: bool) -> None:
    clear_windows_console(ansi_enabled)
    print("NeetCode 150")
    print(server_summary())
    print("Up/Down select  •  Enter run  •  r refresh  •  q/Esc quit")
    print()
    for index, action in enumerate(ACTIONS):
        section = section_for(index)
        if section is not None:
            print()
            if section:
                print(section)
        prefix = ">" if index == selected else " "
        print(f"{prefix} {action.label}")
        if index == selected:
            print(f"    {action.detail}")
    if last_result:
        print(f"\n{last_result}")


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

#!/usr/bin/python

import PySimpleGUI as sg
import socket
import os
import sys
import click
import pyautogui

SOCKET_PATH = os.environ["XDG_RUNTIME_DIR"] + "/akamodoro.sock"
TITLE = sg.Text(
    "AKAMDORO",
    font=("JetBrainsMonoNL Nerd Font Mono", 45),
)
BTN = {
    "font": ("JetBrainsMonoNL Nerd Font Mono", 20),
    "expand_x": True,
}


def akamodoro_sendcmd(cmd):
    """Send command to akamodoro daemon"""
    sock = socket.socket(socket.AF_UNIX)

    sock.connect(SOCKET_PATH)
    sock.sendall(f"{cmd}\n".encode())

    return sock.recv(1024).decode("utf-8").strip()


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
def cli():
    pass


@cli.command()
def inline():
    """Get status and remaining time as a simple inline"""
    print(akamodoro_sendcmd("inline"))


@cli.command()
def inlinepli():
    """Get status and remaining time as a sick powerline"""
    print(akamodoro_sendcmd("inlinepli"))


@cli.command()
def inlinejson():
    """Get status and remaining time as json"""
    print(akamodoro_sendcmd("inlinejson"))


@cli.command()
def status():
    """Retreive current status"""
    print(akamodoro_sendcmd("status"))


@cli.command()
def work1():
    """25 minutes"""
    print(akamodoro_sendcmd("work1"))


@cli.command()
def work2():
    """25 minutes"""
    print(akamodoro_sendcmd("work2"))


@cli.command()
def short_brk():
    """25 minutes"""
    print(akamodoro_sendcmd("short_brk"))


@cli.command()
def long_brk():
    """5 minutes"""
    print(akamodoro_sendcmd("long_brk"))


@cli.command()
def next():
    """15 minutes"""
    print(akamodoro_sendcmd("next"))


@cli.command()
def remaining():
    """Next in the cycle"""
    print(akamodoro_sendcmd("remaining"))


@cli.command()
def start():
    """From the top"""
    print(akamodoro_sendcmd("start"))


@cli.command()
def stop():
    """Resets the clock"""
    print(akamodoro_sendcmd("stop"))


@cli.command()
@click.argument("cmd", type=str)
def send(cmd):
    """Send a command directly to the Akamodoro daemon"""
    print(akamodoro_sendcmd(cmd))


@cli.command()
@click.argument("position", nargs=-1)
def gui(position):
    """Open GUI interface to communicate with daemon

    position: auto, x y
    """

    window_size = (368, 324)

    if len(position) == 1 and position[0] == "auto":
        x, y = pyautogui.position()
        x -= window_size[0] // 2
        y += 20

    elif len(position) == 2:
        try:
            x, y = map(int, position)
        except ValueError:
            raise click.BadParameter("x and y must be integers")
    else:
        raise click.UsageError("use either 'gui auto' or 'gui X Y'")

    layout = [
        [TITLE],
        [sg.Button("Re-START", key="start", **BTN)],
        [sg.Button("Next", key="next", **BTN)],
        [
            sg.Button("Short Brk", key="short_brk", **BTN),
            sg.Button("Long Brk", key="long_brk", **BTN),
        ],
        [
            sg.Button("Stop", key="stop", **BTN),
            sg.Button("Resume", key="resume", **BTN),
        ],
    ]

    window = sg.Window(
        "AKAMODORO - applet",
        layout,
        font=("JetBrainsMonoNL Nerd Font Mono", 10),
        finalize=True,
        location=(x, y),
    )
    event, values = window.read()

    window.close()
    if event != "resume":
        akamodoro_sendcmd(event)


if __name__ == "__main__":
    cli()

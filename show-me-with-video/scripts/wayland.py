"""Request a single window through the desktop portal and stream it to FFmpeg."""

import os
import subprocess
import uuid
from contextlib import contextmanager


def select_window(bus, portal, dbus, GLib):
    def request(method, *args, **options):
        token = "demo" + uuid.uuid4().hex
        sender = bus.get_unique_name()[1:].replace(".", "_")
        path = f"/org/freedesktop/portal/desktop/request/{sender}/{token}"
        loop = GLib.MainLoop()
        response = []

        def received(code, results):
            response.append((code, results))
            loop.quit()

        signal = bus.add_signal_receiver(received, signal_name="Response",
                                         dbus_interface="org.freedesktop.portal.Request", path=path)
        timer = GLib.timeout_add_seconds(120, loop.quit)
        try:
            method(*args, dbus.Dictionary(dict(options, handle_token=token), signature="sv"))
            loop.run()
        finally:
            signal.remove()
            if response:
                GLib.source_remove(timer)
        if not response or response[0][0] != 0:
            raise ValueError("Window sharing was cancelled, denied, or timed out.")
        return response[0][1]

    session = request(portal.CreateSession, session_handle_token="demo" + uuid.uuid4().hex)
    handle = dbus.ObjectPath(session["session_handle"])
    request(portal.SelectSources, handle, types=dbus.UInt32(2), multiple=dbus.Boolean(False))
    streams = request(portal.Start, handle, "")["streams"]
    if len(streams) != 1 or streams[0][1].get("source_type", 2) != 2:
        raise ValueError("Select one application window in the desktop picker.")
    remote = portal.OpenPipeWireRemote(handle, dbus.Dictionary(signature="sv"))
    return remote.take(), int(streams[0][0])


@contextmanager
def window_frames(title):
    try:
        import dbus
        from dbus.mainloop.glib import DBusGMainLoop
        from gi.repository import GLib
    except ImportError as error:
        raise ValueError("Wayland requires dbus-python and PyGObject. See SKILL.md.") from error

    bus = None
    try:
        bus = dbus.SessionBus(private=True, mainloop=DBusGMainLoop())
        desktop = bus.get_object("org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop")
        portal = dbus.Interface(desktop, "org.freedesktop.portal.ScreenCast")
        print(f"Select the window matching {title!r} in the desktop picker.", flush=True)
        fd, node = select_window(bus, portal, dbus, GLib)
        command = [
            "gst-launch-1.0", "-q", "pipewiresrc", f"fd={fd}", f"path={node}",
            "!", "videoconvert", "!", "videorate", "!", "video/x-raw,format=I420,framerate=30/1",
            "!", "y4menc", "!", "fdsink", "fd=1",
        ]
        try:
            process = subprocess.Popen(command, stdout=subprocess.PIPE, pass_fds=(fd,))
        finally:
            os.close(fd)
        try:
            yield process.stdout
        finally:
            process.stdout.close()
            process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
    except dbus.DBusException as error:
        raise ValueError(f"Wayland window sharing requires a working ScreenCast portal. {error}") from error
    finally:
        if bus is not None:
            bus.close()

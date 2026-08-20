import threading
import time
import tkinter as tk
from tkinter import messagebox

from PIL import Image, ImageDraw
import pystray

from tray_app.config import REMINDER_INTERVAL_MINUTES
from tray_app.popup import show_popup
from tray_app.webui import launch_web_ui


def create_icon_image() -> Image.Image:
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Clock face
    draw.ellipse([4, 4, 60, 60], fill="#2563eb", outline="#1e40af", width=2)

    # Clock hands
    cx, cy = 32, 32
    draw.line([(cx, cy), (cx, 14)], fill="white", width=3)  # hour
    draw.line([(cx, cy), (cx + 14, cy - 8)], fill="white", width=2)  # minute

    # Center dot
    draw.ellipse([29, 29, 35, 35], fill="white")

    return img


_popup_showing = False


def request_popup(root: tk.Tk):
    global _popup_showing
    if _popup_showing:
        return
    _popup_showing = True
    root.after(0, lambda: _do_popup(root))


def _do_popup(root: tk.Tk):
    global _popup_showing
    show_popup(root)
    _popup_showing = False


def reminder_loop(root: tk.Tk):
    interval_seconds = REMINDER_INTERVAL_MINUTES * 60
    while True:
        time.sleep(interval_seconds)
        request_popup(root)


def main():
    # Tkinter on main thread (hidden root window)
    root = tk.Tk()
    root.withdraw()

    icon_image = create_icon_image()

    def on_log_now(icon, item):
        request_popup(root)

    def on_launch_web_ui(icon, item):
        def show_error(exc):
            def _show():
                messagebox.showerror(
                    "Web UI",
                    f"Could not start the web UI:\n{exc}",
                    parent=root,
                )
            root.after(0, _show)

        launch_web_ui(on_error=show_error)

    def on_quit(icon, item):
        icon.stop()
        root.after(0, root.destroy)

    menu = pystray.Menu(
        pystray.MenuItem("Log Now", on_log_now),
        pystray.MenuItem("Launch Web UI", on_launch_web_ui),
        pystray.MenuItem("Quit", on_quit),
    )

    icon = pystray.Icon(
        name="TinyTimeTracker",
        icon=icon_image,
        title="Tiny Time Tracker",
        menu=menu,
    )

    # Run pystray in a background thread
    tray_thread = threading.Thread(target=icon.run, daemon=True)
    tray_thread.start()

    # Start reminder timer in background thread
    timer_thread = threading.Thread(target=reminder_loop, args=(root,), daemon=True)
    timer_thread.start()

    # Show initial popup after a short delay
    root.after(500, lambda: request_popup(root))

    # Tkinter main loop on main thread
    root.mainloop()


if __name__ == "__main__":
    main()

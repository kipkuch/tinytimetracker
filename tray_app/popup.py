import tkinter as tk
from tkinter import messagebox
from tray_app.db import save_entry


def show_popup(root: tk.Tk) -> None:
    win = tk.Toplevel(root)
    win.title("Tiny Time Tracker")
    win.attributes("-topmost", True)
    win.resizable(False, False)

    window_width = 420
    window_height = 180
    screen_width = win.winfo_screenwidth()
    screen_height = win.winfo_screenheight()
    x = screen_width - window_width - 20
    y = screen_height - window_height - 80
    win.geometry(f"{window_width}x{window_height}+{x}+{y}")

    frame = tk.Frame(win, padx=16, pady=16)
    frame.pack(fill=tk.BOTH, expand=True)

    label = tk.Label(
        frame,
        text="What are you working on right now?",
        font=("Segoe UI", 11, "bold"),
        anchor="w",
    )
    label.pack(fill=tk.X, pady=(0, 8))

    text_entry = tk.Text(frame, height=3, font=("Segoe UI", 10), wrap=tk.WORD)
    text_entry.pack(fill=tk.X, pady=(0, 10))
    text_entry.focus_set()

    def on_save():
        description = text_entry.get("1.0", tk.END).strip()
        if not description:
            messagebox.showwarning("Empty", "Please enter a description.", parent=win)
            return
        try:
            save_entry(description)
        except Exception as e:
            messagebox.showerror("Error", f"Could not save:\n{e}", parent=win)
            return
        win.destroy()

    def on_skip():
        win.destroy()

    btn_frame = tk.Frame(frame)
    btn_frame.pack(fill=tk.X)

    skip_btn = tk.Button(
        btn_frame, text="Skip", width=10, command=on_skip, font=("Segoe UI", 9)
    )
    skip_btn.pack(side=tk.LEFT)

    save_btn = tk.Button(
        btn_frame,
        text="Save",
        width=10,
        command=on_save,
        font=("Segoe UI", 9, "bold"),
        bg="#2563eb",
        fg="white",
    )
    save_btn.pack(side=tk.RIGHT)

    win.bind("<Return>", lambda e: on_save())
    win.bind("<Escape>", lambda e: on_skip())

    win.grab_set()
    win.wait_window()

"""Add or remove TinyTimeTracker from Windows startup."""
import os
import sys
import argparse

def get_startup_folder():
    return os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu", "Programs", "Startup")

def get_shortcut_path():
    return os.path.join(get_startup_folder(), "TinyTimeTracker.lnk")

def get_exe_path():
    dist_exe = os.path.join(os.path.dirname(__file__), "dist", "TinyTimeTracker", "TinyTimeTracker.exe")
    if os.path.exists(dist_exe):
        return os.path.abspath(dist_exe)
    return None

def create_shortcut(target, shortcut_path):
    try:
        from win32com.client import Dispatch
    except ImportError:
        # Fallback: use PowerShell to create the shortcut
        import subprocess
        ps_cmd = f'''
$ws = New-Object -ComObject WScript.Shell
$s = $ws.CreateShortcut("{shortcut_path}")
$s.TargetPath = "{target}"
$s.WorkingDirectory = "{os.path.dirname(target)}"
$s.Description = "Tiny Time Tracker"
$s.Save()
'''
        subprocess.run(["powershell", "-Command", ps_cmd], check=True)
        return

    shell = Dispatch("WScript.Shell")
    shortcut = shell.CreateShortcut(shortcut_path)
    shortcut.TargetPath = target
    shortcut.WorkingDirectory = os.path.dirname(target)
    shortcut.Description = "Tiny Time Tracker"
    shortcut.save()

def install():
    exe = get_exe_path()
    if not exe:
        print("ERROR: TinyTimeTracker.exe not found. Run build.py first.")
        sys.exit(1)

    shortcut = get_shortcut_path()
    create_shortcut(exe, shortcut)
    print(f"Startup shortcut created: {shortcut}")
    print(f"Points to: {exe}")
    print("TinyTimeTracker will now start automatically on login.")

def uninstall():
    shortcut = get_shortcut_path()
    if os.path.exists(shortcut):
        os.remove(shortcut)
        print(f"Removed startup shortcut: {shortcut}")
    else:
        print("No startup shortcut found.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Manage TinyTimeTracker Windows startup")
    parser.add_argument("action", choices=["install", "uninstall"],
                        help="install = add to startup, uninstall = remove from startup")
    args = parser.parse_args()

    if args.action == "install":
        install()
    else:
        uninstall()

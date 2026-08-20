"""Build the tray app into a single-folder executable using PyInstaller."""
import PyInstaller.__main__
import shutil
import os

DIST_DIR = os.path.join(os.path.dirname(__file__), "dist", "TinyTimeTracker")

# Bundle the web UI so "Launch Web UI" works from the frozen exe.
templates_data = f"web_ui{os.sep}templates{os.pathsep}web_ui{os.sep}templates"

PyInstaller.__main__.run([
    "tray_app/main.py",
    "--name=TinyTimeTracker",
    "--noconsole",
    "--onedir",
    "--clean",
    "--noconfirm",
    "--add-data", templates_data,
    # uvicorn imports these loop/protocol/lifespan modules dynamically at runtime.
    "--hidden-import", "uvicorn.logging",
    "--hidden-import", "uvicorn.loops",
    "--hidden-import", "uvicorn.loops.auto",
    "--hidden-import", "uvicorn.loops.asyncio",
    "--hidden-import", "uvicorn.protocols",
    "--hidden-import", "uvicorn.protocols.http",
    "--hidden-import", "uvicorn.protocols.http.auto",
    "--hidden-import", "uvicorn.protocols.http.h11_impl",
    "--hidden-import", "uvicorn.protocols.websockets",
    "--hidden-import", "uvicorn.protocols.websockets.auto",
    "--hidden-import", "uvicorn.lifespan",
    "--hidden-import", "uvicorn.lifespan.on",
    "--hidden-import", "uvicorn.lifespan.off",
])

# Copy .env.example as a template next to the exe
example = os.path.join(os.path.dirname(__file__), ".env.example")
if os.path.exists(example):
    shutil.copy2(example, os.path.join(DIST_DIR, ".env.example"))

# Copy .env if it exists
dotenv = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(dotenv):
    shutil.copy2(dotenv, os.path.join(DIST_DIR, ".env"))

print()
print("=" * 50)
print("Build complete!")
print(f"Output: {DIST_DIR}")
print()
print("To run: dist\\TinyTimeTracker\\TinyTimeTracker.exe")
print("Make sure .env is in the same folder as the exe.")
print("=" * 50)

"""Launch the built-in web UI: start the FastAPI server (if needed) and open a browser."""
import socket
import threading
import webbrowser

from tray_app.config import WEB_HOST, WEB_PORT

_server_thread = None
_server_lock = threading.Lock()


def _port_open(host, port):
    """Return True if something is already listening on host:port."""
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False


def _run_server(on_error):
    try:
        import uvicorn
        from web_ui.main import app

        config = uvicorn.Config(app=app, host=WEB_HOST, port=WEB_PORT, log_level="info")
        uvicorn.Server(config).run()
    except Exception as exc:  # surface import/startup errors to the caller
        if on_error is not None:
            on_error(exc)


def launch_web_ui(on_error=None):
    """Start the web UI server in a background thread and open it in the browser."""
    global _server_thread

    url = f"http://{WEB_HOST}:{WEB_PORT}"

    with _server_lock:
        if _server_thread is None or not _server_thread.is_alive():
            # If a server is already running on the port (e.g. `python -m web_ui.main`),
            # reuse it instead of starting a second one that would fail to bind.
            if not _port_open(WEB_HOST, WEB_PORT):
                _server_thread = threading.Thread(
                    target=_run_server,
                    args=(on_error,),
                    name="webui-server",
                    daemon=True,
                )
                _server_thread.start()

    webbrowser.open(url)

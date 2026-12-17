"""Shared test helpers for temporary plugin resources."""

from pathlib import Path

from disco2.core import App


def prepare_test_log_file(plugin_dir: str, plugin_name: str) -> Path:
    """Create the temporary log directory and file used by a test application."""
    logs_dir = Path(plugin_dir) / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = logs_dir / f"{plugin_name}.log"
    log_path.touch(exist_ok=True)
    return log_path


def stop_test_app(app: App) -> None:
    """Flush and join the logging server before test directories are removed."""
    logging_server = app.logging_server
    logging_server.shutdown()
    app.stop()

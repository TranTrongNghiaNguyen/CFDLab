"""Polling hot reload for portable terminal operation."""

from __future__ import annotations

from pathlib import Path
import threading
import time

from .config import ProjectConfig, load_project_config
from .engine import OrchestrationEngine, RunReport


class ProjectWatcher:
    """Reloads a saved TOML project without restarting the CLI process."""

    def __init__(self, config: ProjectConfig) -> None:
        self.config = config
        self.path: Path = config.path
        self.engine = OrchestrationEngine(config.parameters, config.backends, config.stages, graph=config.graph, project_root=config.path.parent)
        self._modified_at = self.path.stat().st_mtime_ns
        # Background hot reload and typed REPL commands drive the same engine,
        # so they must never touch it at the same time.
        self.lock = threading.RLock()

    def poll_once(self) -> RunReport | None:
        with self.lock:
            modified_at = self.path.stat().st_mtime_ns
            if modified_at == self._modified_at:
                return None
            self.config = load_project_config(self.path)
            self.engine.replace_project(self.config.parameters, self.config.backends, self.config.stages, self.config.graph)
            self._modified_at = modified_at
            return self.engine.run_dirty()

    def mark_saved(self) -> None:
        """Record the current file mtime so a save does not trigger a reload."""

        with self.lock:
            self._modified_at = self.path.stat().st_mtime_ns

    def watch(self, interval: float = 0.5):
        while True:
            report = self.poll_once()
            if report is not None:
                yield report
            time.sleep(interval)


class AutoReloader:
    """Watch the project file in the background while the user keeps typing.

    A saved edit to the ``.toml`` file re-runs the affected stages without the
    user asking for it, which is what makes the terminal session behave like a
    live Workbench project rather than a one-shot script.
    """

    def __init__(self, watcher: ProjectWatcher, interval: float = 0.5) -> None:
        self._watcher = watcher
        self._interval = interval
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._reports: list[RunReport] = []
        self._errors: list[str] = []
        self._reports_lock = threading.Lock()

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        if self.running:
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, name="cfdlab-autoreload", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        thread = self._thread
        if thread is not None:
            thread.join(timeout=self._interval * 4)
        self._thread = None

    def drain(self) -> tuple[list[RunReport], list[str]]:
        """Hand over everything the background thread produced since last call."""

        with self._reports_lock:
            reports = self._reports
            errors = self._errors
            self._reports = []
            self._errors = []
        return reports, errors

    def _loop(self) -> None:
        while not self._stop.is_set():
            try:
                report = self._watcher.poll_once()
            except FileNotFoundError:
                # The editor may briefly remove the file while saving.
                report = None
            except Exception as error:  # keep the REPL alive on a bad edit
                with self._reports_lock:
                    self._errors.append(str(error))
                report = None
            if report is not None:
                with self._reports_lock:
                    self._reports.append(report)
            self._stop.wait(self._interval)

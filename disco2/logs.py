# -*- coding: utf-8 -*-
"""
logs.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-17

Purpose: Example background worker with integrated logging.

Demonstrates how to create background worker threads using ThBaseObject
and LoggingComponentMixin for thread-safe logging operations. Serves as
a template for implementing custom background processing tasks.
"""

# #[Modules]###################################################################
import threading
import time
from typing import Optional

from disco2.core import App

from .jsktoolbox.basetool import ThBaseObject
from .jsktoolbox.edmctool.logs2 import LoggingComponentMixin, LoggingServer


# #[Classes]###################################################################
class LogsBackgroundWorker(ThBaseObject, LoggingComponentMixin):
    """Logs background worker class.

    This is example implementation of a background worker that processes log messages
    in a separate thread. It demonstrates how to integrate logging capabilities into
    a threaded worker using the LoggingComponentMixin.
    """

    _worker_id: int = 0
    _thread: Optional[threading.Thread] = None

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        app: App,
        worker_id: int,
        interval: float = 0.5,
    ) -> None:
        """Initialise the background worker and bind logging.

        ### Arguments:
        * app: App - Application instance providing logging server and configuration.
        * worker_id: int - Unique identifier for this worker.
        * interval: float - Sleep duration between iterations in seconds. Defaults to 0.5.
        """
        self._worker_id = worker_id
        self.sleep_period = interval
        self._stop_event = threading.Event()
        self._thread = None
        self._debug = app.debug
        self.attach_logger(app.logging_server, name=f"Worker-{worker_id}")

    # #[PUBLIC METHODS]####################################################################
    def start(self) -> None:
        """Start the worker loop in a dedicated thread."""
        if self._thread and self._thread.is_alive():
            return

        self.logger.message_info = f"Starting background worker {self._worker_id}"
        self._thread = threading.Thread(
            target=self._run_loop, name=f"WorkerThread-{self._worker_id}", daemon=False
        )
        self._thread.start()

    def stop(self) -> None:
        """Signal the worker loop to stop and wait for completion."""
        if self._stop_event:
            self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5.0)
            self.logger.message_info = f"Worker {self._worker_id} stopped"

    # #[PROTECTED METHODS]#################################################################
    def _run_loop(self) -> None:
        """Execute the worker loop until the stop event is triggered."""
        iteration = 0
        while self._stop_event and not self._stop_event.is_set():
            iteration += 1
            self.logger.message_debug = (
                f"Worker {self._worker_id} iteration {iteration}"
            )
            if iteration % 7 == 0:
                self.logger.message_notice = (
                    f"Worker {self._worker_id} produced checkpoint {iteration}"
                )
            if iteration % 11 == 0:
                self.logger.message_warning = (
                    f"Worker {self._worker_id} approaching load limit"
                )
            time.sleep(self.sleep_period)


# #[EOF]#######################################################################

# -*- coding: utf-8 -*-
"""
widgets.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-09

Purpose: GUI Mixins for Message-Driven Architecture (v2).
Provides Tkinter-integrated asynchronous communication mixins.
"""

from inspect import currentframe
from typing import Optional, Any, Callable, Union
from queue import Queue

import tkinter as tk
import queue
import time
import uuid

from disco2.jsktoolbox.raisetool import Raise
from disco2.comm.messages import DiscoMessage, DbQueryMessage, DbResponseMessage
from disco2.comm.mixins import (
    QueryableMixin,
    MessageConsumerMixin,
    MessageProducerMixin,
)
from disco2.jsktoolbox.queuetool import MessageQueue


class TkQueryableMixin(QueryableMixin):
    """Tkinter-compatible Queryable Mixin.

    Provides asynchronous query capability that doesn't block the UI thread.
    Uses 'after' callbacks to poll for response.
    """

    # #[PUBLIC METHODS]####################################################################

    def query_database_async(
        self,
        query_object: Any,
        callback: Callable[[Optional[DbResponseMessage]], None],
        timeout: float = 5.0,
        widget: Optional[tk.Widget] = None,
    ) -> None:
        """Send an asynchronous query to the database.

        ### Arguments:
        * query_object: Any - The DTO describing the query.
        * callback: Callable - Function to call with the response (or None on timeout).
        * timeout: float - Max wait time in seconds.
        * widget: tk.Widget - Widget instance to schedule 'after' callbacks on.
                             If not provided, self is assumed to be a Widget.
        """
        if widget is None:
            if isinstance(self, tk.Widget):
                widget = self
            else:
                raise Raise.error(
                    "Widget instance required for async callbacks",
                    ValueError,
                    self._c_name,
                    currentframe(),
                )

        # Create private reply queue
        reply_queue = MessageQueue()

        # Send query
        msg = DbQueryMessage(query_object=query_object, reply_queue=reply_queue)
        try:
            self.send_to_dispatcher(msg)
        except Exception as e:
            # If dispatch fails, callback immediately with error?
            # Or log and return.
            return

        # Start polling
        start_time = time.time()
        self._poll_response(reply_queue, callback, start_time, timeout, widget)

    # #[PRIVATE METHODS]###################################################################

    def _poll_response(
        self,
        queue_var: MessageQueue,
        callback: Callable,
        start_time: float,
        timeout: float,
        widget: tk.Widget,
    ) -> None:
        """Internal polling loop."""
        try:
            # Check for response (non-blocking)
            response = queue_var.get(timeout=0)
            # Got it!
            if isinstance(response, DbResponseMessage):
                callback(response)
            else:
                callback(None)  # Should not happen
            return
        except queue.Empty:
            pass

        # Check timeout
        if time.time() - start_time > timeout:
            callback(None)  # Timeout
            return

        # Schedule next check (50ms)
        widget.after(
            50,
            lambda: self._poll_response(
                queue_var, callback, start_time, timeout, widget
            ),
        )


class TkConsumerMixin(MessageConsumerMixin):
    """Tkinter-compatible Consumer Mixin.

    Polls the input queue periodically using 'after' to process incoming messages
    on the main UI thread.
    """

    # #[PUBLIC METHODS]####################################################################

    def start_polling(
        self, widget: Optional[tk.Widget] = None, interval_ms: int = 100
    ) -> None:
        """Start polling the input queue.

        ### Arguments:
        * widget: tk.Widget - Widget to schedule callbacks on.
        * interval_ms: int - Polling interval in milliseconds.
        """
        if widget is None:
            if isinstance(self, tk.Widget):
                widget = self
            else:
                raise Raise.error(
                    "Widget instance required for polling",
                    ValueError,
                    self._c_name,
                    currentframe(),
                )

        self._poll_input_queue(widget, interval_ms)

    # #[PRIVATE METHODS]###################################################################

    def _poll_input_queue(self, widget: tk.Widget, interval_ms: int) -> None:
        """Internal message processing loop."""
        try:
            # Process all available messages (batch) or just one?
            # Processing all might block UI if too many.
            # Let's process up to 10 per tick.
            for _ in range(10):
                msg = self.input_queue.get(timeout=0)
                self.process_message(msg)
        except queue.Empty:
            pass
        except Exception:
            # Log error but don't crash UI
            pass

        # Schedule next check
        widget.after(interval_ms, lambda: self._poll_input_queue(widget, interval_ms))


# #[EOF]#############################################################################

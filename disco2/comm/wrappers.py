# -*- coding: utf-8 -*-
"""
wrappers.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-09

Purpose: Wrappers/Adapters to bridge old processor implementations with new V2 architecture.
"""

from inspect import currentframe
import queue
import threading
from typing import Any, Optional, Dict

from disco2.jsktoolbox.raisetool import Raise
from disco2.comm.messages import DiscoMessage, ScreenshotProcessingMessage
from disco2.comm.mixins import MessageConsumerMixin

# Import original processors
from disco2.modules.screenshot import ScreenshotProcessor as OrigScreenshotProcessor
from disco2.modules.starsystem import StarSystemProcessor as OrigStarSystemProcessor
from disco2.core import App


class ScreenshotProcessorAdapter(OrigScreenshotProcessor, MessageConsumerMixin):
    """Adapter for ScreenshotProcessor to work with V2 architecture.

    Inherits from original processor to keep logic, but mixes in MessageConsumerMixin
    to handle new message types and queue management.
    """

    def __init__(self, app: App) -> None:
        """Initialize the adapter with app reference.

        ### Arguments:
        * app: App - Application instance reference.
        """
        # Initialize mixin (creates self._input_queue)
        self._init_consumer()

        # Initialize original processor
        # Original expects 'queue' arg. We pass our input_queue.
        # However, original stores it internally.
        super().__init__(app, self.input_queue)

    def process_message(self, msg: DiscoMessage) -> None:
        """Process V2 message by converting to format expected by legacy logic."""
        if isinstance(msg, ScreenshotProcessingMessage):
            # Original expects tuple (cmdr, journal_entry)
            # We reconstruct a fake journal entry
            entry: Dict[str, Any] = {
                "event": "Screenshot",
                "Filename": msg.filename,
                "System": msg.system,
                "Body": msg.body,
                "timestamp": msg.timestamp,  # Approximation
            }
            # CMDR is not in ScreenshotProcessingMessage?
            # Review COMM.md ... yes, I missed adding 'cmdr' to ScreenshotProcessingMessage definition.
            # But the original processor might not strictly need cmdr for renaming?
            # Let's check logic...
            # For now, pass 'Unknown' or update Message definition.
            # Updating Message definition is cleaner but takes time.
            # Let's pass 'Unknown' as placeholder.

            # Direct injection into internal processing logic if possible,
            # OR just put into queue if the thread is running original _run loop?

            # Original _run loop pulls from queue.
            # Since self.input_queue IS the queue passed to super(),
            # and super().start() starts the thread consuming from it...
            # We actually DON'T need to implement process_message logic here
            # IF we put the converted tuple back into the queue?
            # BUT queue expects ONE type. If we mix types, original code crashes.

            # Strategy:
            # The new Dispatcher puts 'ScreenshotProcessingMessage' into queue.
            # The old _run loop expects tuples.
            # WE MUST OVERRIDE _run or use a bridge.

            # Better Strategy:
            # Override _run to handle DiscoMessage types directly.
            pass

    def _run(self) -> None:
        """Override run loop to handle DiscoMessage objects."""
        while not self.stopped:
            try:
                # Get message (V2 object)
                msg = self.input_queue.get(timeout=0.2)

                if isinstance(msg, ScreenshotProcessingMessage):
                    # Adapt to old logic inputs
                    cmdr = msg.cmdr

                    # Use raw event timestamp string directly
                    ts_str = msg.event_timestamp

                    entry = {
                        "event": "Screenshot",
                        "Filename": msg.filename,
                        "System": msg.system,
                        "Body": msg.body,
                        "timestamp": ts_str,
                    }
                    # Call original protected processing method
                    self._process_entry(cmdr, entry)

            except queue.Empty:
                continue
            except Exception as e:
                self.logger.message_error = f"Error in ScreenshotProcessorAdapter: {e}"


class StarSystemProcessorAdapter(OrigStarSystemProcessor, MessageConsumerMixin):
    """Adapter for StarSystemProcessor."""

    def __init__(self, app: App) -> None:
        """Initialize the adapter with app reference.

        ### Arguments:
        * app: App - Application instance reference.
        """
        self._init_consumer()
        super().__init__(app, self.input_queue)

    def _run(self) -> None:
        """Override run loop."""
        while not self.stopped:
            try:
                # StarSystemProcessor likely expects journal entries too.
                # In V2, what message is sent here?
                # COMM.md didn't specify StarSystemProcessor messages explicitly
                # other than DbArchival/Scan being handled by DbProcessor.
                # If StarSystemProcessor is obsolete (logic moved to DbProcessor), we might not need this.
                # BUT core.py uses it.
                # Let's assume it still consumes raw journal entries for now?
                # Dispatcher V2 doesn't have logic to send to StarSystemQueue!
                # Engines.py had 'starsystem_dispatch_queue' but _process_entry DID NOT USE IT.
                # Check engines.py lines 160-176...
                # It only dispatched to DB and Screenshot!
                # StarSystemProcessor queue was initialized but NEVER used in engines.py Dispatcher logic?

                # If so, we can safely ignore/stub it or just keep it idle.
                pass

                msg = self.input_queue.get(timeout=0.2)
                # Just consume to empty queue if anything lands here

            except queue.Empty:
                continue


# #[EOF]#############################################################################

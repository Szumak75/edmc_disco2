#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
journal_importer.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 22.03.2025, 13:28:21

Purpose: Script for importing journal entries from STDIN to database
"""


import os
import sys
import json
from pathlib import Path
import time

# Add project root to Python path
project_root: Path = Path(__file__).parent.parent
print(project_root)
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.keys import EDKeys, EDEventNames, EDMCEventFilter
from disco2.core import App
from disco2.comm.db_processor import DbProcessor
from disco2.comm.messages import DbArchivalMessage


class JournalImporter(LoggingComponentMixin):
    """Class for importing journal entries from STDIN to database."""

    app: App = None  # type: ignore
    db_processor: DbProcessor = None  # type: ignore

    def __init__(self) -> None:
        """Initialize the JournalImporter."""
        self.app = App()
        self.app.debug = True
        self.app.plugin_dir = str(project_root)
        self.app.logger_engine_config.Console.levels = "DEBUG"
        self.app.commit()
        self.app.start()

        self.attach_logger(server=self.app.logging_server, name="JournalImporter")

        # Initialize DbProcessor
        db_path = os.path.join(self.app.plugin_dir, "data", "disco2_star_system.db")
        self.db_processor = DbProcessor(app=self.app, db_path=db_path)
        self.db_processor.start()

        self.logger.message_debug = "JournalImporter initialized."
        time.sleep(1)  # Give some time for logger to initialize

    def run(self) -> None:
        """Run the journal importer."""
        try:
            for line in sys.stdin:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                    if entry.get(EDKeys.EVENT) in EDMCEventFilter.unwanted_event_filter:
                        continue
                    self.process_entry(entry)
                except json.JSONDecodeError as e:
                    self.logger.message_error = f"Failed to decode JSON: {e}"
        finally:
            self.db_processor.stop()

    def process_entry(self, entry: dict) -> None:
        """Process a single journal entry.

        ### Arguments:
        * entry: dict - The journal entry to process.
        """
        # Send to DB Processor via queue
        msg = DbArchivalMessage(data=entry)
        self.db_processor.input_queue.put(msg)

        # Log what we are doing
        if (
            entry.get(EDKeys.EVENT)
            in EDMCEventFilter.star_system_data_container_event_filter
        ):
            self.logger.message_info = (
                f"StarSystem Event sent to DB: {entry.get(EDKeys.EVENT)}"
            )

        if entry.get(EDKeys.EVENT) in EDMCEventFilter.jump_and_scan_event_filter:
            self.logger.message_info = (
                f"Jump/Scan Event sent to DB: {entry.get(EDKeys.EVENT)}"
            )


if __name__ == "__main__":
    importer = JournalImporter()
    importer.run()
    time.sleep(10)  # Allow logger to flush
    sys.exit(0)

# #[EOF]#######################################################################

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
journal_importer.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 22.03.2025, 13:28:21

Purpose: Script for importing journal entries from STDIN to database
"""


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
from disco2.database import DbManagerStarSystem


class JournalImporter(LoggingComponentMixin):
    """Class for importing journal entries from STDIN to database."""

    app: App = None  # type: ignore
    db_manager: DbManagerStarSystem = None  # type: ignore

    def __init__(self) -> None:
        """Initialize the JournalImporter."""
        self.app = App()
        self.app.debug = True
        self.app.plugin_dir = str(project_root)
        self.app.logger_engine_config.Console.levels = "DEBUG"
        self.app.commit()
        self.app.start()

        self.attach_logger(server=self.app.logging_server, name="JournalImporter")
        self.db_manager = DbManagerStarSystem(app=self.app)
        self.logger.message_debug = "JournalImporter initialized."
        time.sleep(1)  # Give some time for logger to initialize

    def run(self) -> None:
        """Run the journal importer."""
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

    def process_entry(self, entry: dict) -> None:
        """Process a single journal entry.

        ### Arguments:
        * entry: dict - The journal entry to process.
        """
        # Update Star System data container
        if (
            entry.get(EDKeys.EVENT)
            in EDMCEventFilter.star_system_data_container_event_filter
        ):
            self.logger.message_info = f"StarSystem Event: {entry.get(EDKeys.EVENT)}"
            self.db_manager.star_system_data_update(entry)

        # Placeholder for actual database insertion logic
        if entry.get(EDKeys.EVENT) in EDMCEventFilter.jump_and_scan_event_filter:
            self.logger.message_info = f"--------------------------------"
            # FSDTarget
            if entry.get(EDKeys.EVENT) == EDEventNames.FSD_TARGET:
                name = entry.get(EDKeys.NAME, "Unknown")
                system_address = entry.get(EDKeys.SYSTEM_ADDRESS, 0)
                star_class = entry.get(EDKeys.STAR_CLASS, "Unknown")
                timestamp = entry.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"FSD Target: Name={name}, SystemAddress={system_address}, StarClass={star_class}, Timestamp={timestamp}"
                # Here you would insert or update the star system in the database
                self.db_manager.star_system_event_update(entry)
            # CarrierJumpRequest
            elif entry.get(EDKeys.EVENT) == EDEventNames.CARRIER_JUMP_REQUEST:
                carrier_id = entry.get(EDKeys.CARRIER_ID, "Unknown")
                system_name = entry.get(EDKeys.SYSTEM_NAME, "Unknown")
                system_address = entry.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = entry.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"Carrier Jump Request: CarrierID={carrier_id}, Name={system_name}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the star system in the database
                self.db_manager.star_system_event_update(entry)
            # CarrierJump
            elif entry.get(EDKeys.EVENT) == EDEventNames.CARRIER_JUMP:
                carrier_id = entry.get(EDKeys.CARRIER_ID, "Unknown")
                star_system = entry.get(EDKeys.STAR_SYSTEM, "Unknown")
                system_address = entry.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = entry.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"Carrier Jump: CarrierID={carrier_id}, Name={star_system}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the star system in the database
                self.db_manager.star_system_event_update(entry)
            # FSDJump
            elif entry.get(EDKeys.EVENT) == EDEventNames.FSD_JUMP:
                star_system = entry.get(EDKeys.STAR_SYSTEM, "Unknown")
                system_address = entry.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = entry.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"FSD Jump: Name={star_system}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the star system in the database
                self.db_manager.star_system_event_update(entry)
            # FSSDiscoveryScan
            elif entry.get(EDKeys.EVENT) == EDEventNames.FSS_DISCOVERY_SCAN:
                system_name = entry.get(EDKeys.SYSTEM_NAME, "Unknown")
                system_address = entry.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = entry.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"FSD Discovery Scan: SystemName={system_name}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.db_manager.star_system_event_update(entry)
            # Scan
            elif entry.get(EDKeys.EVENT) == EDEventNames.SCAN:
                body_name = entry.get(EDKeys.BODY_NAME, "Unknown")
                system_address = entry.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = entry.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"Scan: BodyName={body_name}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.db_manager.star_system_event_update(entry)
            # ScanBaryCentre
            elif entry.get(EDKeys.EVENT) == EDEventNames.SCAN_BARY_CENTRE:
                star_system = entry.get(EDKeys.STAR_SYSTEM, "Unknown")
                system_address = entry.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = entry.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"ScanBaryCentre: StarSystem={star_system}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.db_manager.star_system_event_update(entry)
        # Body Signals and Codexes
        elif entry.get(EDKeys.EVENT) in EDMCEventFilter.body_signals_event_filter:
            # FSSBodySignals (signals)
            if entry.get(EDKeys.EVENT) == EDEventNames.FSS_BODY_SIGNALS:
                body_name = entry.get(EDKeys.BODY_NAME, "Unknown")
                system_address = entry.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = entry.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"FSSBodySignals: BodyName={body_name}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.db_manager.star_system_signals_update(entry)
            # SAASignalsFound (signals, genuses)
            elif entry.get(EDKeys.EVENT) == EDEventNames.SAA_SIGNALS_FOUND:
                body_name = entry.get(EDKeys.BODY_NAME, "Unknown")
                system_address = entry.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = entry.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"SAASignalsFound: BodyName={body_name}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.db_manager.star_system_signals_update(entry)
            # CodexEntry (codexes)
            elif entry.get(EDKeys.EVENT) == EDEventNames.CODEX_ENTRY:
                codex_name = entry.get(EDKeys.NAME, "Unknown")
                timestamp = entry.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = (
                    f"CodexEntry: Name={codex_name}, Timestamp={timestamp}"
                )
                # Here you would insert or update the body in the database
                self.db_manager.star_system_codex_update(entry)
            # ScanOrganic (genus scan)
            elif entry.get(EDKeys.EVENT) == EDEventNames.SCAN_ORGANIC:
                body_id = entry.get(EDKeys.BODY, "Unknown")
                system_address = entry.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = entry.get(EDKeys.TIMESTAMP, "")
                scan_type = entry.get(EDKeys.SCAN_TYPE, "Unknown")
                self.logger.message_info = f"ScanOrganic: ScanType={scan_type}, BodyID={body_id}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.db_manager.star_system_event_scan_organic_update(entry)


if __name__ == "__main__":
    importer = JournalImporter()
    importer.run()
    time.sleep(10)  # Allow logger to flush
    sys.exit(0)

# #[EOF]#######################################################################

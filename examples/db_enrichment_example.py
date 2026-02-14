#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
db_enrichment_example.py

Example demonstrating StarSystem enrichment with database data.
Shows how Disco2 automatically enriches JumpToStarSystem and CurrentStarSystem
objects with star_class, body_count, and scanned_body_count from database.
"""

from disco2.core import App, Disco2
from disco2.data import JumpToStarSystem, CurrentStarSystem
from disco2.comm.messages import LocationMessage, RawJournalMessage
from disco2.config import Configuration
import time

# Initialize application
app = App()
app.plugin_dir = "/tmp/example_plugin"
app.commit()
app.start()

# Initialize configuration
config = Configuration(app)

# Initialize Disco2
disco = Disco2(app=app, config=config)
disco.plugin_start()

# Example 1: FSD Jump Event
print("=== Example 1: FSD Jump ===")

# Simulate FSD Jump journal entry
fsd_jump_entry = {
    "event": "FSDJump",
    "StarSystem": "Sol",
    "SystemAddress": 10477373803,
    "StarPos": [0.0, 0.0, 0.0],
    "StarClass": "G",
    "BodyCount": 9,
    "timestamp": "2026-02-13T22:00:00Z"
}

# Create and send RawJournalMessage
msg = RawJournalMessage(
    cmdr="Example Commander",
    is_beta=False,
    raw_data=fsd_jump_entry
)

# Send to InputDispatcher
disco._dispatcher.input_dispatcher.input_queue.put(msg)

# Wait for processing
time.sleep(2)

print(f"Current system: {disco._Disco2__current_star_system.star_system}")
print(f"Star class: {disco._Disco2__current_star_system.star_class}")
print(f"Body count: {disco._Disco2__current_star_system.body_count}")
print(f"Scanned bodies: {disco._Disco2__current_star_system.scanned_body_count}")
print(f"Is fuel scoopable: {disco._Disco2__current_star_system.is_fuel_scoopable}")

# Example 2: Manual Enrichment
print("\n=== Example 2: Manual Enrichment ===")

# Create StarSystem object
star_system = CurrentStarSystem()
star_system.star_system = "Alpha Centauri"
star_system.system_address = 123456789

print(f"Before enrichment:")
print(f"  star_class: {star_system.star_class}")
print(f"  body_count: {star_system.body_count}")
print(f"  scanned_body_count: {star_system.scanned_body_count}")

# Enrich with DB data (internal method, normally automatic)
disco._Disco2__enrich_star_system_from_db(star_system)

print(f"\nAfter enrichment:")
print(f"  star_class: {star_system.star_class}")
print(f"  body_count: {star_system.body_count}")
print(f"  scanned_body_count: {star_system.scanned_body_count}")

# Cleanup
disco.plugin_stop()

print("\n=== How It Works ===")
print("""
1. Journal event arrives (e.g., FSDJump)
2. InputDispatcher creates JumpToStarSystem with basic data
3. LocationMessage sent to OutputDispatcher
4. Disco2.__output_listener receives message
5. Automatically calls __enrich_star_system_from_db()
6. DbQueryMessage sent to DbProcessor with system_address
7. DbProcessor queries database:
   - star_class from TSystem.star_class
   - body_count from TSystem.body_count
   - scanned_body_count calculated from:
     * Count TBody records with TBodyFeatures
     * WHERE features.star_type IS NOT NULL
     * OR features.body_type == "Planet"
8. DbResponseMessage returns enriched data
9. StarSystem object updated with DB values
10. __update_location() processes enriched data

Key Points:
- Uses system_address (unique) instead of name
- Request-Reply pattern with 3-second timeout
- Automatic for JumpToStarSystem and CurrentStarSystem
- Graceful fallback on timeout or missing data
- scanned_body_count counts stars and planets only
""")

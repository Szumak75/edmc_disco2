#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
starsystem_usage.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-21

Purpose: Example usage of TStarSystem entity with Pony ORM.
"""

# Setup pony312 module aliases - MUST be done before any pony imports
import sys
from pathlib import Path

# Add project root to Python path
project_root: Path = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import disco2.pony312

sys.modules["pony"] = disco2.pony312

import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

sys.modules["pony.orm"] = disco2.pony312.orm
sys.modules["pony.orm.dbproviders"] = disco2.pony312.orm.dbproviders

from disco2.pony312.orm import Database, db_session, select
from disco2.models import define_entities_star_system

# Initialize database
db = Database()

# Define entities
TStarSystem, TStarSystemFeature, TBody = define_entities_star_system(db)

# Bind to in-memory SQLite database for testing
db.bind(provider="sqlite", filename=":memory:", create_db=True)
db.generate_mapping(create_tables=True)


# #[Example 1: Create new star system]#########################################


@db_session
def example_create_system():
    """Create a new star system."""
    print("\n=== Example 1: Create new star system ===")

    # Create system
    sol = TStarSystem(
        systemaddress=10477373803,
        name="Sol",
        pos_x=0.0,
        pos_y=0.0,
        pos_z=0.0,
        bodycount=42,
        nonbodycount=8,
    )

    print(f"Created: {sol}")
    print(f"Position: {sol.starpos}")
    print(f"Total bodies: {sol.total_bodies}")


# #[Example 2: Update from event data]#########################################


@db_session
def example_update_from_event():
    """Update system from Elite Dangerous journal event."""
    print("\n=== Example 2: Update from event data ===")

    # Simulated FSD Jump event
    event = {
        "event": "FSDJump",
        "StarSystem": "Shinrarta Dezhra",
        "SystemAddress": 3932277478106,
        "StarPos": [55.71875, 17.59375, 27.15625],
        "BodyCount": 15,
        "NonBodyCount": 3,
    }

    # Create or get existing system
    system = TStarSystem.get(systemaddress=event["SystemAddress"])
    if not system:
        system = TStarSystem(
            systemaddress=event["SystemAddress"],
            name=event["StarSystem"],
            pos_x=0.0,
            pos_y=0.0,
            pos_z=0.0,
        )

    # Update from event
    if system.update_from_event(event):
        print(f"Updated: {system}")
        print(f"Position: {system.starpos}")
    else:
        print("Failed to update system")


# #[Example 3: Query systems]##################################################


@db_session
def example_query_systems():
    """Query star systems using Pony ORM."""
    print("\n=== Example 3: Query systems ===")

    # Find system by name
    sol = TStarSystem.get(name="Sol")
    if sol:
        print(f"Found by name: {sol}")

    # Find systems within distance from origin
    max_distance = 100.0
    nearby_systems = select(
        s
        for s in TStarSystem
        if (s.pos_x**2 + s.pos_y**2 + s.pos_z**2) ** 0.5 <= max_distance
    )[:]

    print(f"\nSystems within {max_distance}ly of origin: {len(nearby_systems)}")
    for system in nearby_systems:
        distance = (system.pos_x**2 + system.pos_y**2 + system.pos_z**2) ** 0.5
        print(f"  {system.name}: {distance:.2f}ly")


# #[Example 4: Work with features]#############################################


@db_session
def example_system_features():
    """Add and query system features."""
    print("\n=== Example 4: Work with system features ===")

    # Get Sol system
    sol = TStarSystem.get(name="Sol")
    if not sol:
        print("Sol system not found")
        return

    # Add features
    TStarSystemFeature(system=sol, feature="Tourist Beacon")
    TStarSystemFeature(system=sol, feature="Engineer Base")
    TStarSystemFeature(system=sol, feature="Permit Required")

    print(f"Features in {sol.name}:")
    for feature in sol.features:
        print(f"  - {feature.feature}")

    # Query systems by feature
    permit_systems = select(
        s for s in TStarSystem for f in s.features if f.feature == "Permit Required"
    )[:]

    print(f"\nPermit-required systems: {len(permit_systems)}")


# #[Example 5: Set star position]##############################################


@db_session
def example_set_position():
    """Set star position using helper method."""
    print("\n=== Example 5: Set star position ===")

    # Create test system
    test_system = TStarSystem(
        systemaddress=123456789,
        name="Test System",
        pos_x=0.0,
        pos_y=0.0,
        pos_z=0.0,
    )

    print(f"Initial position: {test_system.starpos}")

    # Update position using method
    test_system.set_starpos(100.5, -50.25, 75.0)

    print(f"Updated position: {test_system.starpos}")


# #[Example 6: Property usage in queries]######################################


@db_session
def example_property_in_query():
    """Use computed properties in queries."""
    print("\n=== Example 6: Property usage in queries ===")

    # Find systems with many bodies
    busy_systems = select(s for s in TStarSystem if s.total_bodies > 40)[:]

    print(f"Systems with >40 total bodies: {len(busy_systems)}")
    for system in busy_systems:
        print(f"  {system.name}: {system.total_bodies} bodies")


# #[Main execution]############################################################


if __name__ == "__main__":
    print("TStarSystem Entity - Pony ORM Examples")
    print("=" * 50)

    try:
        example_create_system()
        example_update_from_event()
        example_query_systems()
        example_system_features()
        example_set_position()
        example_property_in_query()

        print("\n" + "=" * 50)
        print("All examples completed successfully!")

    except Exception as e:
        print(f"\nError: {e}")
        import traceback

        traceback.print_exc()

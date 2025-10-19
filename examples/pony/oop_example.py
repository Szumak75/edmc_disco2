#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-19

Purpose: Object-oriented Pony ORM example with DatabaseManager pattern.

This example demonstrates:
- Object-oriented database management with DatabaseManager class
- Entity definitions in separate module
- Clean separation of concerns
- Database lifecycle management
- Entity access through manager properties
"""

import random
import sys
from pathlib import Path
from typing import Optional

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Setup pony312 module aliases (required before other imports)
import disco2.pony312

sys.modules["pony"] = disco2.pony312

import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

sys.modules["pony.orm"] = disco2.pony312.orm
sys.modules["pony.orm.dbproviders"] = disco2.pony312.orm.dbproviders

from disco2.pony312.orm.core import db_session, select

from database_manager import DatabaseManager


# #[Data Generator Class]######################################################


class DataGenerator:
    """Sample data generator for demonstration purposes.

    Generates realistic sample data for populating the database with
    users and their associated data entries.
    """

    # Class-level data for sample generation
    NAMES = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace"]

    SENTENCES = [
        "The quick brown fox jumps over the lazy dog.",
        "Machine learning transforms data into insights.",
        "Python is a powerful programming language.",
        "Database optimization improves query performance.",
        "Clean code is easier to maintain.",
        "Design patterns solve common problems.",
        "Unit tests ensure code reliability.",
        "Refactoring improves code structure.",
        "Documentation helps future developers.",
        "Version control tracks code changes.",
        "Continuous integration automates testing.",
        "Code reviews improve quality.",
        "Pair programming shares knowledge.",
        "Agile methodology embraces change.",
        "Open source fosters collaboration.",
        "Microservices enable scalability.",
        "RESTful APIs standardize communication.",
        "Container orchestration simplifies deployment.",
        "Cloud computing provides flexibility.",
        "DevOps bridges development and operations.",
    ]

    @classmethod
    def generate_users_with_data(
        cls, db_manager: DatabaseManager, user_count: int = 5, entries_per_user: int = 3
    ) -> None:
        """Generate sample users with associated data entries.

        ### Arguments:
        * db_manager: DatabaseManager - Database manager instance.
        * user_count: int - Number of users to create. Defaults to 5.
        * entries_per_user: int - Data entries per user. Defaults to 3.
        """
        User = db_manager.user_entity
        Data = db_manager.data_entity

        with db_session:
            # Select random names for users
            selected_names = random.sample(cls.NAMES, min(user_count, len(cls.NAMES)))

            for name in selected_names:
                # Create user
                user = User(name=name)

                # Create data entries for user
                for _ in range(entries_per_user):
                    sentence = random.choice(cls.SENTENCES)
                    Data(user=user, data=sentence)

            print(
                f"✅ Generated {len(selected_names)} users with "
                f"{entries_per_user} data entries each"
            )


# #[Query Examples Class]######################################################


class QueryExamples:
    """Collection of query example methods for demonstration.

    Demonstrates various query patterns and ORM operations using
    the DatabaseManager pattern.
    """

    def __init__(self, db_manager: DatabaseManager) -> None:
        """Initialize QueryExamples.

        ### Arguments:
        * db_manager: DatabaseManager - Database manager instance.
        """
        self.db_manager = db_manager
        self.User = db_manager.user_entity
        self.Data = db_manager.data_entity

    def example_01_basic_queries(self) -> None:
        """Example 1: Basic entity queries."""
        print("\n" + "=" * 80)
        print("EXAMPLE 1: Basic Entity Queries (OOP Pattern)")
        print("=" * 80)

        with db_session:
            # Query all users
            print("\n1.1. All users:")
            users = self.User.select()[:]
            for user in users:
                print(f"  - {user}")

            # Query specific user
            print("\n1.2. Find user by name:")
            user = self.User.get(name="Alice")
            if user:
                print(f"  - Found: {user}")

            # Query with condition
            print("\n1.3. Users with names starting with 'C':")
            all_users = list(self.User.select())
            users = [u for u in all_users if u.name.startswith("C")]
            for user in users:
                print(f"  - {user.name}")

    def example_02_relationships(self) -> None:
        """Example 2: Navigating entity relationships."""
        print("\n" + "=" * 80)
        print("EXAMPLE 2: Relationship Navigation (OOP Pattern)")
        print("=" * 80)

        with db_session:
            # Forward navigation
            print("\n2.1. User's data entries:")
            user = self.User.select().first()
            if user:
                print(f"  - User: {user}")
                print(f"  - Entry count: {user.get_entry_count()}")
                for data in user.data_entries:
                    print(f"    • {data}")

            # Backward navigation
            print("\n2.2. Data entry's owner:")
            data = self.Data.select().first()
            if data:
                print(f"  - Data: {data}")
                print(f"  - Owner: {data.get_user_name()}")

    def example_03_aggregates(self) -> None:
        """Example 3: Aggregate queries and statistics."""
        print("\n" + "=" * 80)
        print("EXAMPLE 3: Aggregates and Statistics (OOP Pattern)")
        print("=" * 80)

        with db_session:
            # Total counts
            print("\n3.1. Database statistics:")
            stats = self.db_manager.get_stats()
            print(f"  - Total users: {stats['user_count']}")
            print(f"  - Total data entries: {stats['data_count']}")
            print(f"  - Database size: {stats['db_size']} bytes")

            # Per-user counts
            print("\n3.2. Data entries per user:")
            users = self.User.select()[:]
            for user in users:
                count = user.get_entry_count()
                print(f"  - {user.name}: {count} entries")

    def example_04_filtering(self) -> None:
        """Example 4: Advanced filtering and queries."""
        print("\n" + "=" * 80)
        print("EXAMPLE 4: Advanced Filtering (OOP Pattern)")
        print("=" * 80)

        with db_session:
            # Filter by relationship
            print("\n4.1. Data entries from specific user:")
            user = self.User.get(name="Bob")
            if user:
                all_data = list(self.Data.select())
                data_entries = [d for d in all_data if d.user == user]
                print(f"  - Entries for {user.name}:")
                for data in data_entries:
                    print(f"    • {data}")

            # Complex filter
            print("\n4.2. Data entries containing 'Python':")
            all_data = list(self.Data.select())
            entries = [d for d in all_data if "Python" in d.data]
            for data in entries:
                print(f"  - {data.get_user_name()}: {data.data}")

    def example_05_ordering(self) -> None:
        """Example 5: Ordering and pagination."""
        print("\n" + "=" * 80)
        print("EXAMPLE 5: Ordering and Pagination (OOP Pattern)")
        print("=" * 80)

        with db_session:
            # Order by name
            print("\n5.1. Users ordered by name:")
            users = sorted(list(self.User.select()), key=lambda u: u.name)
            for user in users:
                print(f"  - {user.name}")

            # Pagination
            print("\n5.2. First 3 data entries:")
            all_data = list(self.Data.select())
            entries = all_data[:3]
            for data in entries:
                print(f"  - {data}")

    def run_all_examples(self) -> None:
        """Run all example methods."""
        self.example_01_basic_queries()
        self.example_02_relationships()
        self.example_03_aggregates()
        self.example_04_filtering()
        self.example_05_ordering()


# #[Application Class]#########################################################


class Application:
    """Main application class coordinating database and examples.

    Provides high-level coordination of database initialization,
    data generation, and example execution.
    """

    def __init__(self, db_path: str = "oop_example.sqlite") -> None:
        """Initialize Application.

        ### Arguments:
        * db_path: str - Path to database file. Defaults to 'oop_example.sqlite'.
        """
        # Setup database path relative to this script
        self.db_path = Path(__file__).parent / db_path
        self.db_manager: Optional[DatabaseManager] = None
        self.query_examples: Optional[QueryExamples] = None

    def initialize(self) -> None:
        """Initialize database manager and setup database."""
        print("🔧 Initializing database manager...")
        self.db_manager = DatabaseManager(str(self.db_path))
        self.db_manager.setup()
        print(f"✅ Database manager initialized: {self.db_manager}")

        # Create query examples instance
        self.query_examples = QueryExamples(self.db_manager)

    def generate_data_if_needed(self) -> None:
        """Generate sample data if database is empty."""
        stats = self.db_manager.get_stats()

        if stats["user_count"] == 0:
            print("\n📝 Generating sample data...")
            DataGenerator.generate_users_with_data(self.db_manager)
        else:
            print(f"\n✅ Database already contains {stats['user_count']} users")

    def run_examples(self) -> None:
        """Execute all query examples."""
        if not self.query_examples:
            raise RuntimeError("Application not initialized. Call initialize() first.")

        print("\n🚀 Running examples...")
        self.query_examples.run_all_examples()

    def show_summary(self) -> None:
        """Display application summary."""
        print("\n" + "=" * 80)
        print("✅ APPLICATION COMPLETED SUCCESSFULLY")
        print("=" * 80)

        stats = self.db_manager.get_stats()
        print(f"\n📊 Final Statistics:")
        print(f"  - Users: {stats['user_count']}")
        print(f"  - Data entries: {stats['data_count']}")
        print(f"  - Database: {self.db_path}")
        print(f"  - Size: {stats['db_size']} bytes")

    def run(self) -> None:
        """Main application execution flow."""
        print(
            "╔════════════════════════════════════════════════════════════════════════╗"
        )
        print(
            "║         OBJECT-ORIENTED PONY ORM EXAMPLE WITH DATABASE MANAGER        ║"
        )
        print(
            "╚════════════════════════════════════════════════════════════════════════╝"
        )

        try:
            self.initialize()
            self.generate_data_if_needed()
            self.run_examples()
            self.show_summary()

        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback

            traceback.print_exc()


# #[Main Entry Point]##########################################################


def main() -> None:
    """Main entry point for the application."""
    app = Application()
    app.run()


if __name__ == "__main__":
    main()


# #[EOF]#######################################################################

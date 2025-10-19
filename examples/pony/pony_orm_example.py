#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-19

Purpose: Pony ORM framework demonstration with various object mapping examples.

This example demonstrates:
- Database setup with SQLite
- Entity definitions with relationships
- Data generation and insertion
- Various query patterns and object mapping techniques
- Relationship navigation
- Aggregate queries
"""

import random
import sys
from pathlib import Path
from typing import List

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# STEP 1: Import base disco2.pony312 package first
import disco2.pony312

# STEP 2: Create 'pony' alias in sys.modules BEFORE importing submodules
sys.modules["pony"] = disco2.pony312

# STEP 3: Now we can safely import pony.orm modules
import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

# STEP 4: Create all necessary aliases
sys.modules["pony.orm"] = disco2.pony312.orm
sys.modules["pony.orm.dbproviders"] = disco2.pony312.orm.dbproviders

# STEP 5: Finally import what we need
from disco2.pony312.orm.core import (
    Database,
    PrimaryKey,
    Required,
    Set,
    db_session,
    select,
    avg,
    sql_debug,
)


# #[Database Setup]############################################################


def setup_database() -> tuple:
    """Initialize database with entity definitions.
    
    IMPORTANT: In Pony ORM, after db.generate_mapping() is called,
    entity classes (User, Data) are accessed DIRECTLY by their class name,
    NOT through the database instance (NOT db.User or db.Data).
    
    ### Returns:
    * tuple - (Database instance, User class, Data class)
    
    ### Note:
    The returned classes should be used directly: User(...), Data(...)
    Not as: db.User(...), db.Data(...)
    """
    db = Database()

    # Define User entity
    class User(db.Entity):
        """User entity with name and related data entries.
        
        After db.generate_mapping(), access this class directly as 'User',
        not as 'db.User'.
        """

        _table_ = "User"  # Explicit table name
        id = PrimaryKey(int, auto=True)
        name = Required(str, 50)
        data_entries = Set("Data")

    # Define Data entity
    class Data(db.Entity):
        """Data entity containing text associated with users.
        
        After db.generate_mapping(), access this class directly as 'Data',
        not as 'db.Data'.
        """

        _table_ = "Data"  # Explicit table name
        id = PrimaryKey(int, auto=True)
        user = Required(User)
        data = Required(str, 200)

    # Bind to SQLite database
    db_path = Path(__file__).parent / "pony_example.sqlite"
    db.bind(provider="sqlite", filename=str(db_path), create_db=True)
    
    # After this call, User and Data classes are ready for direct access
    db.generate_mapping(create_tables=True)

    return db, User, Data


# #[Data Generation]###########################################################


def generate_sample_data(User, Data) -> None:
    """Generate sample users and data entries.
    
    ### Arguments:
    * User: Entity class - User entity class (accessed directly, not via db).
    * Data: Entity class - Data entity class (accessed directly, not via db).
    
    ### Note:
    In Pony ORM, entities are used directly: User(name="Alice")
    NOT through database instance: db.User(name="Alice")
    """
    # Sample names for users
    names = ["Alice", "Bob", "Charlie", "Diana", "Eve"]

    # Sample sentences for data entries
    sentences = [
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
    ]

    with db_session:
        # Create users and their data entries
        # NOTE: Using User() and Data() directly, NOT db.User() or db.Data()
        for name in names:
            user = User(name=name)  # Direct entity access

            # Create 3 data entries per user
            for _ in range(3):
                sentence = random.choice(sentences)
                Data(user=user, data=sentence)  # Direct entity access

        print(f"✅ Created {len(names)} users with 3 data entries each")


# #[Query Examples]############################################################


def example_01_basic_queries(User, Data) -> None:
    """Example 1: Basic entity queries and iteration.

    ### Arguments:
    * User: Entity class - User entity class.
    * Data: Entity class - Data entity class.
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 1: Basic Entity Queries")
    print("=" * 80)

    with db_session:
        # Query all users
        print("\n1.1. All users:")
        users = select(u for u in User)[:]
        for user in users:
            print(f"  - User #{user.id}: {user.name}")

        # Query specific user by name
        print("\n1.2. Find user by name:")
        user = User.get(name="Alice")
        if user:
            print(f"  - Found: {user.name} (ID: {user.id})")

        # Query with condition
        print("\n1.3. Users with name starting with 'C':")
        users = select(u for u in User if u.name.startswith("C"))[:]
        for user in users:
            print(f"  - {user.name}")


def example_02_relationship_navigation(User, Data) -> None:
    """Example 2: Navigating relationships between entities.

    ### Arguments:
    * User: Entity class - User entity class.
    * Data: Entity class - Data entity class.
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Relationship Navigation")
    print("=" * 80)

    with db_session:
        # Get user and navigate to data entries
        print("\n2.1. User's data entries (forward navigation):")
        user = User.get(name="Bob")
        if user:
            print(f"  - User: {user.name}")
            for data in user.data_entries:
                print(f"    • Data #{data.id}: {data.data[:50]}...")

        # Navigate backward from data to user
        print("\n2.2. Data entry's owner (backward navigation):")
        data = Data.get(id=1)
        if data:
            print(f"  - Data: {data.data[:50]}...")
            print(f"  - Owner: {data.user.name}")

        # Count related entries
        print("\n2.3. Count of data entries per user:")
        users = select(u for u in User)[:]
        for user in users:
            count = user.data_entries.count()
            print(f"  - {user.name}: {count} entries")


def example_03_query_with_joins(User, Data) -> None:
    """Example 3: Queries with implicit joins.

    ### Arguments:
    * User: Entity class - User entity class.
    * Data: Entity class - Data entity class.
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Queries with Implicit Joins")
    print("=" * 80)

    with db_session:
        # Query data entries for specific user
        print("\n3.1. Data entries for user 'Charlie':")
        data_entries = select(d for d in Data if d.user.name == "Charlie")[:]
        for data in data_entries:
            print(f"  - {data.data[:60]}...")

        # Query users who have specific data
        print("\n3.2. Users with 'Python' in their data:")
        users = select(d.user for d in Data if "Python" in d.data).distinct()[:]
        for user in users:
            print(f"  - {user.name}")

        # Complex condition with multiple joins
        print("\n3.3. Data entries from users with names containing 'a':")
        data_entries = select(d for d in Data if "a" in d.user.name.lower())[:]
        for data in data_entries:
            print(f"  - {data.user.name}: {data.data[:50]}...")


def example_04_aggregate_queries(User, Data) -> None:
    """Example 4: Aggregate functions and grouping.

    ### Arguments:
    * User: Entity class - User entity class.
    * Data: Entity class - Data entity class.
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 4: Aggregate Queries")
    print("=" * 80)

    with db_session:
        # Count total records
        print("\n4.1. Total counts:")
        user_count = select(u for u in User).count()
        data_count = select(d for d in Data).count()
        print(f"  - Total users: {user_count}")
        print(f"  - Total data entries: {data_count}")

        # Count entries per user using query
        print("\n4.2. Data entries per user (query method):")
        result = select((u.name, len(u.data_entries)) for u in User)[:]
        for name, count in result:
            print(f"  - {name}: {count} entries")

        # Average length of data entries
        print("\n4.3. Data entry counts (computed after query):")
        # Note: Collection counts in select() are not supported in all cases
        # Better to compute after fetching
        users = User.select()[:]
        for user in users:
            count = user.data_entries.count()
            print(f"  - {user.name}: {count} entries")


def example_05_ordering_and_limits(User, Data) -> None:
    """Example 5: Sorting and limiting results.

    ### Arguments:
    * User: Entity class - User entity class.
    * Data: Entity class - Data entity class.
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 5: Ordering and Limits")
    print("=" * 80)

    with db_session:
        # Order by name
        print("\n5.1. Users ordered by name:")
        users = select(u for u in User).order_by(lambda u: u.name)[:]
        for user in users:
            print(f"  - {user.name}")

        # Order descending
        print("\n5.2. Data entries ordered by ID (descending):")
        data_entries = select(d for d in Data).order_by(lambda d: d.id)[:5]
        for data in reversed(data_entries):  # Reverse in Python for desc
            print(f"  - Data #{data.id}: {data.data[:40]}...")

        # Pagination with limit and offset
        print("\n5.3. Paginated data (page 2, 3 items per page):")
        page_size = 3
        page = 2
        data_entries = select(d for d in Data).order_by(lambda d: d.id)[
            (page - 1) * page_size : page * page_size
        ]
        for data in data_entries:
            print(f"  - Data #{data.id}: {data.user.name}")


def example_06_update_and_delete(User, Data) -> None:
    """Example 6: Updating and deleting entities.

    ### Arguments:
    * User: Entity class - User entity class.
    * Data: Entity class - Data entity class.
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 6: Update and Delete Operations")
    print("=" * 80)

    with db_session:
        # Update single entity
        print("\n6.1. Update user name:")
        user = User.get(name="Eve")
        if user:
            old_name = user.name
            user.name = "Evelyn"
            print(f"  - Changed: {old_name} → {user.name}")
            # Revert for consistency
            user.name = old_name

        # Bulk update
        print("\n6.2. Bulk update (add prefix to data):")
        data_entries = select(d for d in Data if d.user.name == "Alice")[:2]
        for data in data_entries:
            original = data.data
            data.data = f"[DEMO] {data.data}"
            print(f"  - Updated data #{data.id}")
            # Revert
            data.data = original

        # Delete operation (demonstration only, not executed)
        print("\n6.3. Delete operations (not executed):")
        print("  - To delete: data.delete()")
        print("  - To delete all: Data.select().delete(bulk=True)")


def example_07_raw_sql(User, Data) -> None:
    """Example 7: SQL debugging and queries.

    ### Arguments:
    * User: Entity class - User entity class.
    * Data: Entity class - Data entity class.
    
    ### Note:
    This example shows SQL debugging. Raw SQL execution would require
    database connection object which is not passed to keep examples simple.
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 7: SQL Debugging and Queries")
    print("=" * 80)

    with db_session:
        # Show generated SQL (for debugging)
        print("\n7.1. Count users:")
        count = User.select().count()
        print(f"  - Total users: {count}")

        # Query with specific filter
        print("\n7.2. Users with 'Python' in their data (relationship query):")
        # Fetch users and check relationships in Python (simpler approach)
        users_with_python = []
        for user in User.select():
            for entry in user.data_entries:
                if "Python" in entry.data:
                    users_with_python.append(user.name)
                    break
        for name in set(users_with_python):
            print(f"  - {name}")
        
        # Aggregate query
        print("\n7.3. Count entries per user:")
        users = User.select()[:]
        result = [(u.name, u.data_entries.count()) for u in users]
        result.sort(key=lambda x: x[1])
        for name, count in result:
            print(f"  - {name}: {count} entries")


def example_08_object_methods(User, Data) -> None:
    """Example 8: Entity methods and computed properties.

    ### Arguments:
    * User: Entity class - User entity class.
    * Data: Entity class - Data entity class.
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 8: Entity Methods and Properties")
    print("=" * 80)

    with db_session:
        # Get entity
        print("\n8.1. Using entity's built-in methods:")
        user = User.get(name="Diana")
        if user:
            print(f"  - User: {user.name}")
            print(f"  - ID: {user.id}")

        # Entity collection operations
        print("\n8.2. Entity collection operations:")
        if user:
            first_entry = user.data_entries.select().first()
            if first_entry:
                print(f"  - First data entry: {first_entry.data[:50]}...")

        # Check relationship existence
        print("\n8.3. Checking relationship existence:")
        if user:
            has_data = user.data_entries.count() > 0
            print(f"  - User has data entries: {has_data}")


# #[Main Execution]############################################################


def main() -> None:
    """Main function to run all Pony ORM examples."""
    print("╔════════════════════════════════════════════════════════════════════════╗")
    print("║                    PONY ORM FRAMEWORK DEMONSTRATION                    ║")
    print("╚════════════════════════════════════════════════════════════════════════╝")

    # Setup database
    print("\n🔧 Setting up database...")
    db, User, Data = setup_database()

    # Check if database already has data
    with db_session:
        user_count = select(u for u in User).count()
        if user_count == 0:
            print("📝 Generating sample data...")
            generate_sample_data(User, Data)
        else:
            print(f"✅ Database already contains {user_count} users")

    # Run all examples
    try:
        example_01_basic_queries(User, Data)
        example_02_relationship_navigation(User, Data)
        example_03_query_with_joins(User, Data)
        example_04_aggregate_queries(User, Data)
        example_05_ordering_and_limits(User, Data)
        example_06_update_and_delete(User, Data)
        example_07_raw_sql(User, Data)
        example_08_object_methods(User, Data)

        print("\n" + "=" * 80)
        print("✅ ALL EXAMPLES COMPLETED SUCCESSFULLY")
        print("=" * 80)

        # Show database location
        db_path = Path(__file__).parent / "pony_example.sqlite"
        print(f"\n📁 Database location: {db_path}")
        print(f"📊 Database size: {db_path.stat().st_size} bytes")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()

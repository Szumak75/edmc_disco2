#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-19

Purpose: Simple Pony ORM demonstration with basic operations.

This simplified example demonstrates core Pony ORM features without complex queries
that may have compatibility issues with newer Python versions.
"""

import random
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Import disco2.pony312 and create module alias
import disco2.pony312
sys.modules['pony'] = disco2.pony312

# Import pony.orm submodules
import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

sys.modules['pony.orm'] = disco2.pony312.orm
sys.modules['pony.orm.dbproviders'] = disco2.pony312.orm.dbproviders

# Import Pony ORM components
from disco2.pony312.orm.core import Database, PrimaryKey, Required, Set, db_session


print("╔════════════════════════════════════════════════════════════════════════╗")
print("║              PONY ORM FRAMEWORK - SIMPLE DEMONSTRATION                ║")
print("╚════════════════════════════════════════════════════════════════════════╝")

print("\n📝 Important Pony ORM Concept:")
print("   In Pony ORM, entities are accessed DIRECTLY by class name:")
print("   ✅ Correct: User(name='Alice')")
print("   ❌ Wrong:   db.User(name='Alice')")

# Setup database
print("\n🔧 Setting up database...")
db = Database()

# Define entities
class User(db.Entity):
    """User entity with name and related data entries.
    
    After db.generate_mapping(), access as 'User', not 'db.User'.
    """
    _table_ = 'User'
    id = PrimaryKey(int, auto=True)
    name = Required(str, 50)
    data_entries = Set('Data')

class Data(db.Entity):
    """Data entity containing text associated with users.
    
    After db.generate_mapping(), access as 'Data', not 'db.Data'.
    """
    _table_ = 'Data'
    id = PrimaryKey(int, auto=True)
    user = Required(User)
    data = Required(str, 200)

# Bind to SQLite
db_path = Path(__file__).parent / "pony_simple_example.sqlite"
db.bind(provider='sqlite', filename=str(db_path), create_db=True)
db.generate_mapping(create_tables=True)

print("✅ Database and entities configured")

# Generate sample data
print("\n📝 Generating sample data...")

names = ["Alice", "Bob", "Charlie", "Diana", "Eve"]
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
]

with db_session:
    # Check if data already exists
    existing_users = User.select().count()
    
    if existing_users == 0:
        # Create users and data
        for name in names:
            user = User(name=name)
            for _ in range(3):
                Data(user=user, data=random.choice(sentences))
        print(f"✅ Created {len(names)} users with 3 data entries each")
    else:
        print(f"✅ Database already contains {existing_users} users")

# Example 1: Basic queries
print("\n" + "="*80)
print("EXAMPLE 1: Basic Entity Operations")
print("="*80)

with db_session:
    print("\n1.1. List all users:")
    for user in User.select():
        print(f"  - User #{user.id}: {user.name}")
    
    print("\n1.2. Find user by name:")
    user = User.get(name="Alice")
    print(f"  - Found: {user.name} (ID: {user.id})")
    
    print("\n1.3. Count users:")
    count = User.select().count()
    print(f"  - Total users: {count}")

# Example 2: Relationships
print("\n" + "="*80)
print("EXAMPLE 2: Relationship Navigation")
print("="*80)

with db_session:
    print("\n2.1. User's data entries (forward):")
    user = User.get(name="Bob")
    print(f"  - User: {user.name}")
    for data in user.data_entries:
        print(f"    • {data.data[:50]}...")
    
    print("\n2.2. Data's owner (backward):")
    data = Data.select().first()
    print(f"  - Data: {data.data[:50]}...")
    print(f"  - Owner: {data.user.name}")

# Example 3: Filtering
print("\n" + "="*80)
print("EXAMPLE 3: Filtering and Iteration")
print("="*80)

with db_session:
    print("\n3.1. Users with specific names:")
    users = User.select(lambda u: u.name.startswith('C'))
    for user in users:
        print(f"  - {user.name}")
    
    print("\n3.2. Data entries for specific user:")
    data_list = Data.select(lambda d: d.user.name == "Diana")
    for data in data_list:
        print(f"  - {data.data[:60]}...")

# Example 4: Updates
print("\n" + "="*80)
print("EXAMPLE 4: Update Operations")
print("="*80)

with db_session:
    print("\n4.1. Update user name (temporary):")
    user = User.get(name="Eve")
    old_name = user.name
    user.name = "Evelyn"
    print(f"  - Changed: {old_name} → {user.name}")
    # Revert
    user.name = old_name
    print(f"  - Reverted: {user.name}")
    
    print("\n4.2. Entity methods:")
        user = User.get(name="Alice")
        if user:
            print(f"  - User: {user.name}")
            print(f"  - ID: {user.id}")
# Example 5: Ordering
print("\n" + "="*80)
print("EXAMPLE 5: Ordering and Limits")
print("="*80)

with db_session:
    print("\n5.1. Users ordered by name:")
    for user in User.select().order_by(User.name):
        print(f"  - {user.name}")
    
    print("\n5.2. First 3 data entries:")
    for data in Data.select().order_by(Data.id)[:3]:
        print(f"  - Data #{data.id}: {data.user.name}")

# Example 6: Aggregates (simple)
print("\n" + "="*80)
print("EXAMPLE 6: Aggregate Information")
print("="*80)

with db_session:
    print("\n6.1. Count records:")
    user_count = User.select().count()
    data_count = Data.select().count()
    print(f"  - Users: {user_count}")
    print(f"  - Data entries: {data_count}")
    
    print("\n6.2. Data per user:")
    for user in User.select():
        count = user.data_entries.count()
        print(f"  - {user.name}: {count} entries")

# Example 7: Raw SQL
print("\n" + "="*80)
print("EXAMPLE 7: Raw SQL Queries")
print("="*80)

with db_session:
    print("\n7.1. Count using raw SQL:")
    result = db.select("SELECT COUNT(*) FROM User")
    print(f"  - User count: {result[0]}")
    
    print("\n7.2. Join query using raw SQL:")
    result = db.select("""
        SELECT u.name, COUNT(d.id) as cnt
        FROM User u
        LEFT JOIN Data d ON u.id = d.user
        GROUP BY u.name
        ORDER BY cnt DESC
    """)
    for row in result:
        print(f"  - {row[0]}: {row[1]} entries")

# Summary
print("\n" + "="*80)
print("✅ ALL EXAMPLES COMPLETED SUCCESSFULLY")
print("="*80)

print(f"\n📁 Database location: {db_path}")
if db_path.exists():
    print(f"📊 Database size: {db_path.stat().st_size} bytes")

print("\n📚 This simple example demonstrates:")
print("  • Entity definition with relationships")
print("  • Basic CRUD operations")
print("  • Relationship navigation")
print("  • Filtering and ordering")
print("  • Simple aggregates")
print("  • Raw SQL queries")

print("\n💡 For production use, install Pony ORM via pip:")
print("   pip install pony")

print("\n🔗 More examples: https://docs.ponyorm.org/")

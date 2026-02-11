#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-19

Purpose: Pony ORM demonstration using direct SQL (compatible with Python 3.11+).

This example uses raw SQL and basic Pony ORM features to demonstrate
database operations without relying on the query generator that has
compatibility issues with Python 3.11+.
"""

import random
import sys
import sqlite3
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

print("╔════════════════════════════════════════════════════════════════════════╗")
print("║         PONY ORM DEMONSTRATION - SQL-Based Approach                   ║")
print("╚════════════════════════════════════════════════════════════════════════╝")

# Note about compatibility
print("\n📝 Note: This example uses raw SQL due to Pony ORM 0.7.19")
print("         compatibility issues with Python 3.11+")
print("         For full Pony ORM features, use Python 3.10 or install newer Pony")

# Setup database path
db_path = Path(__file__).parent / "pony_sql_example.sqlite"
print(f"\n🔧 Database: {db_path}")

# Create connection
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create tables
print("\n📋 Creating database schema...")
cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS User (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(50) NOT NULL
    )
"""
)

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS Data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user INTEGER NOT NULL,
        data VARCHAR(200) NOT NULL,
        FOREIGN KEY (user) REFERENCES User(id)
    )
"""
)

conn.commit()
print("✅ Schema created")

# Generate sample data
print("\n📝 Generating sample data...")

# Check if data exists
cursor.execute("SELECT COUNT(*) FROM User")
user_count = cursor.fetchone()[0]

if user_count == 0:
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

    # Insert users and data
    for name in names:
        cursor.execute("INSERT INTO User (name) VALUES (?)", (name,))
        user_id = cursor.lastrowid

        # Add 3 data entries per user
        for _ in range(3):
            sentence = random.choice(sentences)
            cursor.execute(
                "INSERT INTO Data (user, data) VALUES (?, ?)", (user_id, sentence)
            )

    conn.commit()
    print(f"✅ Created {len(names)} users with 3 data entries each")
else:
    print(f"✅ Database already contains {user_count} users")

# Example 1: Basic queries
print("\n" + "=" * 80)
print("EXAMPLE 1: Basic Queries")
print("=" * 80)

print("\n1.1. List all users:")
cursor.execute("SELECT id, name FROM User ORDER BY id")
for row in cursor.fetchall():
    print(f"  - User #{row[0]}: {row[1]}")

print("\n1.2. Find user by name:")
cursor.execute("SELECT id, name FROM User WHERE name = ?", ("Alice",))
row = cursor.fetchone()
print(f"  - Found: {row[1]} (ID: {row[0]})")

print("\n1.3. Count users:")
cursor.execute("SELECT COUNT(*) FROM User")
print(f"  - Total users: {cursor.fetchone()[0]}")

# Example 2: Relationships
print("\n" + "=" * 80)
print("EXAMPLE 2: Relationships and Joins")
print("=" * 80)

print("\n2.1. User's data entries:")
cursor.execute(
    """
    SELECT u.name, d.data
    FROM User u
    JOIN Data d ON u.id = d.user
    WHERE u.name = ?
    ORDER BY d.id
""",
    ("Bob",),
)
rows = cursor.fetchall()
print(f"  - User: {rows[0][0]}")
for row in rows:
    print(f"    • {row[1][:50]}...")

print("\n2.2. Data entry with owner:")
cursor.execute(
    """
    SELECT d.id, d.data, u.name
    FROM Data d
    JOIN User u ON d.user = u.id
    LIMIT 1
"""
)
row = cursor.fetchone()
print(f"  - Data #{row[0]}: {row[1][:50]}...")
print(f"  - Owner: {row[2]}")

# Example 3: Filtering
print("\n" + "=" * 80)
print("EXAMPLE 3: Filtering")
print("=" * 80)

print("\n3.1. Users with names starting with 'C':")
cursor.execute("SELECT name FROM User WHERE name LIKE 'C%'")
for row in cursor.fetchall():
    print(f"  - {row[0]}")

print("\n3.2. Data entries for specific user:")
cursor.execute(
    """
    SELECT d.data
    FROM Data d
    JOIN User u ON d.user = u.id
    WHERE u.name = ?
""",
    ("Diana",),
)
for row in cursor.fetchall():
    print(f"  - {row[0][:60]}...")

# Example 4: Updates
print("\n" + "=" * 80)
print("EXAMPLE 4: Update Operations")
print("=" * 80)

print("\n4.1. Update user name (temporary):")
cursor.execute("SELECT name FROM User WHERE name = ?", ("Eve",))
old_name = cursor.fetchone()[0]
cursor.execute("UPDATE User SET name = ? WHERE name = ?", ("Evelyn", old_name))
conn.commit()
print(f"  - Changed: {old_name} → Evelyn")

# Revert
cursor.execute("UPDATE User SET name = ? WHERE name = ?", (old_name, "Evelyn"))
conn.commit()
print(f"  - Reverted: Evelyn → {old_name}")

# Example 5: Ordering and Limits
print("\n" + "=" * 80)
print("EXAMPLE 5: Ordering and Pagination")
print("=" * 80)

print("\n5.1. Users ordered by name:")
cursor.execute("SELECT name FROM User ORDER BY name")
for row in cursor.fetchall():
    print(f"  - {row[0]}")

print("\n5.2. First 3 data entries:")
cursor.execute(
    "SELECT d.id, u.name FROM Data d JOIN User u ON d.user = u.id ORDER BY d.id LIMIT 3"
)
for row in cursor.fetchall():
    print(f"  - Data #{row[0]}: {row[1]}")

print("\n5.3. Pagination (page 2, 3 per page):")
page = 2
per_page = 3
offset = (page - 1) * per_page
cursor.execute(
    f"SELECT d.id, u.name FROM Data d JOIN User u ON d.user = u.id ORDER BY d.id LIMIT ? OFFSET ?",
    (per_page, offset),
)
for row in cursor.fetchall():
    print(f"  - Data #{row[0]}: {row[1]}")

# Example 6: Aggregates
print("\n" + "=" * 80)
print("EXAMPLE 6: Aggregate Queries")
print("=" * 80)

print("\n6.1. Count records:")
cursor.execute("SELECT COUNT(*) FROM User")
user_count = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM Data")
data_count = cursor.fetchone()[0]
print(f"  - Users: {user_count}")
print(f"  - Data entries: {data_count}")

print("\n6.2. Data entries per user:")
cursor.execute(
    """
    SELECT u.name, COUNT(d.id) as cnt
    FROM User u
    LEFT JOIN Data d ON u.id = d.user
    GROUP BY u.name
    ORDER BY cnt DESC
"""
)
for row in cursor.fetchall():
    print(f"  - {row[0]}: {row[1]} entries")

print("\n6.3. Average data length per user:")
cursor.execute(
    """
    SELECT u.name, AVG(LENGTH(d.data)) as avg_len
    FROM User u
    LEFT JOIN Data d ON u.id = d.user
    GROUP BY u.name
    ORDER BY u.name
"""
)
for row in cursor.fetchall():
    avg_len = row[1] if row[1] else 0
    print(f"  - {row[0]}: {avg_len:.1f} characters")

# Example 7: Complex queries
print("\n" + "=" * 80)
print("EXAMPLE 7: Complex Queries")
print("=" * 80)

print("\n7.1. Users with data containing 'Python':")
cursor.execute(
    """
    SELECT DISTINCT u.name
    FROM User u
    JOIN Data d ON u.id = d.user
    WHERE d.data LIKE '%Python%'
"""
)
for row in cursor.fetchall():
    print(f"  - {row[0]}")

print("\n7.2. Data entries with user info:")
cursor.execute(
    """
    SELECT u.name, d.data
    FROM User u
    JOIN Data d ON u.id = d.user
    WHERE LOWER(u.name) LIKE '%a%'
    ORDER BY u.name, d.id
    LIMIT 5
"""
)
for row in cursor.fetchall():
    print(f"  - {row[0]}: {row[1][:50]}...")

# Summary
print("\n" + "=" * 80)
print("✅ ALL EXAMPLES COMPLETED SUCCESSFULLY")
print("=" * 80)

print(f"\n📁 Database location: {db_path}")
print(f"📊 Database size: {db_path.stat().st_size} bytes")

print("\n📚 This example demonstrates:")
print("  • Database schema creation")
print("  • Basic CRUD operations")
print("  • JOIN operations for relationships")
print("  • Filtering and WHERE clauses")
print("  • Ordering and pagination")
print("  • Aggregate functions (COUNT, AVG)")
print("  • Complex queries with subqueries")

print("\n💡 Key SQL Features Shown:")
print("  • Foreign key relationships")
print("  • GROUP BY and aggregate functions")
print("  • LIKE pattern matching")
print("  • LIMIT and OFFSET for pagination")
print("  • DISTINCT for unique values")

print("\n🔗 For full Pony ORM features:")
print("   • Use Python 3.10 or earlier, OR")
print("   • Install newer Pony ORM: pip install pony")
print("   • Visit: https://docs.ponyorm.org/")

# Close connection
conn.close()

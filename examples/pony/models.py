#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-19

Purpose: Entity models for OOP Pony ORM example.

This module defines database entities for the object-oriented Pony ORM
demonstration. Entities must be defined before DatabaseManager.setup()
is called.
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Setup pony312 module aliases
import disco2.pony312

sys.modules["pony"] = disco2.pony312

import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

sys.modules["pony.orm"] = disco2.pony312.orm
sys.modules["pony.orm.dbproviders"] = disco2.pony312.orm.dbproviders

from disco2.pony312.orm.core import PrimaryKey, Required, Set


# #[Entity Definitions]########################################################


def define_entities(db) -> tuple:
    """Define entity classes for the database.

    This function creates entity classes bound to the provided database
    instance. Must be called before db.generate_mapping().

    ### Arguments:
    * db: Database - Pony ORM Database instance.

    ### Returns:
    * tuple - (User class, Data class) for direct entity access.

    ### Note:
    After db.generate_mapping(), use returned classes directly:
    - User(name="Alice") ✓
    - NOT db.User(name="Alice") ✗
    """

    class User(db.Entity):
        """User entity representing application users.

        ### Attributes:
        * id: int - Auto-incrementing primary key.
        * name: str - User's name (max 50 characters).
        * data_entries: Set - Collection of related Data entries.

        ### Relationships:
        * data_entries → Data.user (one-to-many)
        """

        _table_ = "User"
        id = PrimaryKey(int, auto=True)
        name = Required(str, 50)
        data_entries = Set("Data")

        def __repr__(self) -> str:
            """String representation of User entity.

            ### Returns:
            * str - Formatted string representation.
            """
            return f"<User #{self.id}: {self.name}>"

        def get_entry_count(self) -> int:
            """Get count of data entries for this user.

            ### Returns:
            * int - Number of data entries.
            """
            return self.data_entries.count()

    class Data(db.Entity):
        """Data entity representing text content associated with users.

        ### Attributes:
        * id: int - Auto-incrementing primary key.
        * user: User - Related user entity.
        * data: str - Text content (max 200 characters).

        ### Relationships:
        * user → User.data_entries (many-to-one)
        """

        _table_ = "Data"
        id = PrimaryKey(int, auto=True)
        user = Required(User)
        data = Required(str, 200)

        def __repr__(self) -> str:
            """String representation of Data entity.

            ### Returns:
            * str - Formatted string representation.
            """
            preview = self.data[:50] + "..." if len(self.data) > 50 else self.data
            return f"<Data #{self.id}: {preview}>"

        def get_user_name(self) -> str:
            """Get name of the user who owns this data entry.

            ### Returns:
            * str - User's name.
            """
            return self.user.name

    return User, Data


# #[EOF]#######################################################################

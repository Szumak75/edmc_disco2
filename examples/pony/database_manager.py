#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-19

Purpose: Database manager for OOP Pony ORM example.

This module provides a DatabaseManager class that handles database
initialization, connection management, and provides access to entity
classes in an object-oriented manner.
"""

import sys
from pathlib import Path
from typing import Optional, Tuple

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

from disco2.pony312.orm.core import Database, db_session

from models import define_entities


# #[DatabaseManager Class]#####################################################


class DatabaseManager:
    """Database manager for Pony ORM operations.

    Provides centralized management of database connections, entity
    definitions, and database lifecycle operations.

    ### Usage:
    ```python
    db_manager = DatabaseManager("database.sqlite")
    db_manager.setup()

    # Access entities
    User = db_manager.user_entity
    Data = db_manager.data_entity

    # Perform operations
    with db_session:
        user = User(name="Alice")
    ```
    """

    def __init__(self, db_path: str, create_tables: bool = True) -> None:
        """Initialize DatabaseManager.

        ### Arguments:
        * db_path: str - Path to SQLite database file.
        * create_tables: bool - Whether to create tables during setup. Defaults to True.
        """
        self._db: Optional[Database] = None
        self._db_path: Path = Path(db_path)
        self._create_tables: bool = create_tables
        self._user_entity = None
        self._data_entity = None
        self._is_setup: bool = False

    @property
    def database(self) -> Database:
        """Get Database instance.

        ### Returns:
        * Database - Pony ORM Database instance.

        ### Raises:
        * RuntimeError: If setup() has not been called.
        """
        if not self._is_setup or self._db is None:
            raise RuntimeError("DatabaseManager not initialized. Call setup() first.")
        return self._db

    @property
    def user_entity(self):
        """Get User entity class for direct access.

        ### Returns:
        * Entity class - User entity class.

        ### Raises:
        * RuntimeError: If setup() has not been called.

        ### Note:
        Use returned class directly: User(name="Alice")
        NOT as: db.User(name="Alice")
        """
        if not self._is_setup:
            raise RuntimeError("DatabaseManager not initialized. Call setup() first.")
        return self._user_entity

    @property
    def data_entity(self):
        """Get Data entity class for direct access.

        ### Returns:
        * Entity class - Data entity class.

        ### Raises:
        * RuntimeError: If setup() has not been called.

        ### Note:
        Use returned class directly: Data(user=user, data="text")
        NOT as: db.Data(user=user, data="text")
        """
        if not self._is_setup:
            raise RuntimeError("DatabaseManager not initialized. Call setup() first.")
        return self._data_entity

    @property
    def db_path(self) -> Path:
        """Get database file path.

        ### Returns:
        * Path - Path to database file.
        """
        return self._db_path

    @property
    def is_setup(self) -> bool:
        """Check if database manager is initialized.

        ### Returns:
        * bool - True if setup() has been called successfully.
        """
        return self._is_setup

    def setup(self) -> None:
        """Initialize database and entity mappings.

        Creates Database instance, binds to SQLite, defines entities,
        and generates table mappings. After this call, entity classes
        are accessible via user_entity and data_entity properties.

        ### Raises:
        * RuntimeError: If already initialized.
        """
        if self._is_setup:
            raise RuntimeError("DatabaseManager already initialized.")

        # Create Database instance
        self._db = Database()

        # Define entities
        self._user_entity, self._data_entity = define_entities(self._db)

        # Bind to SQLite
        self._db.bind(
            provider="sqlite",
            filename=str(self._db_path),
            create_db=True,
        )

        # Generate mappings and create tables
        self._db.generate_mapping(create_tables=self._create_tables)

        self._is_setup = True

    def get_stats(self) -> dict:
        """Get database statistics.

        ### Returns:
        * dict - Dictionary with database statistics:
            - 'user_count': int - Number of users
            - 'data_count': int - Number of data entries
            - 'db_size': int - Database file size in bytes
            - 'db_exists': bool - Whether database file exists

        ### Raises:
        * RuntimeError: If setup() has not been called.
        """
        if not self._is_setup:
            raise RuntimeError("DatabaseManager not initialized. Call setup() first.")

        with db_session:
            user_count = self._user_entity.select().count()
            data_count = self._data_entity.select().count()

        db_exists = self._db_path.exists()
        db_size = self._db_path.stat().st_size if db_exists else 0

        return {
            "user_count": user_count,
            "data_count": data_count,
            "db_size": db_size,
            "db_exists": db_exists,
        }

    def clear_data(self) -> None:
        """Clear all data from database (delete all records).

        Removes all records from Data and User tables while preserving
        table structure.

        ### Raises:
        * RuntimeError: If setup() has not been called.

        ### Note:
        This operation is irreversible. Use with caution.
        """
        if not self._is_setup:
            raise RuntimeError("DatabaseManager not initialized. Call setup() first.")

        with db_session:
            # Delete all Data entries first (foreign key constraint)
            self._data_entity.select().delete(bulk=True)
            # Delete all Users
            self._user_entity.select().delete(bulk=True)

    def __repr__(self) -> str:
        """String representation of DatabaseManager.

        ### Returns:
        * str - Formatted string representation.
        """
        status = "initialized" if self._is_setup else "not initialized"
        return f"<DatabaseManager: {self._db_path.name} ({status})>"


# #[EOF]#######################################################################

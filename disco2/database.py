# -*- coding: utf-8 -*-
"""
database.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 19.10.2025, 19:15:12

Purpose:
"""
from inspect import currentframe
from disco2.core import App
import disco2.pony312
import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

from typing import Any, Optional
from .jsktoolbox.raisetool import Raise
from .jsktoolbox.attribtool import ReadOnlyClass
from .jsktoolbox.edmctool.logs2 import LoggingComponentMixin, LoggingServer
from .pony312.orm.core import (
    Database,
    PrimaryKey,
    Required,
    Set,
    db_session,
    select,
    avg,
    sql_debug,
)


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 database keys class."""

    DB_PATH: str = "__database_path__"
    DB: str = "__database__"


class DatabaseManager(LoggingComponentMixin):
    """Database manager for Disco2 plugin."""

    def __init__(self, app: App) -> None:

        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        db_path = f"{app.plugin_dir}/data/disco2_database.db"
        self._set_data(key=_Keys.DB_PATH, value=db_path, set_default_type=str)

        # self.connection = self._connect_to_database(db_path)

    def _create_database(self) -> None:
        """Establish a database connection.

        ### Arguments:
        * path: str - The path to the database file.

        ### Returns:
        * DatabaseConnection - The established database connection.
        """
        # Implementation for establishing a database connection
        
        db=Database()

    @property
    def db_path(self) -> str:
        """Get the database path.

        ### Returns:
        * str - The path to the database file.
        """
        db_path: Optional[str] = self._get_data(key=_Keys.DB_PATH, default="")
        if not db_path:
            raise Raise.error(
                "Database path is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return db_path


class DbProcessor(LoggingComponentMixin):
    """Database processor for handling database operations."""

    def __init__(self, app: App, db_manager: DatabaseManager) -> None:

        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        self.db_manager = db_manager

    def execute_query(self, query: str, params: tuple = ()) -> Any:
        """Execute a database query.

        ### Arguments:
        * query: str - The SQL query to execute.
        * params: tuple - The parameters for the SQL query.

        ### Returns:
        * Any - The result of the query execution.
        """
        # Implementation for executing a database query
        pass


# #[EOF]#######################################################################

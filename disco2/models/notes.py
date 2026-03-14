# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-20

Purpose: Notes-related ORM entity definitions for Elite Dangerous exploration data.
"""

from typing import Optional

from disco2.pony312.orm.core import PrimaryKey, Required, Set, Optional as OptionalField


def define_note_entities(db, TSystem, TBody) -> tuple:
    """Define and bind notes-related entity classes to the database instance.

    ### Arguments:
    * db: Database - Pony ORM database instance to bind entities to.
    * TSystem: type - Already-defined TSystem entity class.
    * TBody: type - Already-defined TBody entity class.

    ### Returns:
    tuple - (TNotes, TBodyNotes, TSystemNotes)
    """

    class TNotes(db.Entity):
        """Notes entity for storing user-defined text notes.

        Central text storage for notes attached to bodies or systems.
        Contains only a primary key and the note text. Linked exclusively
        via TBodyNotes or TSystemNotes junction entities (one-to-one each).
        """

        _table_: str = "notes"

        id = PrimaryKey(int, size=64, auto=True)
        note = OptionalField(str, default="")

        # Relationships One-To-One (back-references)
        body_note = OptionalField("TBodyNotes")
        system_note = OptionalField("TSystemNotes")

    class TBodyNotes(db.Entity):
        """Junction entity linking TBody to TNotes (one-to-one).

        Index table that connects a celestial body entity to a single notes
        entry. Enforces one-to-one cardinality between TBody and TNotes.
        """

        _table_: str = "body_notes"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships One-To-One
        body = Required(TBody, index=True)
        note = Required(TNotes)

    class TSystemNotes(db.Entity):
        """Junction entity linking TSystem to TNotes (one-to-one).

        Index table that connects a star system entity to a single notes
        entry. Enforces one-to-one cardinality between TSystem and TNotes.
        """

        _table_: str = "system_notes"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships One-To-One
        note = Required(TNotes)
        system = Required(TSystem, index=True)

    return (TNotes, TBodyNotes, TSystemNotes)


# #[EOF]#######################################################################

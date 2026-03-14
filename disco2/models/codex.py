# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-20

Purpose: Codex-related ORM entity definitions for Elite Dangerous exploration data.
"""

from typing import Optional

from disco2.pony312.orm.core import PrimaryKey, Required, Set, Optional as OptionalField


def define_codex_entities(db, TSystem, TBody) -> tuple:
    """Define and bind codex-related entity classes to the database instance.

    ### Arguments:
    * db: Database - Pony ORM database instance to bind entities to.
    * TSystem: type - Already-defined TSystem entity class.
    * TBody: type - Already-defined TBody entity class.

    ### Returns:
    tuple - (TSystemCodex, TBodyCodex)
    """

    class TSystemCodex(db.Entity):
        """System-level Codex discovery entity."""

        _table_: str = "system_codex"

        id = PrimaryKey(int, size=64, auto=True)

        category = OptionalField(str)
        category_localised = OptionalField(str)
        entry_id = Required(int, index=True)
        is_new_entry = Required(bool, default=False)
        latitude = OptionalField(float, nullable=True)
        longitude = OptionalField(float, nullable=True)
        name = Required(str)
        name_localised = OptionalField(str, nullable=True)
        nearest_destination = OptionalField(str, nullable=True)
        nearest_destination_localised = OptionalField(str, nullable=True)
        region = OptionalField(str, nullable=True)
        region_localised = OptionalField(str, nullable=True)
        sub_category = OptionalField(str, nullable=True)
        sub_category_localised = OptionalField(str, nullable=True)
        voucher_amount = Required(int, default=0)
        # Check:
        # "Traits":[ "o_l_turn01_idle", "o_l_turn01_observe" ]
        # NewTraitsDiscovered:true/false

        # Relationships Many-To-One
        system = Required(TSystem)

    class TBodyCodex(db.Entity):
        """Body-level Codex discovery entity."""

        _table_: str = "body_codex"

        id = PrimaryKey(int, size=64, auto=True)

        category = OptionalField(str)
        category_localised = OptionalField(str)
        entry_id = Required(int, index=True)
        is_new_entry = Required(bool, default=False)
        latitude = OptionalField(float, nullable=True)
        longitude = OptionalField(float, nullable=True)
        name = Required(str)
        name_localised = OptionalField(str, nullable=True)
        nearest_destination = OptionalField(str, nullable=True)
        nearest_destination_localised = OptionalField(str, nullable=True)
        region = OptionalField(str, nullable=True)
        region_localised = OptionalField(str, nullable=True)
        sub_category = OptionalField(str, nullable=True)
        sub_category_localised = OptionalField(str, nullable=True)
        voucher_amount = Required(int, default=0)

        # Relationships Many-To-One
        body = Required(TBody)

    return (TSystemCodex, TBodyCodex)


# #[EOF]#######################################################################

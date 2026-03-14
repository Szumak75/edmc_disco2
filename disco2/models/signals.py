# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-20

Purpose: Signal-related ORM entity definitions for Elite Dangerous exploration data.
"""

from typing import List, cast

from disco2.pony312.orm.core import PrimaryKey, Required, Set, Optional as OptionalField


def define_signal_entities(db, TBody) -> tuple:
    """Define and bind signal-related entity classes to the database instance.

    ### Arguments:
    * db: Database - Pony ORM database instance to bind entities to.
    * TBody: type - Already-defined TBody entity class.

    ### Returns:
    tuple - (TSignal, TBodySignals)
    """

    class TSignal(db.Entity):
        """Individual surface signal detected during detailed scans.

        Represents a specific type of signal detected on a celestial body's surface,
        including its classification (biological, geological, human), localized name,
        and occurrence count. Signals indicate points of interest for exploration
        and potential data collection opportunities.
        """

        _table_: str = "signals"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships Many-To-One
        body_signals = Required("TBodySignals")

        type = Required(str)
        type_localised = OptionalField(str, nullable=True)
        count = Required(int, default=0)

        def __repr__(self) -> str:
            """String representation of Signal entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TSignal(id={self.id}, type='{self.type}', count={self.count})"

    class TBodySignals(db.Entity):
        """Surface scan signals aggregation for celestial bodies.

        Aggregates all surface signals detected during detailed surface scans,
        including biological, geological, and human signals. Each signal type
        is tracked with its count, providing overview of surface features and
        points of interest for exploration and data collection.
        """

        _table_: str = "body_signals"

        id = PrimaryKey(int, size=64, auto=True)
        body = Required(TBody)

        # Relationships One-To-Many
        signals = Set(TSignal)

        @property
        def count_bio_signals(self) -> int:
            """Count biological signals.

            ### Returns:
            int - Number of biological signals.
            """
            for sig in cast(List[TSignal], self.signals):
                if sig.type == "$SAA_SignalType_Biological;":
                    return cast(int, sig.count)
                # if sig.type_localised == "Biological":
                #     return cast(int, sig.count)
            return 0

        @property
        def count_geo_signals(self) -> int:
            """Count geological signals.

            ### Returns:
            int - Number of geological signals.
            """
            for sig in cast(List[TSignal], self.signals):
                if sig.type == "$SAA_SignalType_Geological;":
                    return cast(int, sig.count)
                # if sig.type_localised == "Geological":
                #     return cast(int, sig.count)
            return 0

        @property
        def count_human_signals(self) -> int:
            """Count human signals.

            ### Returns:
            int - Number of human signals.
            """
            for sig in cast(List[TSignal], self.signals):
                if sig.type == "$SAA_SignalType_Human;":
                    return cast(int, sig.count)
                # if sig.type_localised == "Human":
                #     return cast(int, sig.count)
            return 0

        @property
        def count_other_signals(self) -> int:
            """Count other signals.

            ### Returns:
            int - Number of other signals.
            """
            for sig in cast(List[TSignal], self.signals):
                if sig.type == "$SAA_SignalType_Other;":
                    return cast(int, sig.count)
            return 0

        def __repr__(self) -> str:
            """String representation of BodySignals entity.

            ### Returns:
            str - Formatted string representation.
            """
            return (
                f"TBodySignals(signals_count={len(cast(List[TSignal], self.signals))})"
            )

    return (TSignal, TBodySignals)


# #[EOF]#######################################################################

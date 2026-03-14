# -*- coding: utf-8 -*-
"""Pony ORM entity definitions for Elite Dangerous exploration data."""

import sys
import disco2.pony312
import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

sys.modules["pony"] = disco2.pony312
sys.modules["pony.orm"] = disco2.pony312.orm
sys.modules["pony.orm.dbproviders"] = disco2.pony312.orm.dbproviders

from disco2.models.helpers import timestamp_formatter, date_formatter
from disco2.models.system import define_system_entities
from disco2.models.body import define_body_entities
from disco2.models.signals import define_signal_entities
from disco2.models.bio import define_bio_entities
from disco2.models.codex import define_codex_entities
from disco2.models.notes import define_note_entities
from disco2.models.probes import define_probe_entities


def define_entities_star_system(db):
    """Define and bind all entity classes to the database instance.

    Creates entity classes for Elite Dangerous exploration data storage,
    including systems, bodies, features, signals, biological discoveries,
    and codex entries. All entities are bound to the provided database
    instance and configured with appropriate relationships.

    This function must be called before calling db.generate_mapping() to
    create the actual database schema.

    ### Arguments:
    * db: Database - Pony ORM database instance to bind entities to.

    ### Returns:
    Tuple - Tuple containing all entity classes in the following order:
           (TSystem, TSystemFeatures, TBody, TBodyFeatures, TSignal,
            TBodySignals, TGenusScan, TGenus, TBodyGenuses, TCodex, TBodyCodexes,
            TNotes, TBodyNotes, TSystemNotes)
    """
    TSystem, TSystemFeatures, TSystemFactions = define_system_entities(db)
    (
        TBody,
        TBodyFeatures,
        TBodyAtmosphereComposition,
        TBodyParents,
        TBodyComposition,
        TBodyMaterials,
        TBodyRings,
    ) = define_body_entities(db, TSystem)
    TSignal, TBodySignals = define_signal_entities(db, TBody)
    TGenusScan, TGenus, TBodyGenuses = define_bio_entities(db, TBody)
    TSystemCodex, TBodyCodex = define_codex_entities(db, TSystem, TBody)
    TNotes, TBodyNotes, TSystemNotes = define_note_entities(db, TSystem, TBody)
    (TProbes,) = define_probe_entities(db)

    return (
        TSystem,
        TSystemFeatures,
        TSystemFactions,
        TBody,
        TBodyFeatures,
        TSignal,
        TBodySignals,
        TGenusScan,
        TGenus,
        TBodyGenuses,
        TBodyRings,
        TBodyMaterials,
        TBodyParents,
        TBodyComposition,
        TBodyAtmosphereComposition,
        TSystemCodex,
        TBodyCodex,
        TNotes,
        TBodyNotes,
        TSystemNotes,
        TProbes,
    )


__all__ = [
    'define_entities_star_system',
    'timestamp_formatter',
    'date_formatter',
]

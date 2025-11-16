# -*- coding: utf-8 -*-
"""
keys.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 16.11.2025, 02:42:38

Purpose:
"""

from typing import Dict
from disco2.jsktoolbox.attribtool import ReadOnlyClass


# #[Key Definitions]###########################################################
class EDMCKeys(object, metaclass=ReadOnlyClass):
    """EDMC standard keys definitions."""

    CMDREVENT = "CmdrEvent"
    CMDR = "Cmdr"
    SHIP = "Ship"
    SHIP_ID = "ShipID"
    SHIP_NAME = "ShipName"
    SHIP_TYPE = "ShipType"
    SYSTEM_ADDRESS = "SystemAddress"
    SYSTEM_NAME = "SystemName"
    BODY_NAME = "BodyName"
    BODY_ID = "BodyID"
    BODY_TYPE = "BodyType"
    BODY_IS_MAIN_STAR = "BodyIsMainStar"
    TIMESTAMP = "Timestamp"
    EVENT = "Event"
    EVENT_RAW = "EventRaw"
    EVENT_ID = "EventID"
    EVENT_TYPE = "EventType"

    DOCKED = "Docked"
    STATION_NAME = "StationName"
    STATION_TYPE = "StationType"
    STAR_POS = "StarPos"
    BODY_COUNT = "BodyCount"
    BODY_COUNT_NON_BODY = "NonBodyCount"

    # Event Filter
    unwanted_event_filter: Dict[str, bool] = {
        "Docked": True,
        "DockingDenied": True,
        "DockingGranted": True,
        "DockingRequested": True,
        "Fileheader": True,
        "LoadGame": True,
        "MissionAbandoned": True,
        "MissionAccepted": True,
        "MissionCompleted": True,
        "MissionFailed": True,
        "MissionRedirected": True,
        "Missions": True,
        "ModuleBuy": True,
        "ModuleBuyRemote": True,
        "ModuleRetrieve": True,
        "ModuleRetrieveRemote": True,
        "ModuleSell": True,
        "ModuleSellRemote": True,
        "ModuleStore": True,
        "ModuleStoreRemote": True,
        "ModuleSwap": True,
        "ModuleSwapRemote": True,
        "Music": True,
        "NpcCrewPaidWage": True,
        "OutfittingBuy": True,
        "OutfittingModify": True,
        "OutfittingRepair": True,
        "OutfittingSell": True,
        "ReceiveText": True,
        "RefuelAll": True,
        "Repair": True,
        "RepairAll": True,
        "ReservoirReplenished": True,
        "SendText": True,
        "ShipLocker": True,
        "ShipLockerBuy": True,
        "ShipLockerBuyRemote": True,
        "ShipLockerRetrieve": True,
        "ShipLockerRetrieveRemote": True,
        "ShipLockerSell": True,
        "ShipLockerSellRemote": True,
        "ShipLockerStore": True,
        "ShipLockerStoreRemote": True,
        "ShipLockerSwap": True,
        "ShipLockerSwapRemote": True,
        "ShipLockerTransfer": True,
        "ShipLockerTransferRemote": True,
        "ShipyardBuy": True,
        "ShipyardNew": True,
        "ShipyardSell": True,
        "ShipyardSwap": True,
        "ShipyardTransfer": True,
        "Statistics": True,
        "Undocked": True,
    }


# #[EOF]#######################################################################

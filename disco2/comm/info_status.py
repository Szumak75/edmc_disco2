# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-03-04

Purpose: Info and Status Message Parsers for EDMC events.
"""

from email import message
from typing import Any, Dict
from tkinter import font as tkFont

from disco2.comm.messages import InfoMessage, StatusMessage
from disco2.jsktoolbox.attribtool import NoNewAttributes
from disco2.keys import EDEventNames, EDKeys, EDMCEventFilter
from disco2.tools import DateTimeHelper


class StatusMessageParser(NoNewAttributes):
    """Status Message Parser."""

    # #[STATIC/CLASS METHODS]##############################################################

    @staticmethod
    def parse(event_type: str, raw_data: Dict[str, Any]) -> StatusMessage:
        """Parse an EDMC event and return an appropriate StatusMessage.

        ### Arguments:
        * event_type: str - The name of the EDMC event to parse.
        * raw_data: Dict[str, Any] - Raw event data dictionary from EDMC.

        ### Returns:
        StatusMessage - Parsed message object with optional formatting attributes.
        """

        status_msg = StatusMessage(message="")  # Default empty message

        if event_type in (EDEventNames.DOCKED, EDEventNames.UNDOCKED):
            station_name = raw_data.get(EDKeys.STATION_NAME, "Unknown Station")
            station_type = raw_data.get(EDKeys.STATION_TYPE, "Unknown Type")
            event = "Docked" if event_type == EDEventNames.DOCKED else "Undocked"
            message: str = f"⛴️ {event} at {station_name} ({station_type})"

            status_msg = StatusMessage(
                message=message,
                timeout=10.0,
            )
        elif event_type in (
            EDEventNames.DOCKING_GRANTED,
            EDEventNames.DOCKING_REQUESTED,
            EDEventNames.DOCKING_CANCELLED,
            EDEventNames.DOCKING_TIMEOUT,
        ):
            station_name = raw_data.get(EDKeys.STATION_NAME, "Unknown Station")
            station_type = raw_data.get(EDKeys.STATION_TYPE, "Unknown Type")
            _labels: Dict[str, str] = {
                EDEventNames.DOCKING_GRANTED: "Docking Granted",
                EDEventNames.DOCKING_REQUESTED: "Docking Requested",
                EDEventNames.DOCKING_CANCELLED: "Docking Cancelled",
                EDEventNames.DOCKING_TIMEOUT: "Docking Timeout",
            }
            event = _labels.get(event_type, "")

            message = f"⛴️ {event} at {station_name} ({station_type})"

            status_msg = StatusMessage(
                message=message,
                timeout=10.0,
            )

        return status_msg


class InfoMessageParser(NoNewAttributes):
    """Info Message Parser."""

    # #[STATIC/CLASS METHODS]##############################################################

    @staticmethod
    def parse(event_type: str, raw_data: Dict[str, Any]) -> InfoMessage:
        """Parse an EDMC event and return an appropriate InfoMessage.

        ### Arguments:
        * event_type: str - The name of the EDMC event to parse.
        * raw_data: Dict[str, Any] - Raw event data dictionary from EDMC.

        ### Returns:
        InfoMessage - Parsed message object with optional formatting attributes.
        """

        info_msg = InfoMessage(message="")  # Default empty message

        # Pre-format timestamp if available
        time_str: str = raw_data.get(EDKeys.TIMESTAMP, "")
        if time_str:
            time_str = f"{DateTimeHelper.date_formatter(time_str)}: "

        if event_type == EDEventNames.FRIENDS:
            info_msg = InfoMessage(
                message=f"{time_str}Commander {raw_data.get(EDKeys.NAME, 'Unknown')} is {str(raw_data.get(EDKeys.STATUS, 'unknown')).lower()} now.",
                foreground_color=(
                    "green" if raw_data.get(EDKeys.STATUS) == "Online" else "gray"
                ),
            )
        elif event_type == EDEventNames.RECEIVE_TEXT:
            tmp_msg: str = raw_data.get(EDKeys.MESSAGE, "")
            if tmp_msg.startswith("$Pirate_HunterHostile"):
                info_msg = InfoMessage(
                    message=f"{time_str}💀 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} message received: {raw_data.get(EDKeys.MESSAGE_LOCALISED, '')}",
                )
            elif tmp_msg.startswith("$Pirate_StartInterdiction"):
                info_msg = InfoMessage(
                    message=f"{time_str}⚠️ Interdiction by {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} started!",
                    foreground_color="yellow",
                )
            elif tmp_msg.startswith("$Pirate_OnDeclarePiracyAttack"):
                info_msg = InfoMessage(
                    message=f"{time_str}⚔️ Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} declared piracy against you!",
                    foreground_color="red",
                )
            elif tmp_msg.startswith("$Pirate_Arrival"):
                info_msg = InfoMessage(
                    message=f"{time_str}🚨 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} has arrived!",
                    foreground_color="red",
                )
            elif tmp_msg.startswith("$Pirate_OnEnemyShipDetection"):
                info_msg = InfoMessage(
                    message=f"{time_str}👀 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} detected your ship!",
                    foreground_color="yellow",
                )
            elif tmp_msg.startswith("$Pirate_OnStartScanCargo"):
                info_msg = InfoMessage(
                    message=f"{time_str}📦 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} started scanning your cargo!",
                    foreground_color="yellow",
                )
            elif tmp_msg.startswith("$Pirate_OnCargoFound"):
                info_msg = InfoMessage(
                    message=f"{time_str}📦 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} found your cargo!",
                    foreground_color="yellow",
                )
            elif tmp_msg.startswith("$Pirate_UnprovokedAttack"):
                info_msg = InfoMessage(
                    message=f"{time_str}⚔️ Unprovoked attack by {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')}!",
                    foreground_color="red",
                )
            elif tmp_msg.startswith("$Pirate_LargeCargoIgnoreThreat"):
                info_msg = InfoMessage(
                    message=f"{time_str}⚠️ Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} found your large cargo!",
                    foreground_color="yellow",
                )
            elif tmp_msg.startswith("$Pirate_OnTargetFleeing"):
                info_msg = InfoMessage(
                    message=f"{time_str}🏃 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} is fleeing!",
                    foreground_color="yellow",
                )
        elif event_type == EDEventNames.UNDER_ATTACK:
            info_msg = InfoMessage(
                message=f"{time_str}🚨 Under attack! Stay alert!",
                foreground_color="red",
                font=tkFont.Font(weight="bold"),
            )
        elif event_type == EDEventNames.DOCKING_DENIED:
            info_msg = InfoMessage(
                message=f"{time_str}⛔ Docking denied! Check your ship status and surroundings.",
                foreground_color="orange",
            )
        elif event_type == EDEventNames.FSS_SIGNAL_DISCOVERED:
            tmp_msg = raw_data.get(EDKeys.SIGNAL_NAME, "")
            if tmp_msg.startswith("$Fixed_Event_Life_Cloud"):
                info_msg = InfoMessage(
                    message=f"{time_str}🔍 {raw_data.get(EDKeys.SIGNAL_NAME_LOCALISED, '')}",
                    foreground_color="blue",
                    font=tkFont.Font(weight="bold"),
                )
        # Vessel Events
        elif event_type in EDMCEventFilter.vessel_event_filter:
            if event_type == EDEventNames.LIFTOFF:
                if raw_data.get(EDKeys.ON_PLANET, False):
                    info_msg = InfoMessage(message=f"{time_str}🚀 Vessel Liftoff")
            elif event_type == EDEventNames.TOUCHDOWN:
                if raw_data.get(EDKeys.ON_PLANET, False):
                    info_msg = InfoMessage(message=f"{time_str}🛬 Vessel Touchdown")
            elif event_type == EDEventNames.APPROACH_BODY:
                info_msg = InfoMessage(
                    message=f"{time_str}🌍 Approaching {raw_data.get(EDKeys.BODY, 'Unknown Body')}",
                )
            elif event_type == EDEventNames.LEAVE_BODY:
                info_msg = InfoMessage(
                    message=f"{time_str}🌌 Leaving {raw_data.get(EDKeys.BODY, 'Unknown Body')}",
                )
            elif event_type == EDEventNames.APPROACH_SETTLEMENT:
                info_msg = InfoMessage(
                    message=f"{time_str}🏙️ Approaching {raw_data.get(EDKeys.NAME, 'Unknown Settlement')} on body: {raw_data.get(EDKeys.BODY_NAME, 'Unknown Body')}",
                )
            elif event_type == EDEventNames.CARRIER_JUMP:
                info_msg = InfoMessage(
                    message=f"{time_str}💫 Carrier Jump to {raw_data.get(EDKeys.SYSTEM_ALLEGIANCE, 'Unknown Allegiance')} system: {raw_data.get(EDKeys.STAR_SYSTEM, 'Unknown System')}",
                )
            elif event_type == EDEventNames.FSD_JUMP:
                info_msg = InfoMessage(
                    message=f"{time_str}💫 FSD Jump to {raw_data.get(EDKeys.SYSTEM_ALLEGIANCE, 'Unknown Allegiance')} system: {raw_data.get(EDKeys.STAR_SYSTEM, 'Unknown System')}",
                )
            elif event_type == EDEventNames.SUPERCRUISE_ENTRY:
                info_msg = InfoMessage(
                    message=f"{time_str}🚀 Entering Supercruise in {raw_data.get(EDKeys.STAR_SYSTEM, 'Unknown System')}",
                )
            elif event_type == EDEventNames.SUPERCRUISE_EXIT:
                message = f"{time_str}🚀 Exiting Supercruise in {raw_data.get(EDKeys.STAR_SYSTEM, 'Unknown System')}, Body: {raw_data.get(EDKeys.BODY, 'Unknown Body')}"
                if raw_data.get(EDKeys.BODY_TYPE, "Null") != "Null":
                    message += (
                        f", Body Type: {raw_data.get(EDKeys.BODY_TYPE, 'Unknown Type')}"
                    )
                info_msg = InfoMessage(
                    message=message,
                )
        # Collected Events
        elif event_type in EDMCEventFilter.collected_event_filter:
            if event_type == EDEventNames.MATERIAL_COLLECTED:
                info_msg = InfoMessage(
                    message=f"{time_str}🔬 Materials Collected - Category: {raw_data.get(EDKeys.CATEGORY, 'Unknown')}, Name: {raw_data.get(EDKeys.NAME_LOCALISED, 'Unknown')}, Count: {raw_data.get(EDKeys.COUNT, 'Unknown')}",
                )
            elif event_type == EDEventNames.COLLECT_CARGO:
                if raw_data.get(EDKeys.STOLEN) == "false":
                    info_msg = InfoMessage(
                        message=f"{time_str}📦 Cargo Collected - Type: {raw_data.get(EDKeys.TYPE_LOCALISED, 'Unknown')}",
                    )
                else:
                    info_msg = InfoMessage(
                        message=f"{time_str}📦 Stolen Cargo Collected - Type: {raw_data.get(EDKeys.TYPE_LOCALISED, 'Unknown')}",
                        foreground_color="red",
                    )
            elif event_type == EDEventNames.COLLECT_ITEMS:
                if raw_data.get(EDKeys.STOLEN) == "false":
                    info_msg = InfoMessage(
                        message=f"{time_str}📦 Items Collected - Type: {raw_data.get(EDKeys.TYPE_LOCALISED, 'Unknown')}, Name: {raw_data.get(EDKeys.NAME_LOCALISED, 'Unknown')}, Count: {raw_data.get(EDKeys.COUNT, 'Unknown')}",
                    )
                else:
                    info_msg = InfoMessage(
                        message=f"{time_str}📦 Stolen Items Collected - Type: {raw_data.get(EDKeys.TYPE_LOCALISED, 'Unknown')}, Name: {raw_data.get(EDKeys.NAME_LOCALISED, 'Unknown')}, Count: {raw_data.get(EDKeys.COUNT, 'Unknown')}",
                        foreground_color="red",
                    )

        return info_msg


# #[EOF]#######################################################################

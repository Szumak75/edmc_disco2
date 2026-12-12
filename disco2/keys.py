# -*- coding: utf-8 -*-
"""
keys.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-11-16

Purpose: Elite Dangerous standard keys and event definitions.

Provides comprehensive constant definitions for Elite Dangerous journal keys,
event names, scan types, and EDMC event filters. These constants ensure
type-safe access to journal data and consistent event processing.
"""

from logging import WARNING
from typing import Dict
from disco2.jsktoolbox.attribtool import ReadOnlyClass


# #[KEY DEFINITIONS]###########################################################


class EDKeys(object, metaclass=ReadOnlyClass):
    """ED standard keys definitions."""

    ABANDONED: str = "Abandoned"
    ABSOLUTE_MAGNITUDE: str = "AbsoluteMagnitude"
    ACTIVATED: str = "Activated"
    ACTIVE: str = "Active"
    ACTIVE_FINE: str = "ActiveFine"
    ACTIVE_STATES: str = "ActiveStates"
    ADDED: str = "Added"
    AGE_MY: str = "Age_MY"
    ALLEGIANCE: str = "Allegiance"
    ALL_FINES: str = "AllFines"
    ALLIANCE: str = "Alliance"
    ALLOW_NOTORIOUS: str = "AllowNotorious"
    ALTITUDE: str = "Altitude"
    AMMO_IN_CLIP: str = "AmmoInClip"
    AMMO_IN_HOPPER: str = "AmmoInHopper"
    AMOUNT: str = "Amount"
    APPLY_EXPERIMENTAL_EFFECT: str = "ApplyExperimentalEffect"
    ASCENDING_NODE: str = "AscendingNode"
    ASSASSINATION_PROFITS: str = "Assassination_Profits"
    ASSASSINATIONS: str = "Assassinations"
    ASSETS_SOLD: str = "Assets_Sold"
    ASSETS_TRADED_IN: str = "Assets_Traded_In"
    ASSETS_TRADED_OUT: str = "Assets_Traded_Out"
    ATMOSPHERE: str = "Atmosphere"
    ATMOSPHERE_COMPOSITION: str = "AtmosphereComposition"
    ATMOSPHERE_TYPE: str = "AtmosphereType"
    AVAILABLE_BALANCE: str = "AvailableBalance"
    AVERAGE_PROFIT: str = "Average_Profit"
    AVG_PRICE_PAID: str = "AvgPricePaid"
    AWARDING_FACTION: str = "AwardingFaction"
    AWARDING_FACTION_LOCALISED: str = "AwardingFaction_Localised"
    AXIAL_TILT: str = "AxialTilt"
    BANK_ACCOUNT: str = "Bank_Account"
    BANKRUPT: str = "Bankrupt"
    BARY_CENTRE: str = "BaryCentre"
    BASE_VALUE: str = "BaseValue"
    BIO_DATA: str = "BioData"
    BLACK_MARKET: str = "BlackMarket"
    BLACK_MARKETS_PROFITS: str = "Black_Markets_Profits"
    BLACK_MARKETS_TRADED_WITH: str = "Black_Markets_Traded_With"
    BLUEPRINT_ID: str = "BlueprintID"
    BLUEPRINT_NAME: str = "BlueprintName"
    BODIES: str = "Bodies"
    BODY: str = "Body"
    BODY_COUNT: str = "BodyCount"
    BODY_ID: str = "BodyID"
    BODY_NAME: str = "BodyName"
    BODY_TYPE: str = "BodyType"
    BONUS: str = "Bonus"
    BOOST_USED: str = "BoostUsed"
    BOOST_VALUE: str = "BoostValue"
    BOUGHT_AT_MARKET: str = "BoughtAtMarket"
    BOUNTIES_CLAIMED: str = "Bounties_Claimed"
    BOUNTIES_RECEIVED: str = "Bounties_Received"
    BOUNTY: str = "Bounty"
    BOUNTY_HUNTING_PROFIT: str = "Bounty_Hunting_Profit"
    BROKER_PERCENTAGE: str = "BrokerPercentage"
    BROKER_TYPE: str = "BrokerType"
    BUILD: str = "build"
    BUNDLE_ID: str = "BundleID"
    BUY_ITEM: str = "BuyItem"
    BUY_ITEM_LOCALISED: str = "BuyItem_Localised"
    BUY_PRICE: str = "BuyPrice"
    CALLSIGN: str = "Callsign"
    CANCEL_TRADE: str = "CancelTrade"
    CAPTAIN: str = "Captain"
    CARGO: str = "Cargo"
    CARGO_CAPACITY: str = "CargoCapacity"
    CARGO_SPACE_RESERVED: str = "CargoSpaceReserved"
    CARGO_TYPE: str = "CargoType"
    CARGO_TYPE_LOCALISED: str = "CargoType_Localised"
    CARRIER_BALANCE: str = "CarrierBalance"
    CARRIER_DOCKING_ACCESS: str = "CarrierDockingAccess"
    CARRIER_ID: str = "CarrierID"
    CARRIER_NAME: str = "CarrierName"
    CARRIER_TYPE: str = "CarrierType"
    CATEGORY: str = "Category"
    CATEGORY_LOCALISED: str = "Category_Localised"
    CGID: str = "CGID"
    CHANNEL: str = "Channel"
    CITIZENS_MURDERED: str = "Citizens_Murdered"
    CLASS: str = "Class"
    COCKPIT_BREACH: str = "CockpitBreach"
    COMBAT: str = "Combat"
    COMBAT_BOND_PROFITS: str = "Combat_Bond_Profits"
    COMBAT_BONDS: str = "Combat_Bonds"
    COMBAT_RANK: str = "CombatRank"
    COMMANDER: str = "Commander"
    COMMODITIES: str = "Commodities"
    COMMODITY: str = "Commodity"
    COMMODITY_LOCALISED: str = "Commodity_Localised"
    COMMODITY_REWARD: str = "CommodityReward"
    COMPLETE: str = "Complete"
    COMPONENTS: str = "Components"
    COMPOSITION: str = "Composition"
    CONFLICT_PROGRESS: str = "ConflictProgress"
    CONFLICTS: str = "Conflicts"
    CONFLICT_ZONE_HIGH: str = "ConflictZone_High"
    CONFLICT_ZONE_HIGH_WINS: str = "ConflictZone_High_Wins"
    CONFLICT_ZONE_LOW: str = "ConflictZone_Low"
    CONFLICT_ZONE_LOW_WINS: str = "ConflictZone_Low_Wins"
    CONFLICT_ZONE_MEDIUM: str = "ConflictZone_Medium"
    CONFLICT_ZONE_MEDIUM_WINS: str = "ConflictZone_Medium_Wins"
    CONFLICT_ZONE_TOTAL: str = "ConflictZone_Total"
    CONFLICT_ZONE_TOTAL_WINS: str = "ConflictZone_Total_Wins"
    CONSTRUCTION_COMPLETE: str = "ConstructionComplete"
    CONSTRUCTION_FAILED: str = "ConstructionFailed"
    CONSTRUCTION_PROGRESS: str = "ConstructionProgress"
    CONSUMABLES: str = "Consumables"
    CONTENT: str = "Content"
    CONTENT_LOCALISED: str = "Content_Localised"
    CONTRIBUTIONS: str = "Contributions"
    CONTROLLING_POWER: str = "ControllingPower"
    CORROSION_REPAIRED: str = "CorrosionRepaired"
    COST: str = "Cost"
    COUNT: str = "Count"
    COUNT_OF_USED_ENGINEERS: str = "Count_Of_Used_Engineers"
    CQC: str = "CQC"
    CRAFTING: str = "Crafting"
    CREDITS: str = "Credits"
    CREW: str = "Crew"
    CREW_ID: str = "CrewID"
    CREW_NAME: str = "CrewName"
    CREW_ROLE: str = "CrewRole"
    CRIME: str = "Crime"
    CRIME_TYPE: str = "CrimeType"
    CURRENT_GOALS: str = "CurrentGoals"
    CURRENT_RANK: str = "CurrentRank"
    CURRENT_RANK_NAME: str = "CurrentRankName"
    CURRENT_RANK_NAME_LOCALISED: str = "CurrentRankName_Localised"
    CURRENT_STATE: str = "CurrentState"
    CURRENT_TOTAL: str = "CurrentTotal"
    CURRENT_WEALTH: str = "Current_Wealth"
    DATA: str = "Data"
    DATA_SOLD: str = "Data_Sold"
    DATA_STOLEN: str = "Data_Stolen"
    DEPARTURE_TIME: str = "DepartureTime"
    DEPOSIT: str = "Deposit"
    DESTINATION_LOCATION: str = "DestinationLocation"
    DESTINATION_SETTLEMENT: str = "DestinationSettlement"
    DESTINATION_STATION: str = "DestinationStation"
    DESTINATION_SYSTEM: str = "DestinationSystem"
    DIRECTION: str = "Direction"
    DISCOVERED: str = "Discovered"
    DISCOVERY_NUMBER: str = "DiscoveryNumber"
    DISTANCE: str = "Distance"
    DISTANCE_FROM_ARRIVAL_LS: str = "DistanceFromArrivalLS"
    DIST_FROM_STAR_LS: str = "DistFromStarLS"
    DOCKED: str = "Docked"
    DOCKING_ACCESS: str = "DockingAccess"
    DONATED: str = "Donated"
    DONATION: str = "Donation"
    DROPSHIPS_BOOKED: str = "Dropships_Booked"
    DROPSHIPS_CANCELLED: str = "Dropships_Cancelled"
    DROPSHIPS_TAKEN: str = "Dropships_Taken"
    ECCENTRICITY: str = "Eccentricity"
    EFFECTS: str = "Effects"
    EFFICIENCY_TARGET: str = "EfficiencyTarget"
    EFFICIENT_SCANS: str = "Efficient_Scans"
    EMPIRE: str = "Empire"
    ENABLED: str = "Enabled"
    ENCODED: str = "Encoded"
    ENCODED_MATERIALS_TRADED: str = "Encoded_Materials_Traded"
    END_MARKET_ID: str = "EndMarketID"
    ENGINEER: str = "Engineer"
    ENGINEER_ID: str = "EngineerID"
    ENGINEERING: str = "Engineering"
    ENGINEER_MODIFICATIONS: str = "EngineerModifications"
    ENGINEERS: str = "Engineers"
    ENTRY_ID: str = "EntryID"
    EVENT: str = "event"
    EXOBIOLOGIST: str = "Exobiologist"
    EXOBIOLOGY: str = "Exobiology"
    EXPERIMENTAL_EFFECT: str = "ExperimentalEffect"
    EXPERIMENTAL_EFFECT_LOCALISED: str = "ExperimentalEffect_Localised"
    EXPIRES: str = "Expires"
    EXPIRY: str = "Expiry"
    EXPLORATION: str = "Exploration"
    EXPLORATION_PROFITS: str = "Exploration_Profits"
    EXPLORE: str = "Explore"
    FACTION: str = "Faction"
    FACTION1: str = "Faction1"
    FACTION2: str = "Faction2"
    FACTION_EFFECTS: str = "FactionEffects"
    FACTIONS: str = "Factions"
    FACTION_STATE: str = "FactionState"
    FAILED: str = "Failed"
    FEDERATION: str = "Federation"
    FID: str = "FID"
    FIGHTER: str = "Fighter"
    FILENAME: str = "Filename"
    FINANCE: str = "Finance"
    FINE: str = "Fine"
    FINES: str = "Fines"
    FIRST_FOOTFALLS: str = "First_Footfalls"
    FIRST_LOGGED: str = "First_Logged"
    FIRST_LOGGED_PROFITS: str = "First_Logged_Profits"
    FLEETCARRIER: str = "FLEETCARRIER"
    FLEETCARRIER_DISTANCE_TRAVELLED: str = "FLEETCARRIER_DISTANCE_TRAVELLED"
    FLEETCARRIER_EXPORT_TOTAL: str = "FLEETCARRIER_EXPORT_TOTAL"
    FLEETCARRIER_IMPORT_TOTAL: str = "FLEETCARRIER_IMPORT_TOTAL"
    FLEETCARRIER_OUTFITTING_PROFIT: str = "FLEETCARRIER_OUTFITTING_PROFIT"
    FLEETCARRIER_OUTFITTING_SOLD: str = "FLEETCARRIER_OUTFITTING_SOLD"
    FLEETCARRIER_REARM_TOTAL: str = "FLEETCARRIER_REARM_TOTAL"
    FLEETCARRIER_REFUEL_PROFIT: str = "FLEETCARRIER_REFUEL_PROFIT"
    FLEETCARRIER_REFUEL_TOTAL: str = "FLEETCARRIER_REFUEL_TOTAL"
    FLEETCARRIER_REPAIRS_TOTAL: str = "FLEETCARRIER_REPAIRS_TOTAL"
    FLEETCARRIER_SHIPYARD_PROFIT: str = "FLEETCARRIER_SHIPYARD_PROFIT"
    FLEETCARRIER_SHIPYARD_SOLD: str = "FLEETCARRIER_SHIPYARD_SOLD"
    FLEETCARRIER_STOLENPROFIT_TOTAL: str = "FLEETCARRIER_STOLENPROFIT_TOTAL"
    FLEETCARRIER_STOLENSPEND_TOTAL: str = "FLEETCARRIER_STOLENSPEND_TOTAL"
    FLEETCARRIER_TOTAL_JUMPS: str = "FLEETCARRIER_TOTAL_JUMPS"
    FLEETCARRIER_TRADEPROFIT_TOTAL: str = "FLEETCARRIER_TRADEPROFIT_TOTAL"
    FLEETCARRIER_TRADESPEND_TOTAL: str = "FLEETCARRIER_TRADESPEND_TOTAL"
    FLEETCARRIER_VOUCHERS_PROFIT: str = "FLEETCARRIER_VOUCHERS_PROFIT"
    FLEETCARRIER_VOUCHERS_REDEEMED: str = "FLEETCARRIER_VOUCHERS_REDEEMED"
    FREE_SPACE: str = "FreeSpace"
    FROM: str = "From"
    FROM_ITEM: str = "FromItem"
    FROM_ITEM_LOCALISED: str = "FromItem_Localised"
    FROM_LOCALISED: str = "From_Localised"
    FROM_SLOT: str = "FromSlot"
    FUEL_CAPACITY: str = "FuelCapacity"
    FUEL_LEVEL: str = "FuelLevel"
    FUEL_MAIN: str = "FuelMain"
    FUEL_RESERVOIR: str = "FuelReservoir"
    FUEL_USED: str = "FuelUsed"
    FULLY_REPAIRED: str = "FullyRepaired"
    GAME_MODE: str = "GameMode"
    GAMEVERSION: str = "gameversion"
    GENUS: str = "Genus"
    GENUSES: str = "Genuses"
    GENUS_LOCALISED: str = "Genus_Localised"
    GOODS_SOLD: str = "Goods_Sold"
    GOODS_STOLEN: str = "Goods_Stolen"
    GOVERNMENT: str = "Government"
    GRADE_1_MATERIALS_TRADED: str = "Grade_1_Materials_Traded"
    GRADE_2_MATERIALS_TRADED: str = "Grade_2_Materials_Traded"
    GRADE_3_MATERIALS_TRADED: str = "Grade_3_Materials_Traded"
    GRADE_4_MATERIALS_TRADED: str = "Grade_4_Materials_Traded"
    GRADE_5_MATERIALS_TRADED: str = "Grade_5_Materials_Traded"
    GREATEST_DISTANCE_FROM_START: str = "Greatest_Distance_From_Start"
    GROUP: str = "Group"
    GUARDS_MURDERED: str = "Guards_Murdered"
    HAPPINESS: str = "Happiness"
    HAPPINESS_LOCALISED: str = "Happiness_Localised"
    HEADING: str = "Heading"
    HEALTH: str = "Health"
    HEIGHT: str = "Height"
    HIGHEST_BOUNTY: str = "Highest_Bounty"
    HIGHEST_PAYOUT: str = "Highest_Payout"
    HIGHEST_SINGLE_REWARD: str = "Highest_Single_Reward"
    HIGHEST_SINGLE_TRANSACTION: str = "Highest_Single_Transaction"
    HORIZONS: str = "Horizons"
    HOT: str = "Hot"
    HULL_HEALTH: str = "HullHealth"
    HULL_REPAIRED: str = "HullRepaired"
    HULL_VALUE: str = "HullValue"
    ICE: str = "Ice"
    ID: str = "ID"
    ILLEGAL_GOODS: str = "IllegalGoods"
    INDEPENDENT: str = "Independent"
    INFLUENCE: str = "Influence"
    INGREDIENTS: str = "Ingredients"
    INNER_RAD: str = "InnerRad"
    IN_SRV: str = "InSRV"
    INSURANCE_CLAIMS: str = "Insurance_Claims"
    INTERDICTOR: str = "Interdictor"
    INTERDICTOR_LOCALISED: str = "Interdictor_Localised"
    IN_TRANSIT: str = "InTransit"
    INVENTORY: str = "Inventory"
    IS_COMPLETE: str = "IsComplete"
    IS_NEW_ENTRY: str = "IsNewEntry"
    IS_PLAYER: str = "IsPlayer"
    IS_STATION: str = "IsStation"
    ITEM: str = "Item"
    ITEM_LOCALISED: str = "Item_Localised"
    ITEMS: str = "Items"
    ITEMS_COLLECTED: str = "ItemsCollected"
    ITEMS_DELIVERED: str = "ItemsDelivered"
    ITEMS_UNLOCKED: str = "ItemsUnlocked"
    JUMP_DIST: str = "JumpDist"
    JUMP_RANGE_CURR: str = "JumpRangeCurr"
    JUMP_RANGE_MAX: str = "JumpRangeMax"
    JUMP_TYPE: str = "JumpType"
    KILL_COUNT: str = "KillCount"
    KILLER_NAME: str = "KillerName"
    KILLER_NAME_LOCALISED: str = "KillerName_Localised"
    KILLER_RANK: str = "KillerRank"
    KILLER_SHIP: str = "KillerShip"
    LABEL: str = "Label"
    LANDABLE: str = "Landable"
    LANDING_PAD: str = "LandingPad"
    LANDING_PADS: str = "LandingPads"
    LANGUAGE: str = "language"
    LARGE: str = "Large"
    LATITUDE: str = "Latitude"
    LEGAL_STATUS: str = "LegalStatus"
    LESS_IS_GOOD: str = "LessIsGood"
    LEVEL: str = "Level"
    LOADOUT: str = "Loadout"
    LOADOUT_ID: str = "LoadoutID"
    LOADOUT_NAME: str = "LoadoutName"
    LOAN: str = "Loan"
    LOCALISED_NAME: str = "LocalisedName"
    LOCATION: str = "Location"
    LONGITUDE: str = "Longitude"
    LUMINOSITY: str = "Luminosity"
    MAGLOCKS_OPENED: str = "Maglocks_Opened"
    MAIN: str = "Main"
    MALWARE_UPLOADED: str = "Malware_Uploaded"
    MANIFEST: str = "Manifest"
    MANUFACTURED: str = "Manufactured"
    MARKET_ID: str = "MarketID"
    MARKET_NAME: str = "MarketName"
    MARKET_PROFITS: str = "Market_Profits"
    MARKETS_TRADED_WITH: str = "Markets_Traded_With"
    MASS_EM: str = "MassEM"
    MASS_MT: str = "MassMT"
    MATERIAL: str = "Material"
    MATERIAL_LOCALISED: str = "Material_Localised"
    MATERIALS: str = "Materials"
    MATERIALS_COLLECTED: str = "Materials_Collected"
    MATERIALS_REWARD: str = "MaterialsReward"
    MATERIALS_TRADED: str = "Materials_Traded"
    MATERIAL_TRADER_STATS: str = "Material_Trader_Stats"
    MAX_JUMP_RANGE: str = "MaxJumpRange"
    MEAN_ANOMALY: str = "MeanAnomaly"
    MEDIUM: str = "Medium"
    MERITS: str = "Merits"
    MERITS_GAINED: str = "MeritsGained"
    MESSAGE: str = "Message"
    MESSAGE_LOCALISED: str = "Message_Localised"
    METAL: str = "Metal"
    MINING: str = "Mining"
    MINING_PROFITS: str = "Mining_Profits"
    MISSION_ID: str = "MissionID"
    MODIFIERS: str = "Modifiers"
    MODULE: str = "Module"
    MODULE_LOCALISED: str = "Module_Localised"
    MODULE_NAME: str = "ModuleName"
    MODULE_NAME_LOCALISED: str = "ModuleName_Localised"
    MODULE_PACKS: str = "ModulePacks"
    MODULES: str = "Modules"
    MODULES_VALUE: str = "ModulesValue"
    MOTHERLODE_MATERIAL: str = "MotherlodeMaterial"
    MOTHERLODE_MATERIAL_LOCALISED: str = "MotherlodeMaterial_Localised"
    MULTICREW: str = "Multicrew"
    MULTICREW_CREDITS_TOTAL: str = "Multicrew_Credits_Total"
    MULTICREW_FIGHTER_TIME_TOTAL: str = "Multicrew_Fighter_Time_Total"
    MULTICREW_FINES_TOTAL: str = "Multicrew_Fines_Total"
    MULTICREW_GUNNER_TIME_TOTAL: str = "Multicrew_Gunner_Time_Total"
    MULTICREW_TIME_TOTAL: str = "Multicrew_Time_Total"
    MUSIC_TRACK: str = "MusicTrack"
    MY_REPUTATION: str = "MyReputation"
    NAME: str = "Name"
    NAME_LOCALISED: str = "Name_Localised"
    NEAREST_DESTINATION: str = "NearestDestination"
    NEAREST_DESTINATION_LOCALISED: str = "NearestDestination_Localised"
    NEW_DESTINATION_STATION: str = "NewDestinationStation"
    NEW_DESTINATION_SYSTEM: str = "NewDestinationSystem"
    NEW_SHIP_ID: str = "NewShipID"
    NEW_TRAITS_DISCOVERED: str = "NewTraitsDiscovered"
    NEXT_STATE_FAILURE: str = "NextStateFailure"
    NEXT_STATE_SUCCESS: str = "NextStateSuccess"
    NON_BODY_COUNT: str = "NonBodyCount"
    NOTORIETY: str = "Notoriety"
    NPC_CREW_DIED: str = "NpcCrew_Died"
    NPC_CREW_FIRED: str = "NpcCrew_Fired"
    NPC_CREW_HIRED: str = "NpcCrew_Hired"
    NPC_CREW_ID: str = "NpcCrewId"
    NPC_CREW_NAME: str = "NpcCrewName"
    NPC_CREW_TOTAL_WAGES: str = "NpcCrew_TotalWages"
    NULL: str = "Null"
    NUM_BODIES: str = "NumBodies"
    NUM_CONTRIBUTORS: str = "NumContributors"
    ODYSSEY: str = "Odyssey"
    OFFENDER: str = "Offender"
    OLD_DESTINATION_STATION: str = "OldDestinationStation"
    OLD_DESTINATION_SYSTEM: str = "OldDestinationSystem"
    OMNIPOL_MURDERED: str = "Omnipol_Murdered"
    ON: str = "On"
    ON_CRIME: str = "OnCrime"
    ON_FOOT: str = "OnFoot"
    ON_FOOT_COMBAT_BONDS: str = "OnFoot_Combat_Bonds"
    ON_FOOT_COMBAT_BONDS_PROFITS: str = "OnFoot_Combat_Bonds_Profits"
    ON_FOOT_DISTANCE_TRAVELLED: str = "OnFoot_Distance_Travelled"
    ON_FOOT_SCAVS_KILLED: str = "OnFoot_Scavs_Killed"
    ON_FOOT_SHIPS_DESTROYED: str = "OnFoot_Ships_Destroyed"
    ON_FOOT_SKIMMERS_KILLED: str = "OnFoot_Skimmers_Killed"
    ON_FOOT_VEHICLES_DESTROYED: str = "OnFoot_Vehicles_Destroyed"
    ON_PLANET: str = "OnPlanet"
    ON_STATION: str = "OnStation"
    OPERATION: str = "Operation"
    OPTION: str = "Option"
    ORBITAL_INCLINATION: str = "OrbitalInclination"
    ORBITAL_PERIOD: str = "OrbitalPeriod"
    ORGANIC_DATA: str = "Organic_Data"
    ORGANIC_DATA_PROFITS: str = "Organic_Data_Profits"
    ORGANIC_GENUS: str = "Organic_Genus"
    ORGANIC_GENUS_ENCOUNTERED: str = "Organic_Genus_Encountered"
    ORGANIC_PLANETS: str = "Organic_Planets"
    ORGANIC_SPECIES: str = "Organic_Species"
    ORGANIC_SPECIES_ENCOUNTERED: str = "Organic_Species_Encountered"
    ORGANIC_SYSTEMS: str = "Organic_Systems"
    ORGANIC_VARIANT_ENCOUNTERED: str = "Organic_Variant_Encountered"
    ORIGINAL_VALUE: str = "OriginalValue"
    OTHERS: str = "Others"
    OUTER_RAD: str = "OuterRad"
    OWNED_SHIP_COUNT: str = "Owned_Ship_Count"
    OWNER_ID: str = "OwnerID"
    PACKAGE: str = "Package"
    PACK_THEME: str = "PackTheme"
    PACK_TIER: str = "PackTier"
    PAID: str = "Paid"
    PANELS_OPENED: str = "Panels_Opened"
    PARENTS: str = "Parents"
    PART: str = "part"
    PASSENGER_COUNT: str = "PassengerCount"
    PASSENGER_MISSION: str = "PassengerMission"
    PASSENGERS: str = "Passengers"
    PASSENGERS_MISSIONS_ACCEPTED: str = "Passengers_Missions_Accepted"
    PASSENGERS_MISSIONS_BULK: str = "Passengers_Missions_Bulk"
    PASSENGERS_MISSIONS_DELIVERED: str = "Passengers_Missions_Delivered"
    PASSENGERS_MISSIONS_EJECTED: str = "Passengers_Missions_Ejected"
    PASSENGERS_MISSIONS_VIP: str = "Passengers_Missions_VIP"
    PASSENGER_TYPE: str = "PassengerType"
    PASSENGER_VI_PS: str = "PassengerVIPs"
    PASSENGER_WANTED: str = "PassengerWanted"
    PAYEE_FACTION: str = "PayeeFaction"
    PAYMENT: str = "Payment"
    PENDING_DECOMMISSION: str = "PendingDecommission"
    PENDING_STATES: str = "PendingStates"
    PERCENT: str = "Percent"
    PERIAPSIS: str = "Periapsis"
    PILOT_NAME: str = "PilotName"
    PILOT_NAME_LOCALISED: str = "PilotName_Localised"
    PILOT_RANK: str = "PilotRank"
    PLANET: str = "Planet"
    PLANET_CLASS: str = "PlanetClass"
    PLANET_FOOTFALLS: str = "Planet_Footfalls"
    PLANETS_SCANNED_TO_LEVEL_2: str = "Planets_Scanned_To_Level_2"
    PLANETS_SCANNED_TO_LEVEL_3: str = "Planets_Scanned_To_Level_3"
    PLAYER_BALANCE: str = "PlayerBalance"
    PLAYER_CONTRIBUTION: str = "PlayerContribution"
    PLAYER_CONTROLLED: str = "PlayerControlled"
    PLAYER_IN_TOP_RANK: str = "PlayerInTopRank"
    PLAYER_PERCENTILE_BAND: str = "PlayerPercentileBand"
    PLAYER_PILOT: str = "PlayerPilot"
    POPULATION: str = "Population"
    POWER: str = "Power"
    POWERPLAY_CONFLICT_PROGRESS: str = "PowerplayConflictProgress"
    POWERPLAY_ORIGIN: str = "PowerplayOrigin"
    POWERPLAY_STATE: str = "PowerplayState"
    POWERPLAY_STATE_CONTROL_PROGRESS: str = "PowerplayStateControlProgress"
    POWERPLAY_STATE_REINFORCEMENT: str = "PowerplayStateReinforcement"
    POWERPLAY_STATE_UNDERMINING: str = "PowerplayStateUndermining"
    POWERS: str = "Powers"
    PREMIUM_STOCK_BOUGHT: str = "Premium_Stock_Bought"
    PRICE: str = "Price"
    PRIORITY: str = "Priority"
    PROBES_USED: str = "ProbesUsed"
    PRODUCTION_SABOTAGE: str = "Production_Sabotage"
    PRODUCTION_THEFT: str = "Production_Theft"
    PROFILES_CLONED: str = "Profiles_Cloned"
    PROGRESS: str = "Progress"
    PROPORTION: str = "Proportion"
    PROVIDED_AMOUNT: str = "ProvidedAmount"
    PURCHASE_ORDER: str = "PurchaseOrder"
    QUALITY: str = "Quality"
    QUANTITY: str = "Quantity"
    QUANTITY_MINED: str = "Quantity_Mined"
    RADIUS: str = "Radius"
    RANK: str = "Rank"
    RANK_COMBAT: str = "RankCombat"
    RANK_PROGRESS: str = "RankProgress"
    RAW: str = "Raw"
    RAW_MATERIALS_TRADED: str = "Raw_Materials_Traded"
    REASON: str = "Reason"
    REBUY: str = "Rebuy"
    RECEIVED: str = "Received"
    RECIPES_GENERATED: str = "Recipes_Generated"
    RECIPES_GENERATED_RANK_1: str = "Recipes_Generated_Rank_1"
    RECIPES_GENERATED_RANK_2: str = "Recipes_Generated_Rank_2"
    RECIPES_GENERATED_RANK_3: str = "Recipes_Generated_Rank_3"
    RECIPES_GENERATED_RANK_4: str = "Recipes_Generated_Rank_4"
    RECIPES_GENERATED_RANK_5: str = "Recipes_Generated_Rank_5"
    RECOVERING_STATES: str = "RecoveringStates"
    REFUND: str = "Refund"
    REGION: str = "Region"
    REGION_LOCALISED: str = "Region_Localised"
    REMAINING: str = "Remaining"
    REMAINING_JUMPS_IN_ROUTE: str = "RemainingJumpsInRoute"
    REMAINING_PORTS: str = "RemainingPorts"
    REMOVED: str = "Removed"
    REPUTATION: str = "Reputation"
    REPUTATION_TREND: str = "ReputationTrend"
    REQUIRED_AMOUNT: str = "RequiredAmount"
    RESERVE: str = "Reserve"
    RESERVE_BALANCE: str = "ReserveBalance"
    RESERVE_LEVEL: str = "ReserveLevel"
    RESERVE_PERCENT: str = "ReservePercent"
    RESOURCES_REQUIRED: str = "ResourcesRequired"
    RESOURCES_SMUGGLED: str = "Resources_Smuggled"
    RESOURCES_TRADED: str = "Resources_Traded"
    RETRIEVED_ITEM: str = "RetrievedItem"
    RETRIEVED_ITEM_LOCALISED: str = "RetrievedItem_Localised"
    REWARD: str = "Reward"
    REWARDS: str = "Rewards"
    RING: str = "Ring"
    RING_CLASS: str = "RingClass"
    RINGS: str = "Rings"
    ROCK: str = "Rock"
    ROLE: str = "Role"
    ROTATION_PERIOD: str = "RotationPeriod"
    SALE_ORDER: str = "SaleOrder"
    SALVAGE_ILLEGAL_POI: str = "Salvage_Illegal_POI"
    SALVAGE_ILLEGAL_SETTLEMENTS: str = "Salvage_Illegal_Settlements"
    SALVAGE_LEGAL_POI: str = "Salvage_Legal_POI"
    SALVAGE_LEGAL_SETTLEMENTS: str = "Salvage_Legal_Settlements"
    SAMPLE_STOLEN: str = "Sample_Stolen"
    SCAN_STAGE: str = "ScanStage"
    SCAN_TYPE: str = "ScanType"
    SCOOPED: str = "Scooped"
    SEARCH_AND_RESCUE: str = "Search_And_Rescue"
    SEARCH_RESCUE_COUNT: str = "SearchRescue_Count"
    SEARCH_RESCUE_PROFIT: str = "SearchRescue_Profit"
    SEARCH_RESCUE_TRADED: str = "SearchRescue_Traded"
    SELL_ITEM: str = "SellItem"
    SELL_ITEM_LOCALISED: str = "SellItem_Localised"
    SELL_OLD_SHIP: str = "SellOldShip"
    SELL_PRICE: str = "SellPrice"
    SELL_SHIP_ID: str = "SellShipID"
    SEMI_MAJOR_AXIS: str = "SemiMajorAxis"
    SENT: str = "Sent"
    SERVER_ID: str = "ServerId"
    SETTLEMENT_CONQUERED: str = "Settlement_Conquered"
    SETTLEMENT_DEFENDED: str = "Settlement_Defended"
    SETTLEMENTS_STATE_FIRE_OUT: str = "Settlements_State_FireOut"
    SETTLEMENTS_STATE_REBOOT: str = "Settlements_State_Reboot"
    SETTLEMENTS_STATE_SHUTDOWN: str = "Settlements_State_Shutdown"
    SETTLEMENTS_VISITED: str = "Settlements_Visited"
    SHARED_WITH_OTHERS: str = "SharedWithOthers"
    SHIELD_HEALTH: str = "ShieldHealth"
    SHIELDS_UP: str = "ShieldsUp"
    SHIP: str = "Ship"
    SHIP_ID: str = "ShipID"
    SHIP_IDENT: str = "ShipIdent"
    SHIP_LOCALISED: str = "Ship_Localised"
    SHIP_MARKET_ID: str = "ShipMarketID"
    SHIP_NAME: str = "ShipName"
    SHIP_PACKS: str = "ShipPacks"
    SHIP_PRICE: str = "ShipPrice"
    SHIPS_HERE: str = "ShipsHere"
    SHIPS_REMOTE: str = "ShipsRemote"
    SHIP_TYPE: str = "ShipType"
    SHIP_TYPE_LOCALISED: str = "ShipType_Localised"
    SHUTTLE_DISTANCE_TRAVELLED: str = "Shuttle_Distance_Travelled"
    SHUTTLE_JOURNEYS: str = "Shuttle_Journeys"
    SIGNAL_NAME: str = "SignalName"
    SIGNAL_NAME_LOCALISED: str = "SignalName_Localised"
    SIGNALS: str = "Signals"
    SIGNAL_TYPE: str = "SignalType"
    SKIMMERS_KILLED: str = "Skimmers_Killed"
    SLOT: str = "Slot"
    SLOT_NAME: str = "SlotName"
    SMALL: str = "Small"
    SMUGGLING: str = "Smuggling"
    SOLDIER: str = "Soldier"
    SPACE_USAGE: str = "SpaceUsage"
    SPAWNING_FACTION: str = "SpawningFaction"
    SPAWNING_FACTION_LOCALISED: str = "SpawningFaction_Localised"
    SPAWNING_POWER: str = "SpawningPower"
    SPAWNING_STATE: str = "SpawningState"
    SPAWNING_STATE_LOCALISED: str = "SpawningState_Localised"
    SPECIES: str = "Species"
    SPECIES_LOCALISED: str = "Species_Localised"
    SPENT_ON_AMMO_CONSUMABLES: str = "Spent_On_Ammo_Consumables"
    SPENT_ON_FUEL: str = "Spent_On_Fuel"
    SPENT_ON_INSURANCE: str = "Spent_On_Insurance"
    SPENT_ON_OUTFITTING: str = "Spent_On_Outfitting"
    SPENT_ON_PREMIUM_STOCK: str = "Spent_On_Premium_Stock"
    SPENT_ON_REPAIRS: str = "Spent_On_Repairs"
    SPENT_ON_SHIPS: str = "Spent_On_Ships"
    SPENT_ON_SHUTTLES: str = "Spent_On_Shuttles"
    SPENT_ON_SUIT_CONSUMABLES: str = "Spent_On_Suit_Consumables"
    SPENT_ON_SUITS: str = "Spent_On_Suits"
    SPENT_ON_WEAPONS: str = "Spent_On_Weapons"
    SQUADRON: str = "Squadron"
    SQUADRON_BANK_COMMODITIES_DEPOSITED_NUM: str = (
        "Squadron_Bank_Commodities_Deposited_Num"
    )
    SQUADRON_BANK_COMMODITIES_DEPOSITED_VALUE: str = (
        "Squadron_Bank_Commodities_Deposited_Value"
    )
    SQUADRON_BANK_COMMODITIES_WITHDRAWN_NUM: str = (
        "Squadron_Bank_Commodities_Withdrawn_Num"
    )
    SQUADRON_BANK_COMMODITIES_WITHDRAWN_VALUE: str = (
        "Squadron_Bank_Commodities_Withdrawn_Value"
    )
    SQUADRON_BANK_CREDITS_DEPOSITED: str = "Squadron_Bank_Credits_Deposited"
    SQUADRON_BANK_CREDITS_WITHDRAWN: str = "Squadron_Bank_Credits_Withdrawn"
    SQUADRON_BANK_PERSONAL_ASSETS_DEPOSITED_NUM: str = (
        "Squadron_Bank_PersonalAssets_Deposited_Num"
    )
    SQUADRON_BANK_PERSONAL_ASSETS_DEPOSITED_VALUE: str = (
        "Squadron_Bank_PersonalAssets_Deposited_Value"
    )
    SQUADRON_BANK_PERSONAL_ASSETS_WITHDRAWN_NUM: str = (
        "Squadron_Bank_PersonalAssets_Withdrawn_Num"
    )
    SQUADRON_BANK_PERSONAL_ASSETS_WITHDRAWN_VALUE: str = (
        "Squadron_Bank_PersonalAssets_Withdrawn_Value"
    )
    SQUADRON_BANK_SHIPS_DEPOSITED_NUM: str = "Squadron_Bank_Ships_Deposited_Num"
    SQUADRON_BANK_SHIPS_DEPOSITED_VALUE: str = "Squadron_Bank_Ships_Deposited_Value"
    SQUADRON_FACTION: str = "SquadronFaction"
    SQUADRON_ID: str = "SquadronID"
    SQUADRON_LEADERBOARD_AEGIS_HIGHESTCONTRIBUTION: str = (
        "Squadron_Leaderboard_aegis_highestcontribution"
    )
    SQUADRON_LEADERBOARD_BGS_HIGHESTCONTRIBUTION: str = (
        "Squadron_Leaderboard_bgs_highestcontribution"
    )
    SQUADRON_LEADERBOARD_BOUNTY_HIGHESTCONTRIBUTION: str = (
        "Squadron_Leaderboard_bounty_highestcontribution"
    )
    SQUADRON_LEADERBOARD_COLONISATION_CONTRIBUTION_HIGHESTCONTRIBUTION: str = (
        "Squadron_Leaderboard_colonisation_contribution_highestcontribution"
    )
    SQUADRON_LEADERBOARD_COMBAT_HIGHESTCONTRIBUTION: str = (
        "Squadron_Leaderboard_combat_highestcontribution"
    )
    SQUADRON_LEADERBOARD_CQC_HIGHESTCONTRIBUTION: str = (
        "Squadron_Leaderboard_cqc_highestcontribution"
    )
    SQUADRON_LEADERBOARD_EXPLORATION_HIGHESTCONTRIBUTION: str = (
        "Squadron_Leaderboard_exploration_highestcontribution"
    )
    SQUADRON_LEADERBOARD_MINING_HIGHESTCONTRIBUTION: str = (
        "Squadron_Leaderboard_mining_highestcontribution"
    )
    SQUADRON_LEADERBOARD_PODIUMS: str = "Squadron_Leaderboard_podiums"
    SQUADRON_LEADERBOARD_POWERPLAY_HIGHESTCONTRIBUTION: str = (
        "Squadron_Leaderboard_powerplay_highestcontribution"
    )
    SQUADRON_LEADERBOARD_TRADE_HIGHESTCONTRIBUTION: str = (
        "Squadron_Leaderboard_trade_highestcontribution"
    )
    SQUADRON_LEADERBOARD_TRADE_ILLICIT_HIGHESTCONTRIBUTION: str = (
        "Squadron_Leaderboard_trade_illicit_highestcontribution"
    )
    SQUADRON_NAME: str = "SquadronName"
    SRV: str = "SRV"
    SRV_TYPE: str = "SRVType"
    SRV_TYPE_LOCALISED: str = "SRVType_Localised"
    STAR: str = "Star"
    STAR_CLASS: str = "StarClass"
    STAR_POS: str = "StarPos"
    STAR_SYSTEM: str = "StarSystem"
    START_LANDED: str = "StartLanded"
    START_MARKET_ID: str = "StartMarketID"
    STAR_TYPE: str = "StarType"
    STATION_ALLEGIANCE: str = "StationAllegiance"
    STATION_ECONOMIES: str = "StationEconomies"
    STATION_ECONOMY: str = "StationEconomy"
    STATION_ECONOMY_LOCALISED: str = "StationEconomy_Localised"
    STATION_FACTION: str = "StationFaction"
    STATION_GOVERNMENT: str = "StationGovernment"
    STATION_GOVERNMENT_LOCALISED: str = "StationGovernment_Localised"
    STATION_NAME: str = "StationName"
    STATION_NAME_LOCALISED: str = "StationName_Localised"
    STATION_SERVICES: str = "StationServices"
    STATION_STATE: str = "StationState"
    STATION_TYPE: str = "StationType"
    STATUS: str = "Status"
    STELLAR_MASS: str = "StellarMass"
    STOLEN: str = "Stolen"
    STORAGE_SLOT: str = "StorageSlot"
    STORED_ITEM: str = "StoredItem"
    STORED_ITEM_LOCALISED: str = "StoredItem_Localised"
    STORE_OLD_SHIP: str = "StoreOldShip"
    STORE_SHIP_ID: str = "StoreShipID"
    SUB_CATEGORY: str = "SubCategory"
    SUB_CATEGORY_LOCALISED: str = "SubCategory_Localised"
    SUBCLASS: str = "Subclass"
    SUBMITTED: str = "Submitted"
    SUBSYSTEM: str = "Subsystem"
    SUBSYSTEM_HEALTH: str = "SubsystemHealth"
    SUBSYSTEM_LOCALISED: str = "Subsystem_Localised"
    SUCCESS: str = "Success"
    SUCCESS_STATE_REACHED: str = "SuccessStateReached"
    SUIT_ID: str = "SuitID"
    SUIT_MODS: str = "SuitMods"
    SUIT_MODS_APPLIED: str = "Suit_Mods_Applied"
    SUIT_MODS_APPLIED_FULL: str = "Suit_Mods_Applied_Full"
    SUIT_MODULE_ID: str = "SuitModuleID"
    SUIT_NAME: str = "SuitName"
    SUIT_NAME_LOCALISED: str = "SuitName_Localised"
    SUITS_OWNED: str = "Suits_Owned"
    SUITS_UPGRADED: str = "Suits_Upgraded"
    SUITS_UPGRADED_FULL: str = "Suits_Upgraded_Full"
    SURFACE_GRAVITY: str = "SurfaceGravity"
    SURFACE_PRESSURE: str = "SurfacePressure"
    SURFACE_TEMPERATURE: str = "SurfaceTemperature"
    SWAP_OUT_ITEM: str = "SwapOutItem"
    SWAP_OUT_ITEM_LOCALISED: str = "SwapOutItem_Localised"
    SYSTEM: str = "System"
    SYSTEM_ADDRESS: str = "SystemAddress"
    SYSTEM_ALLEGIANCE: str = "SystemAllegiance"
    SYSTEM_ECONOMY: str = "SystemEconomy"
    SYSTEM_ECONOMY_LOCALISED: str = "SystemEconomy_Localised"
    SYSTEM_FACTION: str = "SystemFaction"
    SYSTEM_GOVERNMENT: str = "SystemGovernment"
    SYSTEM_GOVERNMENT_LOCALISED: str = "SystemGovernment_Localised"
    SYSTEM_NAME: str = "SystemName"
    SYSTEMS: str = "Systems"
    SYSTEM_SECOND_ECONOMY: str = "SystemSecondEconomy"
    SYSTEM_SECOND_ECONOMY_LOCALISED: str = "SystemSecondEconomy_Localised"
    SYSTEM_SECURITY: str = "SystemSecurity"
    SYSTEM_SECURITY_LOCALISED: str = "SystemSecurity_Localised"
    SYSTEMS_VISITED: str = "Systems_Visited"
    TARGET: str = "Target"
    TARGET_FACTION: str = "TargetFaction"
    TARGET_LOCALISED: str = "Target_Localised"
    TARGET_LOCKED: str = "TargetLocked"
    TARGET_TYPE: str = "TargetType"
    TARGET_TYPE_LOCALISED: str = "TargetType_Localised"
    TAXI: str = "Taxi"
    TAX_RATE_OUTFITTING: str = "TaxRate_outfitting"
    TAX_RATE_REARM: str = "TaxRate_rearm"
    TAX_RATE_REFUEL: str = "TaxRate_refuel"
    TAX_RATE_REPAIR: str = "TaxRate_repair"
    TAX_RATE_SHIPYARD: str = "TaxRate_shipyard"
    TELEPRESENCE: str = "Telepresence"
    TERRAFORM_STATE: str = "TerraformState"
    TG_ENCOUNTER_KILLED: str = "TG_ENCOUNTER_KILLED"
    TG_ENCOUNTERS: str = "TG_ENCOUNTERS"
    TG_ENCOUNTER_TOTAL: str = "TG_ENCOUNTER_TOTAL"
    TG_ENCOUNTER_TOTAL_LAST_SHIP: str = "TG_ENCOUNTER_TOTAL_LAST_SHIP"
    TG_ENCOUNTER_TOTAL_LAST_SYSTEM: str = "TG_ENCOUNTER_TOTAL_LAST_SYSTEM"
    TG_ENCOUNTER_TOTAL_LAST_TIMESTAMP: str = "TG_ENCOUNTER_TOTAL_LAST_TIMESTAMP"
    THARGOID_WAR: str = "ThargoidWar"
    THREAT: str = "Threat"
    THREAT_LEVEL: str = "ThreatLevel"
    TIDAL_LOCK: str = "TidalLock"
    TIER_REACHED: str = "TierReached"
    TIME_PLAYED: str = "Time_Played"
    TIME_PLEDGED: str = "TimePledged"
    TIME_REMAINING: str = "TimeRemaining"
    TIMESTAMP: str = "timestamp"
    TITLE: str = "Title"
    TO: str = "To"
    TO_ITEM: str = "ToItem"
    TO_ITEM_LOCALISED: str = "ToItem_Localised"
    TOP_RANK_SIZE: str = "TopRankSize"
    TOP_TIER: str = "TopTier"
    TO_SLOT: str = "ToSlot"
    TOTAL: str = "Total"
    TOTAL_BOUNTIES: str = "Total_Bounties"
    TOTAL_CAPACITY: str = "TotalCapacity"
    TOTAL_COST: str = "TotalCost"
    TOTAL_EARNINGS: str = "TotalEarnings"
    TOTAL_FINES: str = "Total_Fines"
    TOTAL_HYPERSPACE_DISTANCE: str = "Total_Hyperspace_Distance"
    TOTAL_HYPERSPACE_JUMPS: str = "Total_Hyperspace_Jumps"
    TOTAL_ITEMS_TO_DELIVER: str = "TotalItemsToDeliver"
    TOTAL_MERITS: str = "TotalMerits"
    TOTAL_MURDERS: str = "Total_Murders"
    TOTAL_QUANTITY: str = "TotalQuantity"
    TOTAL_REWARD: str = "TotalReward"
    TOTAL_SALE: str = "TotalSale"
    TOTAL_STOLEN: str = "Total_Stolen"
    TRADE: str = "Trade"
    TRADER_TYPE: str = "TraderType"
    TRADES_COMPLETED: str = "Trades_Completed"
    TRADING: str = "Trading"
    TRAITS: str = "Traits"
    TRANSFER_COST: str = "TransferCost"
    TRANSFER_PRICE: str = "TransferPrice"
    TRANSFERS: str = "Transfers"
    TRANSFER_TIME: str = "TransferTime"
    TURRETS_DESTROYED: str = "Turrets_Destroyed"
    TURRETS_OVERLOADED: str = "Turrets_Overloaded"
    TURRETS_TOTAL: str = "Turrets_Total"
    TYPE: str = "Type"
    TYPE_LOCALISED: str = "Type_Localised"
    UNLADEN_MASS: str = "UnladenMass"
    UPDATE_TYPE: str = "UpdateType"
    USER_SHIP_ID: str = "UserShipId"
    USER_SHIP_NAME: str = "UserShipName"
    USS_THREAT: str = "USSThreat"
    USS_TYPE: str = "USSType"
    USS_TYPE_LOCALISED: str = "USSType_Localised"
    VALUE: str = "Value"
    VALUE_STOLEN_STATE_CHANGE: str = "Value_Stolen_StateChange"
    VALUE_STR: str = "ValueStr"
    VALUE_STR_LOCALISED: str = "ValueStr_Localised"
    VARIANT: str = "Variant"
    VARIANT_LOCALISED: str = "Variant_Localised"
    VESSEL: str = "Vessel"
    VICTIM: str = "Victim"
    VICTIM_FACTION: str = "VictimFaction"
    VICTIM_FACTION_LOCALISED: str = "VictimFaction_Localised"
    VICTIM_LOCALISED: str = "Victim_Localised"
    VIP: str = "VIP"
    VOLCANISM: str = "Volcanism"
    VOTES: str = "Votes"
    VOUCHER_AMOUNT: str = "VoucherAmount"
    WANTED: str = "Wanted"
    WAR_PROGRESS: str = "WarProgress"
    WAR_TYPE: str = "WarType"
    WAS_DISCOVERED: str = "WasDiscovered"
    WAS_FOOTFALLED: str = "WasFootfalled"
    WAS_LOGGED: str = "WasLogged"
    WAS_MAPPED: str = "WasMapped"
    WEAPON_MODS: str = "WeaponMods"
    WEAPON_MODS_APPLIED: str = "Weapon_Mods_Applied"
    WEAPON_MODS_APPLIED_FULL: str = "Weapon_Mods_Applied_Full"
    WEAPONS_OWNED: str = "Weapons_Owned"
    WEAPONS_UPGRADED: str = "Weapons_Upgraded"
    WEAPONS_UPGRADED_FULL: str = "Weapons_Upgraded_Full"
    WIDTH: str = "Width"
    WING: str = "Wing"


class EDEventNames(object, metaclass=ReadOnlyClass):
    """ED standard event names definitions."""

    AFMU_REPAIRS: str = "AfmuRepairs"
    APPLIED_TO_SQUADRON: str = "AppliedToSquadron"
    APPROACH_BODY: str = "ApproachBody"
    APPROACH_SETTLEMENT: str = "ApproachSettlement"
    ASTEROID_CRACKED: str = "AsteroidCracked"
    BACKPACK: str = "Backpack"
    BACKPACK_CHANGE: str = "BackpackChange"
    BOOK_TAXI: str = "BookTaxi"
    BOUNTY: str = "Bounty"
    BUY_AMMO: str = "BuyAmmo"
    BUY_DRONES: str = "BuyDrones"
    BUY_EXPLORATION_DATA: str = "BuyExplorationData"
    BUY_MICRO_RESOURCES: str = "BuyMicroResources"
    BUY_SUIT: str = "BuySuit"
    BUY_TRADE_DATA: str = "BuyTradeData"
    BUY_WEAPON: str = "BuyWeapon"
    CARGO: str = "Cargo"
    CARGO_DEPOT: str = "CargoDepot"
    CARGO_TRANSFER: str = "CargoTransfer"
    CARRIER_BANK_TRANSFER: str = "CarrierBankTransfer"
    CARRIER_BUY: str = "CarrierBuy"
    CARRIER_CREW_SERVICES: str = "CarrierCrewServices"
    CARRIER_DEPOSIT_FUEL: str = "CarrierDepositFuel"
    CARRIER_DOCKING_PERMISSION: str = "CarrierDockingPermission"
    CARRIER_FINANCE: str = "CarrierFinance"
    CARRIER_JUMP: str = "CarrierJump"
    CARRIER_JUMP_CANCELLED: str = "CarrierJumpCancelled"
    CARRIER_JUMP_REQUEST: str = "CarrierJumpRequest"
    CARRIER_LOCATION: str = "CarrierLocation"
    CARRIER_SHIP_PACK: str = "CarrierShipPack"
    CARRIER_STATS: str = "CarrierStats"
    CARRIER_TRADE_ORDER: str = "CarrierTradeOrder"
    CHANGE_CREW_ROLE: str = "ChangeCrewRole"
    COCKPIT_BREACHED: str = "CockpitBreached"
    CODEX_ENTRY: str = "CodexEntry"
    COLLECT_CARGO: str = "CollectCargo"
    COLLECT_ITEMS: str = "CollectItems"
    COLONISATION_BEACON_DEPLOYED: str = "ColonisationBeaconDeployed"
    COLONISATION_CONSTRUCTION_DEPOT: str = "ColonisationConstructionDepot"
    COLONISATION_CONTRIBUTION: str = "ColonisationContribution"
    COLONISATION_SYSTEM_CLAIM: str = "ColonisationSystemClaim"
    COMMANDER: str = "Commander"
    COMMIT_CRIME: str = "CommitCrime"
    COMMUNITY_GOAL: str = "CommunityGoal"
    COMMUNITY_GOAL_JOIN: str = "CommunityGoalJoin"
    COMMUNITY_GOAL_REWARD: str = "CommunityGoalReward"
    CREATE_SUIT_LOADOUT: str = "CreateSuitLoadout"
    CREW_ASSIGN: str = "CrewAssign"
    CREW_FIRE: str = "CrewFire"
    CREW_HIRE: str = "CrewHire"
    CREW_LAUNCH_FIGHTER: str = "CrewLaunchFighter"
    CREW_MEMBER_JOINS: str = "CrewMemberJoins"
    CREW_MEMBER_QUITS: str = "CrewMemberQuits"
    CREW_MEMBER_ROLE_CHANGE: str = "CrewMemberRoleChange"
    CRIME_VICTIM: str = "CrimeVictim"
    DATALINK_SCAN: str = "DatalinkScan"
    DATALINK_VOUCHER: str = "DatalinkVoucher"
    DATA_SCANNED: str = "DataScanned"
    DELETE_SUIT_LOADOUT: str = "DeleteSuitLoadout"
    DIED: str = "Died"
    DISCOVERY_SCAN: str = "DiscoveryScan"
    DISEMBARK: str = "Disembark"
    DOCKED: str = "Docked"
    DOCK_FIGHTER: str = "DockFighter"
    DOCKING_CANCELLED: str = "DockingCancelled"
    DOCKING_DENIED: str = "DockingDenied"
    DOCKING_GRANTED: str = "DockingGranted"
    DOCKING_REQUESTED: str = "DockingRequested"
    DOCKING_TIMEOUT: str = "DockingTimeout"
    DOCK_SRV: str = "DockSRV"
    EJECT_CARGO: str = "EjectCargo"
    EMBARK: str = "Embark"
    END_CREW_SESSION: str = "EndCrewSession"
    ENGINEER_CONTRIBUTION: str = "EngineerContribution"
    ENGINEER_CRAFT: str = "EngineerCraft"
    ENGINEER_PROGRESS: str = "EngineerProgress"
    ESCAPE_INTERDICTION: str = "EscapeInterdiction"
    FACTION_KILL_BOND: str = "FactionKillBond"
    FC_MATERIALS: str = "FCMaterials"
    FETCH_REMOTE_MODULE: str = "FetchRemoteModule"
    FIGHTER_DESTROYED: str = "FighterDestroyed"
    FIGHTER_REBUILT: str = "FighterRebuilt"
    FILEHEADER: str = "Fileheader"
    FRIENDS: str = "Friends"
    FSD_JUMP: str = "FSDJump"
    FSD_TARGET: str = "FSDTarget"
    FSS_ALL_BODIES_FOUND: str = "FSSAllBodiesFound"
    FSS_BODY_SIGNALS: str = "FSSBodySignals"
    FSS_DISCOVERY_SCAN: str = "FSSDiscoveryScan"
    FSS_SIGNAL_DISCOVERED: str = "FSSSignalDiscovered"
    FUEL_SCOOP: str = "FuelScoop"
    HEAT_DAMAGE: str = "HeatDamage"
    HEAT_WARNING: str = "HeatWarning"
    HULL_DAMAGE: str = "HullDamage"
    INTERDICTED: str = "Interdicted"
    INTERDICTION: str = "Interdiction"
    JET_CONE_BOOST: str = "JetConeBoost"
    JOIN_A_CREW: str = "JoinACrew"
    KICK_CREW_MEMBER: str = "KickCrewMember"
    LAUNCH_DRONE: str = "LaunchDrone"
    LAUNCH_FIGHTER: str = "LaunchFighter"
    LAUNCH_SRV: str = "LaunchSRV"
    LEAVE_BODY: str = "LeaveBody"
    LIFTOFF: str = "Liftoff"
    LOAD_GAME: str = "LoadGame"
    LOADOUT: str = "Loadout"
    LOADOUT_EQUIP_MODULE: str = "LoadoutEquipModule"
    LOCATION: str = "Location"
    MARKET: str = "Market"
    MARKET_BUY: str = "MarketBuy"
    MARKET_SELL: str = "MarketSell"
    MATERIAL_COLLECTED: str = "MaterialCollected"
    MATERIAL_DISCOVERED: str = "MaterialDiscovered"
    MATERIALS: str = "Materials"
    MATERIAL_TRADE: str = "MaterialTrade"
    MINING_REFINED: str = "MiningRefined"
    MISSION_ABANDONED: str = "MissionAbandoned"
    MISSION_ACCEPTED: str = "MissionAccepted"
    MISSION_COMPLETED: str = "MissionCompleted"
    MISSION_FAILED: str = "MissionFailed"
    MISSION_REDIRECTED: str = "MissionRedirected"
    MISSIONS: str = "Missions"
    MODULE_BUY: str = "ModuleBuy"
    MODULE_BUY_AND_STORE: str = "ModuleBuyAndStore"
    MODULE_INFO: str = "ModuleInfo"
    MODULE_RETRIEVE: str = "ModuleRetrieve"
    MODULE_SELL: str = "ModuleSell"
    MODULE_SELL_REMOTE: str = "ModuleSellRemote"
    MODULE_STORE: str = "ModuleStore"
    MODULE_SWAP: str = "ModuleSwap"
    MULTI_SELL_EXPLORATION_DATA: str = "MultiSellExplorationData"
    MUSIC: str = "Music"
    NAV_BEACON_SCAN: str = "NavBeaconScan"
    NAV_ROUTE: str = "NavRoute"
    NAV_ROUTE_CLEAR: str = "NavRouteClear"
    NEW_COMMANDER: str = "NewCommander"
    NPC_CREW_PAID_WAGE: str = "NpcCrewPaidWage"
    NPC_CREW_RANK: str = "NpcCrewRank"
    OUTFITTING: str = "Outfitting"
    PASSENGERS: str = "Passengers"
    PAY_BOUNTIES: str = "PayBounties"
    PAY_FINES: str = "PayFines"
    POWERPLAY: str = "Powerplay"
    POWERPLAY_COLLECT: str = "PowerplayCollect"
    POWERPLAY_DELIVER: str = "PowerplayDeliver"
    POWERPLAY_JOIN: str = "PowerplayJoin"
    POWERPLAY_MERITS: str = "PowerplayMerits"
    POWERPLAY_SALARY: str = "PowerplaySalary"
    PROGRESS: str = "Progress"
    PROMOTION: str = "Promotion"
    PROSPECTED_ASTEROID: str = "ProspectedAsteroid"
    QUIT_A_CREW: str = "QuitACrew"
    RANK: str = "Rank"
    REBOOT_REPAIR: str = "RebootRepair"
    RECEIVE_TEXT: str = "ReceiveText"
    REDEEM_VOUCHER: str = "RedeemVoucher"
    REFUEL_ALL: str = "RefuelAll"
    REFUEL_PARTIAL: str = "RefuelPartial"
    RENAME_SUIT_LOADOUT: str = "RenameSuitLoadout"
    REPAIR: str = "Repair"
    REPAIR_ALL: str = "RepairAll"
    REPAIR_DRONE: str = "RepairDrone"
    REPUTATION: str = "Reputation"
    RESERVOIR_REPLENISHED: str = "ReservoirReplenished"
    RESTOCK_VEHICLE: str = "RestockVehicle"
    RESUPPLY: str = "Resupply"
    RESURRECT: str = "Resurrect"
    SAA_SCAN_COMPLETE: str = "SAAScanComplete"
    SAA_SIGNALS_FOUND: str = "SAASignalsFound"
    SCAN: str = "Scan"
    SCAN_BARY_CENTRE: str = "ScanBaryCentre"
    SCANNED: str = "Scanned"
    SCAN_ORGANIC: str = "ScanOrganic"
    SCREENSHOT: str = "Screenshot"
    SEARCH_AND_RESCUE: str = "SearchAndRescue"
    SELF_DESTRUCT: str = "SelfDestruct"
    SELL_DRONES: str = "SellDrones"
    SELL_EXPLORATION_DATA: str = "SellExplorationData"
    SELL_ORGANIC_DATA: str = "SellOrganicData"
    SELL_SUIT: str = "SellSuit"
    SELL_WEAPON: str = "SellWeapon"
    SEND_TEXT: str = "SendText"
    SET_USER_SHIP_NAME: str = "SetUserShipName"
    SHARED_BOOKMARK_TO_SQUADRON: str = "SharedBookmarkToSquadron"
    SHIELD_STATE: str = "ShieldState"
    SHIP_LOCKER: str = "ShipLocker"
    SHIP_REDEEMED: str = "ShipRedeemed"
    SHIP_TARGETED: str = "ShipTargeted"
    SHIPYARD: str = "Shipyard"
    SHIPYARD_BUY: str = "ShipyardBuy"
    SHIPYARD_NEW: str = "ShipyardNew"
    SHIPYARD_REDEEM: str = "ShipyardRedeem"
    SHIPYARD_SELL: str = "ShipyardSell"
    SHIPYARD_SWAP: str = "ShipyardSwap"
    SHIPYARD_TRANSFER: str = "ShipyardTransfer"
    SHUTDOWN: str = "Shutdown"
    SQUADRON_STARTUP: str = "SquadronStartup"
    SRV_DESTROYED: str = "SRVDestroyed"
    START_JUMP: str = "StartJump"
    STATISTICS: str = "Statistics"
    STORED_MODULES: str = "StoredModules"
    STORED_SHIPS: str = "StoredShips"
    SUIT_LOADOUT: str = "SuitLoadout"
    SUPERCRUISE_DESTINATION_DROP: str = "SupercruiseDestinationDrop"
    SUPERCRUISE_ENTRY: str = "SupercruiseEntry"
    SUPERCRUISE_EXIT: str = "SupercruiseExit"
    SWITCH_SUIT_LOADOUT: str = "SwitchSuitLoadout"
    SYNTHESIS: str = "Synthesis"
    SYSTEMS_SHUTDOWN: str = "SystemsShutdown"
    TECHNOLOGY_BROKER: str = "TechnologyBroker"
    TOUCHDOWN: str = "Touchdown"
    UNDER_ATTACK: str = "UnderAttack"
    UNDOCKED: str = "Undocked"
    USE_CONSUMABLE: str = "UseConsumable"
    USS_DROP: str = "USSDrop"
    WING_ADD: str = "WingAdd"
    WING_INVITE: str = "WingInvite"
    WING_JOIN: str = "WingJoin"
    WING_LEAVE: str = "WingLeave"


class EDScanTypes(object, metaclass=ReadOnlyClass):
    """ED standard scan types definitions."""

    AUTO_SCAN: str = "AutoScan"
    BASIC: str = "Basic"
    DETAILED: str = "Detailed"
    NAV_BEACON_DETAIL: str = "NavBeaconDetail"

    scan_type_metrics: Dict[str, int] = {
        EDEventNames.SCAN_BARY_CENTRE: 0,
        AUTO_SCAN: 1,
        BASIC: 2,
        NAV_BEACON_DETAIL: 3,
        DETAILED: 4,
    }


class EDScanOrganicTypes(object, metaclass=ReadOnlyClass):
    """ED standard scan organic types definitions."""

    ANALYSE: str = "Analyse"  # last occurrence
    LOG: str = "Log"  # first occurrence
    SAMPLE: str = "Sample"  # second occurrence


class EDMCEventFilter(object, metaclass=ReadOnlyClass):
    """EDMC unwanted events filter definitions."""

    # Disco2 Message Event Filter
    location_event_filter: Dict[str, bool] = {
        EDEventNames.CARRIER_JUMP: True,
        EDEventNames.CARRIER_JUMP_CANCELLED: True,
        EDEventNames.CARRIER_JUMP_REQUEST: True,
        EDEventNames.CARRIER_LOCATION: True,
        EDEventNames.FSD_JUMP: True,
        EDEventNames.FSD_TARGET: True,
        EDEventNames.LOCATION: True,
        EDEventNames.NAV_ROUTE_CLEAR: True,
    }

    # ScreenShot Event Filter
    screenshot_event_filter: Dict[str, bool] = {
        EDEventNames.SCREENSHOT: True,
    }

    # StarSystem Data Container Event Filter
    star_system_data_container_event_filter: Dict[str, bool] = {
        # EDEventNames.LOCATION: True,
        # EDEventNames.SUPERCRUISE_DESTINATION_DROP: True,
        # EDEventNames.SUPERCRUISE_ENTRY: True,
        EDEventNames.APPROACH_BODY: True,
        EDEventNames.APPROACH_SETTLEMENT: True,
        EDEventNames.CARRIER_JUMP: True,
        EDEventNames.DISEMBARK: True,
        EDEventNames.EMBARK: True,
        EDEventNames.FSD_JUMP: True,
        EDEventNames.LEAVE_BODY: True,
        EDEventNames.SUPERCRUISE_EXIT: True,
    }

    # Jump & Scan Event Filter
    jump_and_scan_event_filter: Dict[str, bool] = {
        EDEventNames.CARRIER_JUMP: True,
        EDEventNames.CARRIER_JUMP_REQUEST: True,
        EDEventNames.FSD_JUMP: True,
        EDEventNames.FSD_TARGET: True,
        EDEventNames.FSS_DISCOVERY_SCAN: True,
        EDEventNames.NAV_BEACON_SCAN: True,
        EDEventNames.SAA_SCAN_COMPLETE: True,
        EDEventNames.SCAN: True,
        EDEventNames.SCAN_BARY_CENTRE: True,
    }

    # Jump Event Filter
    jump_request_event_filter: Dict[str, bool] = {
        EDEventNames.CARRIER_JUMP_REQUEST: True,
        EDEventNames.FSD_JUMP: True,
    }

    # Body Signals Event Filter
    body_signals_event_filter: Dict[str, bool] = {
        EDEventNames.CODEX_ENTRY: True,
        EDEventNames.FSS_BODY_SIGNALS: True,
        EDEventNames.SAA_SIGNALS_FOUND: True,
        EDEventNames.SCAN_ORGANIC: True,
    }

    # Info Event Filter
    info_event_filter: Dict[str, bool] = {
        EDEventNames.APPROACH_BODY: True,
        EDEventNames.APPROACH_SETTLEMENT: True,
        EDEventNames.CARRIER_JUMP: True,
        EDEventNames.COLLECT_CARGO: True,
        EDEventNames.COLLECT_ITEMS: True,
        EDEventNames.CREW_LAUNCH_FIGHTER: True,
        EDEventNames.DOCKING_DENIED: True,
        EDEventNames.DOCK_SRV: True,
        EDEventNames.FIGHTER_DESTROYED: True,
        EDEventNames.FIGHTER_REBUILT: True,
        EDEventNames.FRIENDS: True,
        EDEventNames.FSD_JUMP: True,
        EDEventNames.FSS_SIGNAL_DISCOVERED: True,
        EDEventNames.LAUNCH_FIGHTER: True,
        EDEventNames.LAUNCH_SRV: True,
        EDEventNames.LEAVE_BODY: True,
        EDEventNames.LIFTOFF: True,
        EDEventNames.MATERIAL_COLLECTED: True,
        EDEventNames.RECEIVE_TEXT: True,
        EDEventNames.SRV_DESTROYED: True,
        EDEventNames.TOUCHDOWN: True,
        EDEventNames.UNDER_ATTACK: True,
        EDEventNames.SUPERCRUISE_ENTRY: True,
        EDEventNames.SUPERCRUISE_EXIT: True,
    }

    # Cargo Event Filter
    cargo_event_filter: Dict[str, bool] = {
        EDEventNames.CARGO: True,
        EDEventNames.CARGO_DEPOT: True,
        EDEventNames.CARGO_TRANSFER: True,
        EDEventNames.EJECT_CARGO: True,
    }

    # Collected Event Filter
    collected_event_filter: Dict[str, bool] = {
        EDEventNames.COLLECT_CARGO: True,
        EDEventNames.COLLECT_ITEMS: True,
        EDEventNames.MATERIAL_COLLECTED: True,
    }

    # Status Event Filter
    status_event_filter: Dict[str, bool] = {
        EDEventNames.DOCKED: True,
        EDEventNames.DOCKING_CANCELLED: True,
        EDEventNames.DOCKING_GRANTED: True,
        EDEventNames.DOCKING_REQUESTED: True,
        EDEventNames.DOCKING_TIMEOUT: True,
        EDEventNames.UNDOCKED: True,
    }

    # Vessel Data Event Filter
    vessel_data_event_filter: Dict[str, bool] = {
        EDEventNames.LOADOUT: True,
        EDEventNames.SHIP_LOCKER: True,
        EDEventNames.MARKET_BUY: True,
        EDEventNames.MARKET_SELL: True,
        EDEventNames.CARGO: True,
        EDEventNames.CARGO_TRANSFER: True,
    }

    # Vessel Event Filter
    vessel_event_filter: Dict[str, bool] = {
        EDEventNames.APPROACH_BODY: True,
        EDEventNames.APPROACH_SETTLEMENT: True,
        EDEventNames.CARRIER_JUMP: True,
        EDEventNames.CREW_LAUNCH_FIGHTER: True,
        EDEventNames.DOCK_SRV: True,
        EDEventNames.FIGHTER_DESTROYED: True,
        EDEventNames.FIGHTER_REBUILT: True,
        EDEventNames.FSD_JUMP: True,
        EDEventNames.LAUNCH_FIGHTER: True,
        EDEventNames.LAUNCH_SRV: True,
        EDEventNames.LEAVE_BODY: True,
        EDEventNames.LIFTOFF: True,
        EDEventNames.SRV_DESTROYED: True,
        EDEventNames.TOUCHDOWN: True,
        EDEventNames.SUPERCRUISE_ENTRY: True,
        EDEventNames.SUPERCRUISE_EXIT: True,
    }

    # Unwanted Event Filter
    unwanted_event_filter: Dict[str, bool] = {
        EDEventNames.FILEHEADER: True,
        EDEventNames.LOAD_GAME: True,
        EDEventNames.MISSIONS: True,
        EDEventNames.MISSION_ABANDONED: True,
        EDEventNames.MISSION_ACCEPTED: True,
        EDEventNames.MISSION_COMPLETED: True,
        EDEventNames.MISSION_FAILED: True,
        EDEventNames.MISSION_REDIRECTED: True,
        EDEventNames.MODULE_BUY: True,
        EDEventNames.MODULE_RETRIEVE: True,
        EDEventNames.MODULE_SELL: True,
        EDEventNames.MODULE_SELL_REMOTE: True,
        EDEventNames.MODULE_STORE: True,
        EDEventNames.MODULE_SWAP: True,
        EDEventNames.MUSIC: True,
        EDEventNames.NPC_CREW_PAID_WAGE: True,
        EDEventNames.REFUEL_ALL: True,
        EDEventNames.REPAIR: True,
        EDEventNames.REPAIR_ALL: True,
        EDEventNames.RESERVOIR_REPLENISHED: True,
        EDEventNames.SEND_TEXT: True,
        EDEventNames.SHIPYARD_BUY: True,
        EDEventNames.SHIPYARD_NEW: True,
        EDEventNames.SHIPYARD_SELL: True,
        EDEventNames.SHIPYARD_SWAP: True,
        EDEventNames.SHIPYARD_TRANSFER: True,
        EDEventNames.SHUTDOWN: True,
        EDEventNames.STATISTICS: True,
    }


class ResponseDbQueryStatusKeys(object, metaclass=ReadOnlyClass):
    """Constants for DB query response status."""

    ERROR: str = "ERROR"
    OK: str = "OK"
    WARNING: str = "WARNING"


class DialogKeys(object, metaclass=ReadOnlyClass):
    """Constants for Dialog keys."""

    PIC_CONVERTER: str = "__pic_converter__"


class EDCapiEventNames(object, metaclass=ReadOnlyClass):
    """CAPI event name constants for EDMC plugin CAPI callbacks."""

    CMDR_DATA: str = "cmdr_data"
    FC_DATA: str = "fc_data"


# #[EOF]#######################################################################

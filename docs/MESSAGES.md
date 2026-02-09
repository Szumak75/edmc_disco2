# Messages Module

**Source:** `disco2/messages.py`

**Purpose:** Standardized message classes for inter-component communication within the Disco2 plugin.

## Overview

The `disco2.messages` module provides a set of type-safe data classes (based on `BData`) for passing structured information between different parts of the application, such as between the background worker and the UI, or between different modules.

## Getting Started

```python
from disco2.messages import CurrentStarSystemMessage, StatusMessage
```

---

## `StatusMessage` Class

**Introduction:**
A message class used to convey status updates, typically to be displayed in the UI (e.g., status bar). It includes the message content and a timeout duration.

### Constructor

```python
def __init__(self, message: str, timeout: int = 10) -> None
```

- **Arguments:**
  - `message: str` - The status message content.
  - `timeout: int` - Duration in seconds for which the message should be displayed (default: 10 seconds).

### Properties

#### `message`

**Signature:**
```python
@property
def message(self) -> str
```
- **Returns:** `str` - The status message content.

#### `timeout`

**Signature:**
```python
@property
def timeout(self) -> int
```
- **Returns:** `int` - The duration in seconds.

**Usage Example:**

```python
# Create a status message
status = StatusMessage(message="Processing data...", timeout=5)

# Access properties
print(f"Msg: {status.message}, Timeout: {status.timeout}")
```

---

## `CurrentStarSystemMessage` Class

**Introduction:**
Data class representing information about the current star system. Inherits from `__StarSystemMessageBase`.

### Properties

#### `star_system`
- **Type:** `str`
- **Description:** The name of the star system.

#### `system_address`
- **Type:** `int`
- **Description:** The unique system address (id64).

#### `star_pos`
- **Type:** `List[float]`
- **Description:** The star position coordinates `[x, y, z]`.

#### `star_class`
- **Type:** `str`
- **Description:** The class of the star.

### Methods

#### `update_from_event(journal: Dict[str, Any]) -> None`

Updates the message properties from a journal event dictionary.

- **Arguments:**
  - `journal: Dict[str, Any]` - The journal event data.

**Usage Example:**

```python
msg = CurrentStarSystemMessage()
msg.star_system = "Sol"
msg.system_address = 1047700512086221
msg.star_pos = [0.0, 0.0, 0.0]

# Or update from journal
event = {
    "StarSystem": "Beagle Point",
    "SystemAddress": 2882862304919,
    "StarPos": [65.25, 0.0, -0.0]
}
msg.update_from_event(event)
```

---

## `JumpToStarSystemMessage` Class

**Introduction:**
Data class representing information about a jump to a target star system. Structurally identical to `CurrentStarSystemMessage` but serves a different semantic purpose (target destination vs current location).

**Inherits from:** `__StarSystemMessageBase` (same properties and methods as `CurrentStarSystemMessage`).

---

**Maintained by:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>

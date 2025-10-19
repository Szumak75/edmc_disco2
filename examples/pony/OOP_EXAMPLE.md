# Object-Oriented Pony ORM Example

This example demonstrates a professional, object-oriented approach to using Pony ORM with the `disco2.pony312` module.

## Overview

A production-ready architecture demonstrating best practices for database management with Pony ORM. Features clean separation of concerns, reusable components, and maintainable code structure.

**✅ Tested with Python 3.11 and 3.12**

## Architecture

The example follows a clean, modular architecture:

```
oop_example.py          # Main application with Application class
├── database_manager.py # DatabaseManager - database lifecycle management
└── models.py           # Entity definitions (User, Data)
```

### Key Components

#### 1. **models.py** - Entity Definitions

Defines database entities in a separate module:
- `User` - User entity with custom methods (`get_entry_count()`)
- `Data` - Data entity with relationship to User
- `define_entities()` - Factory function for creating entities

```python
from models import define_entities

User, Data = define_entities(db)
```

#### 2. **database_manager.py** - Database Management

`DatabaseManager` class provides centralized database operations:
- Database initialization and connection
- Entity access through properties
- Statistics and maintenance methods
- Lifecycle management

```python
db_manager = DatabaseManager("database.sqlite")
db_manager.setup()

# Access entities
User = db_manager.user_entity
Data = db_manager.data_entity
```

#### 3. **oop_example.py** - Application Logic

Contains three main classes:

**DataGenerator**
- Class methods for generating sample data
- Configurable user count and entries per user

**QueryExamples**
- Demonstration of various query patterns
- Relationship navigation
- Filtering and aggregation
- Ordering and pagination

**Application**
- High-level coordination of all components
- Application lifecycle management
- Error handling and reporting

## Usage

### Running the Example

```bash
cd examples/pony
python3 oop_example.py
```

### Key Features Demonstrated

1. **Object-Oriented Design**
   - Clean separation of concerns
   - Encapsulated database operations
   - Reusable components

2. **Entity Management**
   - Direct entity access (after `generate_mapping()`)
   - Custom entity methods
   - Relationship navigation

3. **Query Patterns**
   - Basic queries and filtering
   - Relationship traversal
   - Aggregates and statistics
   - Ordering and pagination

4. **Database Operations**
   - Automatic table creation
   - Data generation
   - Statistics retrieval
   - Data cleanup

## Important Notes

### Direct Entity Access

After `db.generate_mapping()`, entities are accessed **directly**:

```python
# ✓ Correct - Direct access
user = User(name="Alice")
data = Data(user=user, data="text")

# ✗ Wrong - Through database instance
user = db.User(name="Alice")  # This won't work!
```

### Module Setup

The example properly configures `disco2.pony312` module aliases:

```python
import disco2.pony312
sys.modules["pony"] = disco2.pony312

import disco2.pony312.orm
sys.modules["pony.orm"] = disco2.pony312.orm
```

This ensures compatibility with Python 3.11+ while using the modified Pony ORM.

## API Reference

### DatabaseManager

```python
class DatabaseManager:
    def __init__(self, db_path: str, create_tables: bool = True)
    def setup(self) -> None
    def get_stats(self) -> dict
    def clear_data(self) -> None
    
    @property
    def database(self) -> Database
    
    @property
    def user_entity(self) -> EntityClass
    
    @property
    def data_entity(self) -> EntityClass
```

### DataGenerator

```python
class DataGenerator:
    @classmethod
    def generate_users_with_data(
        cls,
        db_manager: DatabaseManager,
        user_count: int = 5,
        entries_per_user: int = 3
    ) -> None
```

### Application

```python
class Application:
    def __init__(self, db_path: str = "oop_example.sqlite")
    def initialize(self) -> None
    def generate_data_if_needed(self) -> None
    def run_examples(self) -> None
    def show_summary(self) -> None
    def run(self) -> None
```

## Comparison with Simple Example

| Aspect | Simple Example | OOP Example |
|--------|----------------|-------------|
| Structure | Single file | Multi-module |
| Database | Direct `Database()` calls | `DatabaseManager` class |
| Entities | Inline definitions | Separate `models.py` |
| Queries | Inline in `main()` | `QueryExamples` class |
| Data Generation | Function | `DataGenerator` class |
| Coordination | Sequential code | `Application` class |
| Reusability | Low | High |
| Maintainability | Basic | Professional |

## When to Use This Pattern

Use the OOP pattern when:
- Building production applications
- Need code reusability
- Multiple developers working together
- Complex database operations
- Long-term maintenance expected
- Testing is important

Use the simple pattern when:
- Quick prototyping
- Learning Pony ORM
- Simple scripts
- One-off tasks

## Files Generated

- `oop_example.sqlite` - SQLite database file (auto-created)
- Tables: `User`, `Data` (auto-created)

## Requirements

- Python 3.11+
- disco2.pony312 module (included in project)

## License

Part of EDMC-Disco2 plugin project.

---

**Author:** Jacek 'Szumak' Kotlarski  
**Created:** 2025-10-19

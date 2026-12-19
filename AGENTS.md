# Konfiguracja AI dla projektu EDMC-Disco2

**⚠️ CRITICAL - External Libraries:**

The following directories contain **local copies** of external libraries and **MUST NOT** be modified:
- **`disco2/jsktoolbox/`** - JskToolBox utility library (synchronized from external repository)
- **`disco2/pony312/`** - Pony ORM library (synchronized from external repository)

**These directories are READ ONLY:**
- ❌ **DO NOT MODIFY** - Changes will be overwritten from repository during sync
- ❌ **DO NOT SUGGEST MODIFICATIONS** to files in these directories
- ✅ **DOCUMENT API REQUESTS** in [TODO.md](TODO.md) under "External Library Requests" section
- ✅ **READING IS ALLOWED**: You MUST be able to read these files to understand class definitions, method signatures, and types required for your tasks.
- ❌ **MODIFICATION IS FORBIDDEN**: You MUST NOT modify, delete, or suggest any changes to the code within these directories.
- ✅ **SEARCHING IS ALLOWED**: These folders should be included in search results (e.g., `find`, `grep`) when you need to locate definitions from these libraries.

**If API modifications or extensions are needed:**
1. Never suggest direct changes to `disco2/jsktoolbox/` or `disco2/pony312/`
2. Instead, document the requirement in [TODO.md](TODO.md) using provided template
3. Explain the needed change and use case
4. Suggest workarounds using existing API if possible

## ⚠️ CRITICAL - Project Database Protection

The `data/` directory contains the current SQL database and related database
files used by the project. These files contain project data whose recovery
would be costly.

**`data/` is READ-ONLY for automated work:**

- ❌ **DO NOT MODIFY** files inside `data/`
- ❌ **DO NOT DELETE** or rename the directory or any file inside it
- ❌ **DO NOT OVERWRITE**, truncate, migrate, repair or recreate database files
- ❌ **DO NOT run destructive database operations** against files in `data/`
- ❌ **DO NOT move, copy over or replace the active database**
- ❌ **DO NOT include `data/` in cleanup, reset or bulk-format operations**
- ✅ **READING and listing are allowed** when required for diagnosis
- ✅ **Database changes must be performed only by the user or through an
  explicitly approved, separately planned operation**

Before any command or tool call that could affect filesystem contents, verify
that its path does not resolve inside `data/`. If a requested task requires
changing the database or its files, stop and ask for explicit confirmation
before proceeding.

---

## Project Versioning

### Semantic Versioning Rules

**CRITICAL:** Version format: **X.Y.Z** (MAJOR.MINOR.PATCH)

**MANDATORY RULES:**
1. **Every project change MUST increment Z (patch)** - even small fixes
2. **When incrementing Y (minor), reset Z to 0** - new features
3. **When incrementing X (major), reset Y and Z to 0** - breaking changes

**Examples:**
```
Current: 0.2.3
- Bug fix       → 0.2.4  (increment Z)
- New feature   → 0.3.0  (increment Y, reset Z)
- Breaking API  → 1.0.0  (increment X, reset Y and Z)
```

**Versioning Guide:**
- **X (MAJOR):** Breaking changes, incompatible API changes
- **Y (MINOR):** New features, backward-compatible additions
- **Z (PATCH):** Bug fixes, small improvements, refactoring

### Files to Update

**ALWAYS update BOTH files when changing version:**

1. **`pyproject.toml`:**
   ```toml
   [tool.poetry]
   version = "0.2.0"  # ← Update here
   ```

2. **`disco2/__init__.py`:**
   ```python
   __version_info__: tuple[int, int, int] = (0, 2, 0)  # ← Update here
   ```

### CHANGELOG.md Maintenance

**MANDATORY:** Every version change **MUST** include an update to `CHANGELOG.md`.

**Format (Keep a Changelog standard):**

```markdown
## [X.Y.Z] - YYYY-MM-DD

### Added
- New features added in this version.

### Changed
- Changes to existing functionality.

### Fixed
- Bug fixes.

### Removed
- Features or code removed in this version.
```

**Rules:**
- Keep unreleased changes under `## [Unreleased]` section at the top.
- Move `[Unreleased]` entries to a new versioned section when releasing.
- **Date = version release date**, not individual commit dates. One section per version, regardless of how many commits were made that day.
- Changes are grouped **by version** (Added / Changed / Fixed / Removed), not by date or commit.
- Use past tense in descriptions (e.g., "Added X", "Fixed Y").
- Each entry should be a single line; add detail only when necessary.
- Do not leave CHANGELOG.md empty or outdated - it is the official release history.

**Checklist:**
- [ ] Determine change type (MAJOR/MINOR/PATCH)
- [ ] Update both files with matching version
- [ ] Update `CHANGELOG.md` with a new versioned section
- [ ] Commit: `chore: bump version to X.Y.Z`
- [ ] Tag: `git tag vX.Y.Z`

---

<!--
SZABLON KONFIGURACJI DLA PROJEKTÓW PYTHON
==========================================
Instrukcja użycia:
1. Skopiuj ten plik do głównego katalogu swojego projektu jako AGENTS.md
2. Zamień wszystkie zmienne w nawiasach klamrowych {VARIABLE} na właściwe wartości
3. Dostosuj sekcje do specyfiki swojego projektu
4. Usuń tę sekcję komentarza

ZMIENNE KONFIGURACYJNE:
- EDMC-Disco2           - Nazwa projektu (np. "MyAwesomeProject")
- disco2           - Nazwa pakietu Python (np. "myproject")
- Jacek 'Szumak' Kotlarski            - Imię i nazwisko autora (np. "Jan Kowalski")
- szumak@virthost.pl           - Email autora (np. "jan@example.com")
- 3.11+         - Minimalna wersja Python (np. "3.10+", "3.11+")
- tests               - Katalog z testami (domyślnie "tests")
- docs               - Katalog z dokumentacją (domyślnie "docs")
- examples           - Katalog z przykładami (opcjonalny)
-->

## Konfiguracja plików

Uwzględnij tylko pliki źródłowe Python i testy.

**files.include**

- `disco2/**/*.py`
- `tests/**/*.py`

Wyklucz katalogi wirtualnego środowiska, pamięć podręczną i inne pliki pomocnicze.

**files.exclude**

- `.venv/**`
- `venv/**`
- `.pytest_cache/**`
- `__pycache__/**`
- `dist/**`
- `build/**`
- `*.egg-info/**`
- `.git/**`
- `examples/**` # Usuń jeśli chcesz uwzględnić przykłady

## Instrukcje dotyczące zachowania

Sekcje poniżej opisują preferowane ustawienia dla agentów AI (Gemini, Copilot, Claude, itp.).

### Język i zarządzanie projektem

- `language`: `Python 3.11+`
- `project_management`: Projekt używa Poetry. Uruchamiaj narzędzia poprzez `poetry run <polecenie>` (np. `poetry run pytest`).
- `version_control`: Git

### Styl kodowania

- Formatuj kod przy użyciu `black`; po zmianach wykonaj `poetry run black .`.
- Pliki Markdown formatuj przy użyciu `prettier`; uruchamiaj `poetry run prettier --write <ścieżka>`.
- Przestrzegaj PEP 8 i waliduj styl poleceniem `poetry run pycodestyle`.
- Dodawaj adnotacje typów do nowych funkcji i metod.
- Preferuj pojedyncze cudzysłowy, chyba że podwójne są wymagane.

#### Struktura klas i organizacja kodu

**Wymagania bezwzględne dla organizacji klas:**

1. **Sekcje kodu:** Kod klasy musi być podzielony na sekcje oddzielone separatorami (komentarzami).
2. **Format separatora:** `# #[SECTION NAME]#####...` (długość 80 znaków).
3. **Kolejność sekcji:**
   - `CONSTANTS`
   - `CONSTRUCTOR`
   - `PUBLIC PROPERTIES`
   - `PROTECTED PROPERTIES`
   - `PRIVATE PROPERTIES`
   - `PUBLIC METHODS`
   - `PROTECTED METHODS`
   - `PRIVATE METHODS`
   - `STATIC/CLASS METHODS`
   - `EOF` - ostatnia linia tekstu w pliku modułu
4. **Sortowanie:** Metody i właściwości wewnątrz każdej sekcji **muszą być posortowane alfabetycznie**.
5. **Typowanie:** Wszystkie metody i właściwości muszą posiadać pełne typowanie (type hints).

**Przykład separatora:**

```python
# #[PUBLIC METHODS]####################################################################
```

#### Standardy Docstringów

**Wymagania bezwzględne:**

- **Język angielski** - wszystkie docstringi w języku angielskim
- **Format modułu** - `Author:  ` (dwie spacje po dwukropku), `Created: YYYY-MM-DD`, `Purpose: `
- **Format funkcji/metod** - krótkie streszczenie, opcjonalne sekcje `### Arguments`, `### Returns`, `### Raises`
- **Konsystencja** - jednolity autor we wszystkich modułach: `Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>`

**Sekcja `### Arguments:` - kiedy wymagana:**

- **ZAWSZE dla metod z parametrami** (oprócz `self`/`cls`)
- **WYJĄTEK:** comparatory (`__lt__`, `__le__`, `__gt__`, `__ge__`, `__eq__`, `__ne__`) - NIE wymagają
- **ZAWSZE dla setterów** - properties z parametrem value/arg
- **NIGDY dla getterów** - properties bez parametrów
- **ZAWSZE dla `__init__`** jeśli ma parametry
- **ZAWSZE dla pozostałych metod magicznych** z parametrami (`__setitem__`, `__getitem__`, etc.)

**Sekcje opcjonalne:**

- `### Returns` - **opcjonalna** dla metod `-> None` (setterzy, `__init__`)
- `### Raises` - **opcjonalna**, tylko gdy metoda faktycznie rzuca wyjątki

**Uwaga:** Pliki `__init__.py` mogą mieć uproszczone docstringi bez pełnej struktury Author/Created/Purpose.

### Testowanie

- Testy znajdują się w katalogu `tests/`.
- Klasy testowe dziedziczą po `unittest.TestCase`, a zestaw uruchamiaj przez `poetry run pytest`.
- Zapewnij pokrycie testami każdej nowej funkcjonalności.
- Uruchamiaj testy przed commitem: `poetry run pytest`
- Sprawdzaj pokrycie testami: `poetry run pytest --cov=disco2`

### Dokumentacja

<!-- Dostosuj tę sekcję do swojego projektu -->

- Główny plik dokumentacji: `README.md` (w języku angielskim)
- Dokumentacja użytkownika: `docs/` (opcjonalnie)
- Dokumentacja API: Generowana automatycznie (np. Sphinx, MkDocs)
- Przykłady użycia: `examples/` lub `examples/` (opcjonalnie)

### Wzorce architektury

#### Użycie JskToolBox (jeśli dotyczy)

Projekt wykorzystuje bibliotekę `disco2.jsktoolbox` jako fundament. Kluczowe wzorce:

##### Klasy bazowe z basetool

Wszystkie klasy z modułu `disco2.jsktoolbox.basetool` to klasy bazowe dla dziedziczenia:

- **Brak własnego konstruktora** - nie wymagają wywołania `super().__init__()`
- **Dodają właściwości i metody** - rozszerzają API klas pochodnych
- **ThBaseObject dla wątków** - zawiera deklaracje wymagane dla threading.Thread
- Zamiast `class Worker(threading.Thread)` używaj: `class Worker(ThBaseObject, Thread)`

##### ReadOnlyClass - Immutable Keys

**Cel:** Minimalizacja błędów literówkowych w nazwach kluczy słowników `BData`. Wpisywanie
nazw kluczy z klawiatury jest podatne na błędy trudne do wykrycia — IDE ich nie podkreśli,
a program może działać niepoprawnie bez sygnalizacji błędu. Dążymy do stanu, w którym
**wszystkie stałe klucze słownikowe** są definiowane przez `ReadOnlyClass`.

**Zasady wyboru wzorca — trzy poziomy zasięgu:**

| Zasięg | Wzorzec | Nazwa klasy | Lokalizacja |
|--------|---------|-------------|-------------|
| Jedna klasa | `__Keys` (prywatna subklasa) | `__Keys` (double underscore) | wewnątrz klasy |
| Cały moduł | `_Keys` (moduł-level) | `_Keys` (single underscore) | nagłówek modułu |
| Cały projekt | publiczna klasa `NazwaKeys` | `NazwaKeys` (PascalCase + `Keys`) | `disco2/keys.py` |

**Wzorzec 1 — prywatna subklasa `__Keys` (docelowy stan dla pojedynczych klas):**

Gdy klucze są używane tylko w jednej klasie, umieszczamy `__Keys` jako prywatną subklasę.
Python stosuje name mangling: `self.__Keys` → `self._NazwaKlasy__Keys`, co eliminuje
przysłanianie między klasami dziedziczącymi lub mixinami.

```python
class MyClass(BData):
    class __Keys(object, metaclass=ReadOnlyClass):
        DATA: str = '__data__'
        COUNT: str = '__count__'

    def __init__(self) -> None:
        self._set_data(key=self.__Keys.DATA, value=None, set_default_type=Optional[str])
```

**Wzorzec 2 — moduł-level `_Keys` (współdzielone przez wiele klas w module):**

Gdy kilka klas w tym samym module współdzieli klucze, definiujemy `_Keys` na poziomie modułu.

```python
class _Keys(object, metaclass=ReadOnlyClass):
    CONFIG: str = '__config__'
    STATE: str = '__state__'

class ClassA(BData):
    def setup(self) -> None:
        self._set_data(key=_Keys.CONFIG, value={}, set_default_type=Dict)

class ClassB(BData):
    def get_state(self) -> Optional[str]:
        return self._get_data(key=_Keys.STATE)
```

**Wzorzec 3 — publiczna klasa `NazwaKeys` w `disco2/keys.py` (projekt-wide):**

Gdy klucze są intencjonalnie współdzielone w całym projekcie, definiujemy publiczną klasę
w module `disco2.keys` i importujemy ją gdzie potrzeba. Przykłady: `EDKeys`, `EDEventNames`,
`ResponseDbQueryStatusKeys`.

```python
# disco2/keys.py
class ResponseDbQueryStatusKeys(object, metaclass=ReadOnlyClass):
    OK: str = 'ok'
    ERROR: str = 'error'

# użycie w dowolnym module
from disco2.keys import ResponseDbQueryStatusKeys
status = ResponseDbQueryStatusKeys.OK
```

**Reguła decyzyjna:**

```
Klucz używany tylko w jednej klasie?  →  __Keys (subklasa prywatna)
Klucz współdzielony przez klasy w module?  →  _Keys (moduł-level)
Klucz współdzielony w całym projekcie?  →  NazwaKeys w disco2/keys.py
```

##### BData - Typed Storage

Klasa `BData` zapewnia bezpieczny kontener słownikowy z kontrolą typów.

**Zasady (od 2024):**

1. **Rejestracja typów w setterach**: Używaj `set_default_type` w `_set_data()`
2. **Gettery bez rejestracji typu**: `_get_data()` nie używa `set_default_type` (przestarzałe)
3. **Typ raz ustawiony jest niezmienny**: Wymagane `_delete_data()` przed zmianą typu
4. **None zachowuje typ**: `set_default_type=None` nie zmienia istniejącego typu
5. **Typy złożone**: Obsługa `Optional[T]`, `Dict[K, V]`, `List[T]`, `Union`, zagnieżdżenia

**Preferowane metody:**

```python
# ✓ Zalecane - setter rejestruje typ
self._set_data("key", 42, set_default_type=int)

# ✓ Zalecane - getter bez set_default_type
value = self._get_data("key", default_value=0)

# ✓ Aktualizacja z zachowaniem typu, typ zmiennej jest sprawdzany, rzuca TypeError przy niezgodności
self._set_data("key", 100)
```

**Typy złożone:**

```python
from typing import Optional, Dict, List

# ✓ Optional - akceptuje wartość lub None
self._set_data("key", "text", set_default_type=Optional[str])

# ✓ Dict z typami - weryfikuje klucze i wartości
self._set_data("config", {"a": 1}, set_default_type=Dict[str, int])

# ✓ List z typem - weryfikuje wszystkie elementy
self._set_data("items", ["a", "b"], set_default_type=List[str])
```

**Dodatkowe metody:**

- `_copy_data(key)` - deep copy wartości
- `_delete_data(key)` - usuwa wartość i constraint typu
- `_clear_data(key)` - usuwa wartość, zachowuje constraint

**Wymagana obsługa Optional[T] w getterach:**

Metoda `_get_data(key)` zawsze zwraca typ `Optional[T]` (wartość lub `None`). Jeśli getter ma zwracać typ ścisły `T`, należy jawnie obsłużyć `None`.

```python
@property
def my_property(self) -> int:
    # 1. Pobierz wartość do zmiennej tymczasowej z typem Optional
    value: Optional[int] = self._get_data(key=self._Keys.MY_KEY)
    
    # 2. Sprawdź czy wartość nie jest None
    if value is None:
        # Opcja A: Zgłoś błąd (dla danych wymaganych)
        raise Raise.error(
            "Value for MY_KEY is None",
            ValueError,
            self._c_name,
            currentframe(),
        )
        # Opcja B: Zwróć wartość domyślną (jeśli dopuszczalne)
        # return 0

    # 3. Zwróć wartość (teraz pewną jako int)
    return value
```

Metoda pozwala zwrócić wartość określoną argumentem default_value w przypadku, jeśli zamienna słownikowa nie została zainicjowana `_get_data(key, default_value="abc")`.

```python
@property
def my_property(self) -> str:
    # 1. Pobierz wartość do zmiennej tymczasowej z typem Optional
    value: Optional[str] = self._get_data(key=self._Keys.MY_KEY, default_value="abc")

    # 2. Sprawdź czy wartość nie jest None
    if value is None:
        # w logice biznesowej prawie zawsze self._get_data(key) poprzedzone będzie
        # (dla bieżącego przykładu) użyciem metody: self._set_data(key, value, set_default_type=str)
        # wyjątkiem jest sytuacja, gdy metody _set_data() użyjemy opakowaną w setter właściwości
        # w konstruktorze klasy.
        #
        # `self.my_property = "123"`
        #
        # W takiej sytuacji najpierw wywołany zostanie getter, który bez
        # podanego argumentu `default_value` zawsze zwróci Null a dopiero w kolejnym kroku
        # zostanie wywołany setter, w którym będziemy chcieli zainicjować zamienną
        #
        # `self._set_data(key, value, set_default_type=str)` - gdzie value w tym przypadku będzie argumentem przekazanym równym "123"
        # Jeśli w tym przykładzie użyjemy `if value is None: raise condition ` program zostanie przerwany.
        # By wyeliminować ten problem można:
        # 1. zdefiniować domyślnie zwracaną wartość default_value,
        # 2. i/lub zwrócić tym miejscu wartość o poprawnym typie (np.: return "")
        # 3. lub unikać inicjowania zamiennych w konstruktorze przy pomocy setterów stosując w zamian self._set_data(...)
        return ""

    # 3. Zwróć wartość (teraz pewną jako int)
    return value
```

##### Lazy Imports

Biblioteka wykorzystuje leniwe importy dla lepszej wydajności. Preferowane wzorce:

```python
# ✓ Zalecane (lazy loading z __init__.py)
from disco2.jsktoolbox.configtool import Config
from disco2.jsktoolbox.logstool import LoggerClient
from disco2.jsktoolbox.netaddresstool import Address, Network

# ✗ Unikaj (działa, ale dłuższa forma)
from disco2.jsktoolbox.configtool.main import Config
```

Sprawdź `__init__.py` w każdym module by poznać dostępne leniwe importy.

##### Obsługa błędów

Do zgłaszania wyjątków używaj mechanizmu `raise Raise.error()`:

```python
from inspect import currentframe
from disco2.jsktoolbox.raisetool import Raise

# ✓ Poprawnie
raise Raise.error(
    "Invalid value",
    ValueError,
    class_name=self._c_name,
    currentframe=currentframe()
)

# ✗ BŁĄD - wyjątek nie zostanie rzucony
Raise.error("Invalid value", ValueError)
```

**WAŻNE:** `Raise.error()` **tworzy** wyjątek, ale go nie rzuca - zawsze używaj słowa kluczowego `raise`.

### Ogólne zalecenia

- Odpowiadaj w języku polskim (lub języku użytkownika).
- Komentarze i dokumentację w repozytorium zapisuj po angielsku.
- Zachowuj zwięzłą, techniczną formę odpowiedzi zgodną z konwencjami projektu.
- Przy zmianach obejmujących wiele plików przedstaw plan i poproś o akceptację.
- **ZAWSZE aktualizuj dokumentację** po zmianach w kodzie.
- **ZAWSZE przeprowadzaj versioning projektu** po zmianach w kodzie.
- **ZAWSZE aktualizuj CHANGELOG.md** po każdej zmianie wersji - opisz co zostało dodane, zmienione lub naprawione.

### Checklist aktualizacji dokumentacji

**KOLEJNOŚĆ AKTUALIZACJI (OBOWIĄZKOWA):**

1. **NAJPIERW: Sprawdź i zaktualizuj docstringi** w kodzie źródłowym (EN)
2. **NASTĘPNIE: Regeneruj dokumentację API** - uruchom `make docs` lub generator dokumentacji
3. **NA KOŃCU: Zaktualizuj dokumentację Markdown** - wszystkie pliki `.md`

**ZASADA:** Jeśli polecenie nie wskazuje konkretnego modułu lub klasy, przeprowadź aktualizację **dla całego projektu**.

**Lista plików dokumentacji:**

- [ ] **Docstringi w kodzie** (EN) - **ZAWSZE NAJPIERW**
- [ ] **Dokumentacja API** (automatyczna) - **PO DOCSTRINGACH**
- [ ] **README.md** - Główna dokumentacja projektu (EN)
- [ ] **docs/\*.md** - Dokumentacja użytkownika (jeśli istnieje)
- [ ] **CHANGELOG.md** - **OBOWIĄZKOWE** - Historia zmian z opisem co zmieniono w danej wersji

### Wzorce do sprawdzenia w dokumentacji

Upewnij się że wszystkie pliki dokumentacji zawierają:

1. **ReadOnlyClass** - Trzy wzorce kluczy: `__Keys` (subklasa prywatna), `_Keys` (moduł-level), `NazwaKeys` w `disco2/keys.py` - jeśli używasz JskToolBox
2. **Raise.error()** - Zawsze z `raise` keyword - jeśli używasz JskToolBox
3. **BClasses properties** - `_c_name` i `_f_name` NIE SĄ deklarowane - jeśli używasz JskToolBox
4. **Lazy imports** - Preferowane krótkie formy - jeśli używasz JskToolBox
5. **BData methods** - Nowe zasady (2024) - jeśli używasz JskToolBox:
   - Typ rejestrowany TYLKO w `_set_data()` przez `set_default_type`
   - `_get_data()` NIE używa `set_default_type` (przestarzałe)
   - Typ raz ustawiony jest niezmienny (wymaga `_delete_data()` przed zmianą)
   - `set_default_type=None` zachowuje istniejący typ
   - **Typy złożone**: Obsługa `Optional[T]`, `Dict[K, V]`, `List[T]`, `Union`, zagnieżdżenia

## Docstring Template

Docstringi tworzymy w języku angielskim według poniższych wzorców.

### Standardy formatowania

- **Author:** Dwie spacje po dwukropku - `Author:  `
- **Created:** Format YYYY-MM-DD (ISO 8601)
- **Konsystencja:** Jednolity autor - `Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>`

### Module-level Docstring

```python
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: YYYY-MM-DD

Purpose: Short, one-line summary of the module's purpose.

[Optional: More detailed description of the module's functionality,
its components, and how they fit into the larger project.]
"""
```

**Uwaga:** Pliki `__init__.py` mogą mieć uproszczone docstringi bez pełnej struktury.

### Class-level Docstring

```python
"""Short, one-line summary of the class's purpose.

[Optional: More detailed description of the class's responsibilities,
design choices, and its role (e.g., utility, data structure).]
"""
```

### Function/Method-level Docstring

```python
"""Short, one-line summary of what the function does.

[Optional: More detailed explanation of the function's logic,
its use cases, or any important algorithms used.]

### Arguments:
* arg1: type - Description of the first argument.
* arg2: Optional[type] - Description of the second, optional argument. Defaults to DefaultValue.

### Returns:
type - Description of the returned value.
# Dla metod zwracających None (setterzy, __init__):
# Pomiń całą sekcję Returns lub: "None - <krótki opis działania>"

### Raises:
* ExceptionType: Description of the condition that causes this exception to be raised.
# Sekcja opcjonalna - tylko gdy metoda rzuca wyjątki
"""
```

**Zasady sekcji:**

- `### Arguments:` - **WYMAGANA** gdy metoda ma parametry (oprócz `self`/`cls`)
  - **WYJĄTEK:** Metody magiczne comparatory (`__lt__`, `__le__`, `__gt__`, `__ge__`, `__eq__`, `__ne__`) - sekcja NIE JEST wymagana
  - **Settery** (`set_*`, `add_*`, `update_*`, itp.) - sekcja **WYMAGANA**
- `### Returns:` - **WYMAGANA** dla getterów (`get_*`, `is_*`, `has_*`, `@property`)
- `### Returns:` - **OPCJONALNA** dla metod `-> None`, jeśli dodana: `None - opis`
- `### Raises:` - **OPCJONALNA**, tylko gdy metoda faktycznie rzuca wyjątki
- Wszystkie sekcje **bez spacji przed dwukropkiem** - `### Arguments:` nie `### Arguments :`

## Markdown Documentation Template

Szablon dla dokumentacji `.md`, z naciskiem na czytelność, kontekst i przykłady.

````markdown
# [Module Name] Module

**Source:** `[path/to/module.py]`

**[High-Level Introduction]:**
_(A user-friendly paragraph explaining what this module helps the user accomplish.)_

## Getting Started

_(Explanation of how to import and perform initial setup, if any.)_

```python
from disco2.module import Class1, Class2
```

---

## `[ClassName]` Class

**[Class Introduction]:**
_(Description of the class's role and responsibilities.)_

### `[ClassName].[MethodName]()`

**[Detailed Description]:**
_(Full paragraph explaining the method's purpose and use cases.)_

**Signature:**

```python
[Full method signature]
```

- **Arguments:**
  - `arg1: type` - [Description]
- **Returns:**
  - `type` - [Description]
- **Raises:**
  - `ExceptionType`: [Condition]

**Usage Example:**

```python
# Clear, commented example
result = ClassName.method_name(argument="value")
print(result)
```

---
````

## Git Workflow

### Branch Naming Convention

<!-- Dostosuj do swojej konwencji -->

- `main` / `master` - produkcja
- `develop` - rozwój
- `feature/nazwa-funkcji` - nowe funkcjonalności
- `bugfix/nazwa-bledu` - poprawki błędów
- `hotfix/nazwa-poprawki` - pilne poprawki produkcyjne

### Git Push Policy

**⚠️ CRITICAL - NEVER USE GIT PUSH|COMMIT|ADD:**

- ❌ **NEVER execute `git push`** - User performs this manually after verification
- ❌ **NEVER execute `git commit`** - User performs this manually
- ❌ **NEVER execute `git add`** - User performs this manually
- ✅ **You CAN execute `git status`**, `git diff`, `git log` - Read operations only

**Reason:** User must verify all changes before pushing to remote repository.

### Commit Messages

Format: `<type>: <subject>`

Types:

- `feat` - nowa funkcjonalność
- `fix` - poprawka błędu
- `docs` - zmiany w dokumentacji
- `style` - formatowanie, brakujące średniki, itp.
- `refactor` - refaktoryzacja kodu
- `test` - dodanie/modyfikacja testów
- `chore` - zmiany w narzędziach, konfiguracji

Przykłady:

- `feat: add user authentication`
- `fix: correct data validation in form`
- `docs: update README with installation instructions`

## Narzędzia Development

### Poetry Commands

```bash
# Instalacja zależności
poetry install

# Dodanie nowej zależności
poetry add package-name
poetry add --group dev package-name  # dev dependency

# Aktualizacja zależności
poetry update

# Uruchomienie komend w virtualenv
poetry run python script.py
poetry run pytest
poetry run black .
```

### Formatowanie i Linting

```bash
# Formatowanie kodu
poetry run black .
poetry run black disco2/ tests/

# Sprawdzanie stylu
poetry run pycodestyle disco2/

# Type checking (jeśli używasz mypy)
poetry run mypy disco2/
```

### Testowanie

```bash
# Uruchomienie wszystkich testów
poetry run pytest

# Uruchomienie z pokryciem
poetry run pytest --cov=disco2

# Uruchomienie konkretnego testu
poetry run pytest tests/test_module.py::TestClass::test_method

# Verbose mode
poetry run pytest -v
```

## Projekt-specyficzne zasady

<!--
SEKCJA DO DOSTOSOWANIA
======================
Dodaj tutaj specyficzne zasady i wzorce dla swojego projektu:
- Specyficzna architektura (MVC, Clean Architecture, etc.)
- Własne klasy bazowe i mixiny
- Konwencje nazewnictwa specyficzne dla domeny
- Integracje z zewnętrznymi API
- Polityki bezpieczeństwa
- etc.
-->

### Przykład: Własne wzorce

```python
# Dodaj swoje własne przykłady i wzorce tutaj
```

## Kontakt i zasoby

<!-- Dostosuj do swojego projektu -->

- **Repository:** https://github.com/Szumak75/edmc_disco2
- **Documentation:** https://username.github.io/EDMC-Disco2
- **Issue Tracker:** https://github.com/Szumak75/edmc_disco2/issues
- **Maintainer:** Jacek 'Szumak' Kotlarski <szumak@virthost.pl>

## Changelog

<!-- Prowadź historię zmian w tym pliku konfiguracyjnym -->

### 2025-10-19

- Initial configuration based on AGENTS-PYTEMPLATE.md

---

**Wersja szablonu:** 1.0.0  
**Data utworzenia:** 2025-10-19  
**Bazuje na:** JskToolBox AGENTS.md best practices

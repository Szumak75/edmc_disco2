# Konfiguracja AI Agents - Uniwersalny szablon projektu

## Informacje o projekcie

- **Nazwa projektu**: `edmc_disco2`
- **Główny język**: `Python`
- **Wersja języka**: `3.11+`
- **System zarządzania**: `Poetry`
- **Repozytorium**: `git`
- **Metodologia**: `TDD (Test-Driven Development)` - **WYMAGANE**

---

## Konfiguracja plików

### Automatyczna detekcja typu projektu

Uwzględnij pliki na podstawie wykrytej struktury projektu:

**files.include** - Pliki źródłowe i testy:

<!-- Dla projektów Python -->

- `**/*.py` (gdy istnieje `pyproject.toml` lub `setup.py`)
- `disco2/**/*.py`
- `disco2/jsktoolbox/**/*.py`
- `disco2/pony/**/*.py`
- `tests/**/*.py`
- `test_*.py`

<!-- Dla projektów Shell -->

- `**/*.sh` (skrypty bash)
- `**/*.bash`
- `**/*.zsh`
- `**/*.csh`
- `bin/*` (skrypty bez rozszerzenia z shebang)

<!-- Dokumentacja (wszystkie projekty) -->

- `README.md`
- `docs/**/*.md`
- `*.md` (pliki markdown w głównym katalogu)

<!-- Konfiguracja (wszystkie projekty) -->

- `pyproject.toml`
- `.shellcheckrc`

**files.exclude** - Wykluczenia uniwersalne:

<!-- Środowiska wirtualne i cache Python -->

- `.venv/**`
- `venv/**`
- `env/**`
- `.pytest_cache/**`
- `__pycache__/**`
- `*.pyc`
- `*.pyo`
- `dist/**`
- `build/**`
- `*.egg-info/**`
- `data/**`
- `data_examples/**`
- `logs/**`

<!-- Git i systemy kontroli wersji -->

- `.git/**`
- `.svn/**`
- `.gitignore`

<!-- IDE i edytory -->

- `.vscode/**`
- `.idea/**`
- `*.swp`
- `*~`

<!-- Logi i pliki tymczasowe -->

- `*.log`
- `*.tmp`
- `tmp/**`
- `temp/**`

<!-- Node modules (jeśli używasz narzędzi JS) -->

- `node_modules/**`

<!-- Przykłady i dane testowe (opcjonalnie) -->

- `examples/**` (odkomentuj jeśli chcesz wykluczyć)
- `sample_data/**`

---

## Instrukcje dotyczące zachowania

### Język i zarządzanie projektem

<!-- Python z Poetry -->

**Dla projektów Python z Poetry:**

- **Język**: Python 3.11+ (lub wersja określona w `pyproject.toml`)
- **Zarządzanie projektem**: Projekt używa Poetry
- **Uruchamianie narzędzi**: `poetry run <polecenie>` (np. `poetry run pytest`)
- **Instalacja zależności**: `poetry install`
- **Aktualizacja**: `poetry update`

<!-- Python bez Poetry -->

**Dla projektów Python bez Poetry:**

- **Język**: Python 3.x
- **Środowisko wirtualne**: Aktywuj `.venv/bin/activate` lub `venv/bin/activate`
- **Instalacja zależności**: `pip install -r requirements.txt`
- **Uruchamianie testów**: `pytest` lub `python -m pytest`

<!-- Shell Scripts -->

**Dla projektów Shell:**

- **Język**: Bash/sh (zgodny z POSIX gdy możliwe)
- **Interpreter**: Zawsze używaj shebang: `#!/usr/bin/env bash` lub `#!/bin/sh`
- **Bezpieczeństwo**: Używaj `set -euo pipefail` na początku skryptów bash
- **Walidacja**: `shellcheck` dla wszystkich skryptów

### Styl kodowania

#### Python

**Formatowanie i walidacja:**

- **Formatter**: `black` - automatyczne formatowanie kodu
  - Uruchamianie: `poetry run black .` lub `black .`
  - Konfiguracja: Sprawdź `[tool.black]` w `pyproject.toml`
- **Linter**: `pycodestyle` lub `flake8` - zgodność z PEP 8
  - Uruchamianie: `poetry run pycodestyle .` lub `flake8 .`
- **Type checking**: `mypy` - sprawdzanie typów (opcjonalnie)
  - Uruchamianie: `poetry run mypy .`
- **Import sorting**: `isort` - sortowanie importów (opcjonalnie)
  - Uruchamianie: `poetry run isort .`

**Konwencje kodowania:**

- Przestrzegaj PEP 8 (Style Guide for Python Code)
- **WYMAGANE**: Używaj modułu `typing` dla wszystkich deklaracji typów
- **WYMAGANE**: Zawsze deklaruj typy zmiennych, argumentów funkcji i wartości zwracanych
- Używaj type hints zgodnie z PEP 484 i PEP 526
- Dla zmiennych lokalnych: `variable_name: type = value`
- Dla argumentów funkcji: `def function(arg: type) -> return_type:`
- Preferuj pojedyncze cudzysłowy `'string'`, chyba że podwójne są wymagane
- Maksymalna długość linii: 88 znaków (black default) lub 79 (PEP 8)
- Używaj f-strings do formatowania stringów (Python 3.6+)

**Docstringi:**

- Format: Google style lub NumPy style (określ preferowany)
- Struktura: Krótka linia streszczenia, następnie sekcje
- Sekcje: `### Arguments`, `### Returns`, `### Raises`, `### Examples`
- Język: Angielski (kod i dokumentacja techniczna)

#### Shell Scripts

**Formatowanie i walidacja:**

- **Formatter**: `shfmt` - formatowanie skryptów shell
  - Uruchamianie: `shfmt -w -i 2 script.sh`
  - Styl: 2 spacje wcięcia, POSIX when possible
- **Linter**: `shellcheck` - analiza statyczna
  - Uruchamianie: `shellcheck script.sh`
  - Poziom: Napraw wszystkie błędy i ostrzeżenia

**Konwencje kodowania:**

- Zawsze używaj cudzysłowów wokół zmiennych: `"$variable"`
- Używaj `[[ ]]` zamiast `[ ]` w bash (gdy nie wymaga POSIX)
- Definiuj funkcje jako: `function_name() { ... }`
- Sprawdzaj kody wyjścia: `if command; then ...`
- Używaj `readonly` dla stałych
- Komentuj nieoczywiste konstrukcje

**Bezpieczeństwo:**

```bash
#!/usr/bin/env bash
set -euo pipefail  # Exit on error, undefined var, pipe fail
IFS=$'\n\t'        # Bezpieczny Internal Field Separator
```

#### Markdown

**Formatowanie:**

- **Formatter**: `prettier` - formatowanie dokumentacji
  - Uruchamianie: `poetry run prettier --write *.md` lub `prettier --write *.md`
  - Konfiguracja: `.prettierrc` lub `package.json`
- Maksymalna długość linii: 80-100 znaków
- Używaj referencyjnych linków dla powtarzających się URL-i
- Dodawaj puste linie między sekcjami dla czytelności

### Testowanie

## **METODOLOGIA TDD (Test-Driven Development) - WYMAGANA**

**Projekt stosuje obligatoryjnie metodologię TDD:**

### Zasady TDD w projekcie:

1. **RED → GREEN → REFACTOR**
   - **RED**: Napisz test, który nie przechodzi (definiuje nową funkcjonalność)
   - **GREEN**: Napisz minimalny kod, aby test przeszedł
   - **REFACTOR**: Popraw kod zachowując działające testy

2. **Kolejność prac**:
   - ✅ **NAJPIERW**: Napisz unit testy dla nowej funkcjonalności
   - ✅ **NASTĘPNIE**: Implementuj kod spełniający testy
   - ✅ **NA KONIEC**: Refaktoryzacja i optymalizacja

3. **Wyjątki od TDD**:
   - Prototypy i proof-of-concept (wyraźnie oznaczone jako POC)
   - Kod UI/szablonów HTML (testowany manualnie lub przez testy integracyjne)
   - Skrypty one-off i narzędzia pomocnicze
   - Kod konfiguracyjny bez logiki biznesowej

4. **Pokrycie testami**:
   - Cel: **minimum 80% pokrycia kodu**
   - Sprawdzanie: `poetry run pytest --cov=obsgraph_flask --cov-report=html`
   - Każda funkcja/metoda z logiką biznesową musi mieć testy

5. **Struktura testów**:
   - Testy w katalogu `tests/`
   - Struktura mirror do kodu źródłowego
   - Nazewnictwo: `test_<module_name>.py`

### Przykład workflow TDD:

```python
# Krok 1: Napisz test (RED)
# tests/test_date_formatter.py
from obsgraph_flask.date_formatter import format_date

def test_format_date_returns_correct_format() -> None:
    result = format_date(2025, 10)
    assert result == "2025-10"

# Krok 2: Uruchom test - powinien nie przejść
# $ poetry run pytest tests/test_date_formatter.py
# FAILED - ModuleNotFoundError

# Krok 3: Napisz minimalny kod (GREEN)
# obsgraph_flask/date_formatter.py
def format_date(year: int, month: int) -> str:
    return f"{year:04d}-{month:02d}"

# Krok 4: Test przechodzi - możesz refaktoryzować
```

---

#### Python

**Framework i organizacja:**

- **Framework**: `pytest` (zalecane) lub `unittest`
- **Lokalizacja testów**: `tests/` w głównym katalogu lub obok kodu jako `test_*.py`
- **Nazewnictwo**: `test_*.py` lub `*_test.py`
- **Uruchamianie**: `poetry run pytest` lub `pytest`
- **Pokrycie kodu**: `pytest --cov=.` (wymaga `pytest-cov`)

**Konwencje testowe:**

- Klasy testowe dziedziczą po `unittest.TestCase` (unittest)
- Jeden test = jedna funkcjonalność
- Używaj fixtures dla konfiguracji testowej
- Testy jednostkowe (unit) oraz integracyjne (integration) w osobnych katalogach
- Zapewnij pokrycie testami każdej nowej funkcjonalności (cel: >80%)
- **ZAWSZE** pełne typowanie testów: argumenty, zwracane wartości, zmienne
- Nazwy testów opisowe: `test_should_return_formatted_date_when_valid_input()`

#### Shell Scripts

**Framework i organizacja:**

- **Framework**: `bats` (Bash Automated Testing System) lub `shunit2`
- **Lokalizacja testów**: `tests/` lub `test/`
- **Nazewnictwo**: `test_*.bats` lub `*_test.sh`
- **Uruchamianie**: `bats tests/` lub `./run_tests.sh`

**Konwencje testowe:**

- Testuj skrypty w izolowanym środowisku
- Używaj mock-ów dla zewnętrznych komend
- Sprawdzaj zarówno sukces jak i obsługę błędów
- Testuj exit codes

### Obsługa błędów

#### Python

**Strategia obsługi błędów:**

- Używaj specyficznych wyjątków zamiast ogólnego `Exception`
- Twórz własne klasy wyjątków gdy potrzebne: `class CustomError(Exception)`
- Do zgłaszania wyjątków używaj mechanizmu `jsktoolbox.raisetool.Raise.error(message, exception_type, class_name, frame)`
- Dokumentuj wyjątki w docstringach (sekcja `### Raises`)
- Używaj `try-except-finally` odpowiednio
- Unikaj "gołych" `except:` - zawsze określ typ wyjątku
- Loguj błędy przed re-raise lub obsługą

**Przykład dla projektów z własnym mechanizmem:**

```python
# Jeśli projekt ma własny mechanizm (jak w JskToolBox):
from jsktoolbox.raisetool import Raise
raise Raise.error(message, exception_type, class_name, frame)
```

#### Shell Scripts

**Strategia obsługi błędów:**

- Używaj `set -e` aby zatrzymać skrypt przy błędzie
- Sprawdzaj kody wyjścia: `if ! command; then handle_error; fi`
- Używaj `trap` dla cleanup: `trap cleanup EXIT ERR`
- Wypisuj informacyjne komunikaty błędów na stderr: `echo "Error" >&2`
- Zwracaj odpowiednie exit codes (0=sukces, 1-255=błąd)

### Kontrola wersji (Git)

**Jeśli projekt używa Git:**

**Konwencje commitów:**

- Format: `type(scope): subject` (Conventional Commits)
- Typy: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`
- Przykład: `feat(parser): add support for JSON input`
- Długość subject: max 50 znaków
- Body (opcjonalnie): szczegółowy opis po pustej linii

**Branche:**

- `main`/`master` - stabilna wersja produkcyjna
- `develop` - główna gałąź rozwojowa (jeśli używasz git-flow)
- `feature/*` - nowe funkcjonalności
- `bugfix/*` - poprawki błędów
- `hotfix/*` - pilne poprawki do produkcji

**Pull Requests / Merge Requests:**

- Opisuj zmiany szczegółowo
- Linkuj do issues jeśli dotyczy
- **WYMAGANE**: Wszystkie testy muszą przechodzić (zielone CI)
- **WYMAGANE**: Pokrycie kodu nie może spaść poniżej 80%
- Wykonaj review przed merge
- Dla nowych funkcjonalności: dołącz testy napisane zgodnie z TDD

**Pre-commit hooks (opcjonalnie):**

Użyj `pre-commit` framework dla automatycznej walidacji:

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.x.x
    hooks:
      - id: black
  - repo: https://github.com/koalaman/shellcheck-precommit
    rev: vx.x.x
    hooks:
      - id: shellcheck
```

### Dokumentacja

**Struktura dokumentacji:**

- `README.md` - główny plik projektu (co, dlaczego, jak używać)
- `docs/` - szczegółowa dokumentacja techniczna
- `CHANGELOG.md` - historia zmian (Keep a Changelog format)
- `CONTRIBUTING.md` - przewodnik dla kontrybutorów
- `LICENSE` - licencja projektu
- `AGENTS.md` - ten plik (konfiguracja AI)

**Format dokumentacji kodu:**

- API: Generuj ze źródeł (Sphinx dla Python, POD dla Perl)
- Przykłady użycia w `examples/` lub `samples/`
- Diagramy w `docs/diagrams/` (PlantUML, Mermaid, lub obrazy)

### Ogólne zalecenia

**Komunikacja z AI Assistant:**

- **Język odpowiedzi**: `Polski`
- **Język kodu**: Angielski (komentarze, nazwy zmiennych, dokumentacja)
- **Język dokumentacji projektu**: Angielski (README, docs)
- **Język konfiguracji**: Polski (AGENTS.md)

**Podejście do zmian:**

- Zachowuj zwięzłą, techniczną formę odpowiedzi
- **TDD FIRST**: Zawsze zacznij od testów dla nowej funkcjonalności
- Przy zmianach obejmujących wiele plików przedstaw plan i poproś o akceptację
- Testuj zmiany przed commitem
- Dokumentuj nieoczywiste decyzje projektowe
- Refaktoryzuj kod zgodnie z DRY (Don't Repeat Yourself)
- Preferuj czytelność nad "sprytne" rozwiązania

**Code Review Checklist:**

- [ ] **TDD**: Testy zostały napisane PRZED implementacją (dla nowych funkcji)
- [ ] **Testy**: Wszystkie testy przechodzą (`poetry run pytest`)
- [ ] **Pokrycie**: Pokrycie kodu ≥ 80% (`poetry run pytest --cov`)
- [ ] **Typy**: Wszystkie zmienne, argumenty i zwracane wartości mają typy
- [ ] **Mypy**: Brak błędów typowania (`poetry run mypy`)
- [ ] Kod jest zgodny z konwencjami projektu
- [ ] Dokumentacja jest aktualna
- [ ] Brak ostrzeżeń z linterów (`poetry run black`, `poetry run pycodestyle`)
- [ ] Zmiany nie psują istniejącej funkcjonalności
- [ ] Obsługa błędów jest poprawna
- [ ] Kod jest czytelny i zrozumiały

---

## Szablony dokumentacji

### Python Docstring Template

Docstringi tworzymy w języku angielskim według poniższych wzorców.

#### Module-level Docstring

```python
"""
Author:  [Author Name] --<[author_email@example.com]>
Created: [YYYY-MM-DD]

Purpose: [Short, one-line summary of the module's purpose.]

[Optional: More detailed description of the module's functionality,
its components, and how they fit into the larger project.]
"""
```

#### Class-level Docstring

```python
"""[Short, one-line summary of the class's purpose.]

[Optional: More detailed description of the class's responsibilities,
design choices, and its role (e.g., utility, data structure).]
"""
```

#### Function/Method-level Docstring

````python
"""[Short, one-line summary of what the function does.]

[Optional: More detailed explanation of the function's logic,
its use cases, or any important algorithms used.]

### Arguments:
* arg1: [type] - [Description of the first argument.]
* arg2: Optional[[type]] - [Description of the second, optional argument. Defaults to [DefaultValue].]

### Returns:
[type] - [Description of the returned value.]

### Raises:
* [ExceptionType]: [Description of the condition that causes this exception to be raised.]

### Examples:
```python
>>> function_name(arg1, arg2)
expected_result
````

"""

````

### Shell Script Documentation Template

```bash
#!/usr/bin/env bash
#
# Script: script_name.sh
# Author: [Author Name] <author@example.com>
# Created: [YYYY-MM-DD]
#
# Purpose:
#   [Short, one-line summary of what the script does.]
#
# Usage:
#   script_name.sh [options] <arguments>
#
# Options:
#   -h, --help      Display this help message
#   -v, --verbose   Enable verbose output
#   -d, --debug     Enable debug mode
#
# Examples:
#   script_name.sh --verbose input.txt
#   script_name.sh -d file1 file2
#
# Dependencies:
#   - Required commands: grep, awk, sed
#   - Optional: jq (for JSON processing)
#

set -euo pipefail
IFS=$'\n\t'

# Function documentation
# Usage: function_name <arg1> [arg2]
# Description: What the function does
# Arguments:
#   arg1 - Description of argument 1
#   arg2 - Optional description of argument 2
# Returns:
#   0 on success, 1 on failure
function_name() {
    local arg1="$1"
    local arg2="${2:-default}"
    # Function implementation
}
````

### Markdown Documentation Template

Szablon dla dokumentacji `.md`, z naciskiem na czytelność, kontekst i przykłady.

````markdown
# [Module/Component Name]

**Source:** `[path/to/source/file]`

**[High-Level Introduction]:**
_(A user-friendly paragraph explaining what this module/component helps accomplish. Focus on the "why" and benefits, not just technical function.)_

## Getting Started

_(Explanation of installation, imports, and initial setup.)_

```language
# Installation (if applicable)
pip install package_name
# or
cpan install Module::Name
# or
npm install package-name

# Import/Usage
from module import Class
# or
use Module::Name;
```

## Prerequisites

- Requirement 1
- Requirement 2
- Optional: Requirement 3

---

## Usage

### Basic Example

```language
# Simple usage example
result = function(argument)
print(result)
```

### Advanced Example

```language
# More complex scenario
# Step-by-step explanation in comments
```

---

## API Reference

### `ClassName`

**Description:**
_(Detailed description of the class/component and its purpose.)_

#### `method_name(arg1, arg2)`

**Description:**
_(Full paragraph explaining the method's purpose, behavior, and use cases.)_

**Parameters:**

- `arg1` (type): Description of first parameter
- `arg2` (type, optional): Description of second parameter. Default: `default_value`

**Returns:**

- `return_type`: Description of return value

**Raises/Throws:**

- `ExceptionType`: When this exception occurs

**Example:**

```language
# Practical example with output
result = obj.method_name("value1", "value2")
print(result)
# Output: expected output
```

---

## Configuration

_(If applicable: configuration options, environment variables, config files)_

## Troubleshooting

### Common Issues

**Issue 1:**

- **Symptom:** Description
- **Cause:** Explanation
- **Solution:** How to fix

---

## Contributing

_(Guidelines for contributors if this is an open project)_

## License

_(License information)_

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history.
````

---

## Narzędzia deweloperskie - Zalecane zestawy

### Python Tools

**Podstawowe (zawsze):**

- `black` - code formatter
- `pytest` - testing framework
- `pycodestyle` lub `flake8` - linting

**Rozszerzone (zalecane):**

- `mypy` - type checking
- `isort` - import sorting
- `bandit` - security linting
- `coverage` lub `pytest-cov` - code coverage
- `sphinx` - documentation generator
- `pre-commit` - git hooks framework

**Poetry dependencies example:**

```toml
[tool.poetry.group.dev.dependencies]
black = "^23.0.0"
pytest = "^7.0.0"
pycodestyle = "^2.11.0"
mypy = "^1.5.0"
isort = "^5.12.0"
pytest-cov = "^4.1.0"
```

### Shell Script Tools

**Podstawowe:**

- `shellcheck` - static analysis
- `shfmt` - formatter

**Rozszerzone:**

- `bats` - testing framework
- `bashate` - style checker
- `checkbashisms` - POSIX compliance

**Installation:**

```bash
# Ubuntu/Debian
sudo apt install shellcheck shfmt

# macOS
brew install shellcheck shfmt bats-core

# Using snap
snap install shellcheck shfmt
```

**Installation:**

```bash
# CPAN
cpan Perl::Tidy Perl::Critic Test::More Devel::Cover

# cpanminus
cpanm Perl::Tidy Perl::Critic Test::More Devel::Cover
```

### Universal Tools

**Wszystkie projekty:**

- `git` - version control
- `prettier` - markdown/JSON/YAML formatter
- `editorconfig` - consistent editor settings
- `pre-commit` - git hooks (multi-language)

**CI/CD Tools:**

- GitHub Actions
- GitLab CI
- Jenkins
- Travis CI

---

## Konfiguracja per język - Quick Start

### Python Project Checklist

```bash
# Initial setup
poetry init  # or python -m venv .venv
poetry install  # or pip install -r requirements.txt

# Create basic structure
mkdir -p src tests docs
touch README.md CHANGELOG.md .gitignore

# Configure tools
poetry add --group dev black pytest pycodestyle
poetry run black --version

# Setup pre-commit (optional)
poetry add --group dev pre-commit
pre-commit install

# First commit
git init
git add .
git commit -m "chore: initial project setup"
```

### Shell Project Checklist

```bash
# Install tools
# (system-specific, see Shell Script Tools above)

# Create structure
mkdir -p bin lib tests docs
touch README.md .shellcheckrc

# Create .shellcheckrc
cat > .shellcheckrc << 'EOF'
# Enable all optional checks
enable=all

# Disable specific checks if needed
# disable=SC2034  # Unused variables
EOF

# Make scripts executable
chmod +x bin/*.sh

# Test
shellcheck bin/*.sh
```

---

## Adaptacja szablonu

### Jak dostosować ten szablon do swojego projektu:

1. **Skopiuj plik**: `cp AGENTS-TEMPLATE.md AGENTS.md`

2. **Uzupełnij sekcję "Informacje o projekcie"**:
   - Wpisz nazwę projektu
   - Określ główny język
   - Wybierz system zarządzania

3. **Dostosuj sekcje files.include/exclude**:
   - Odkomentuj odpowiednie wzorce dla używanego języka
   - Dodaj specyficzne ścieżki projektu
   - Usuń nieużywane sekcje

4. **Wybierz preferencje językowe**:
   - Określ język komunikacji z AI
   - Zachowaj język dokumentacji

5. **Skonfiguruj narzędzia**:
   - Zainstaluj zalecane narzędzia dla swojego języka
   - Utwórz pliki konfiguracyjne (`.shellcheckrc`, `.perltidyrc`, etc.)

6. **Dostosuj konwencje**:
   - Zmodyfikuj style guide według preferencji zespołu
   - Dodaj specyficzne reguły projektu

7. **Usuń nieużywane sekcje**:
   - Jeśli nie używasz danego języka, usuń jego sekcję
   - Uprość dokument do rzeczywistych potrzeb

### Przykład: Projekt Shell-only

```markdown
## Informacje o projekcie

- **Nazwa projektu**: `SystemTools`
- **Główny język**: `Shell`
- **Wersja języka**: `bash 5+`
- **System zarządzania**: `Manual`
- **Repozytorium**: `git`

**files.include**

- `**/*.sh`
- `bin/*`
- `*.md`

**files.exclude**

- `.git/**`
- `*.log`
- `tmp/**`
```

---

## Wersjonowanie szablonu

- **Wersja**: 1.0.0
- **Data utworzenia**: 2025-10-15
- **Autor**: Jacek Kotlarski
- **Ostatnia aktualizacja**: 2025-10-15

### Historia zmian

- `1.0.0` (2025-10-15): Dostosowanie konfiguracji dla projektu edmc_disco2

---

## Dodatkowe zasoby

### Style Guides

- **Python**: [PEP 8](https://peps.python.org/pep-0008/), [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
- **Shell**: [Google Shell Style Guide](https://google.github.io/styleguide/shellguide.html)
- **Perl**: [Perl Best Practices](http://shop.oreilly.com/product/9780596001735.do)

### Narzędzia i dokumentacja

- **Poetry**: https://python-poetry.org/
- **ShellCheck**: https://www.shellcheck.net/
- **Perl::Critic**: https://metacpan.org/pod/Perl::Critic
- **Pre-commit**: https://pre-commit.com/
- **Conventional Commits**: https://www.conventionalcommits.org/

---

**Uwaga**: Ten szablon jest punktem wyjścia. Dostosuj go do specyficznych potrzeb swojego projektu, zespołu i organizacji.

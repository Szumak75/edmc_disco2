# System Komunikacji i Wymiany Danych

**Wersja dokumentu:** 1.1 (Draft)
**Data:** 2026-02-09
**Status:** Propozycja Architektury

---

## 1. Koncepcja Architektoniczna

System opiera się na modelu **Message-Driven Architecture** z centralnym Dispatcherem pełniącym rolę orkiestratora.

### Główne Założenia
1.  **Wszystko jest obiektem:** Eliminujemy przesyłanie surowych słowników (`Dict`). Każda informacja to typowany obiekt DTO (Data Transfer Object).
2.  **Dispatcher jako "Smart Broker":** Dispatcher nie tylko przekazuje wiadomości, ale analizuje ich treść, decyduje o trasowaniu i ewentualnie transformuje dane (np. `JournalMessage` -> `GuiUpdateMessage`).
3.  **Sekwencyjność Bazy Danych:** Dostęp do SQLite jest ściśle kolejkowany.
4.  **Asynchroniczność GUI:** Interfejs nie może być blokowany przez operacje w tle.

---

## 2. Wzorce Komunikacji

W systemie wyróżniamy dwa główne wzorce komunikacji:

### A. Wzorzec "Fire-and-Forget" (Zdarzenia)
Używany dla danych przychodzących z gry (Journal) oraz notyfikacji.
*   **Nadawca:** `load.py` (Client)
*   **Pośrednik:** Dispatcher
*   **Odbiorcy:** Procesory (DB, Screenshot), GUI.
*   **Przepływ:** Jeden komunikat wejściowy może wygenerować wiele komunikatów wyjściowych do różnych kolejek (**Fan-out**).

### B. Wzorzec "Request-Reply" (Zapytania)
Używany gdy GUI potrzebuje danych z bazy (np. "pokaż historię skoków").
*   **Nadawca:** GUI (np. `HistoryTab`)
*   **Wykonawca:** `DbProcessor`
*   **Mechanizm:**
    1. GUI tworzy tymczasową kolejkę zwrotną.
    2. GUI wysyła `DbQueryMessage` zawierający **Obiekt Zapytania** (np. `QStarSystem`) oraz `reply_queue`.
    3. Dispatcher przekazuje zapytanie do `DbProcessor`.
    4. `DbProcessor` wykonuje zapytanie w `db_session`.
    5. **Kluczowe:** `DbProcessor` serializuje wynik (np. metodą `.to_dict()` z Pony ORM) do bezpiecznej struktury danych (DTO/Dict), aby uniknąć problemów z *lazy loading* po zamknięciu sesji.
    6. `DbProcessor` odsyła `DbResponseMessage` z danymi bezpośrednio do `reply_queue`.

---

## 3. Hierarchia Klas Wiadomości

Wszystkie komunikaty dziedziczą po klasie bazowej.

### Klasa Bazowa
```python
@dataclass
class DiscoMessage:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = field(default_factory=time.time)
```

### Typy Komunikatów

#### 1. Komunikaty Wejściowe (Input)
Generowane przez `load.py`.

*   **`RawJournalMessage(DiscoMessage)`**
    *   `cmdr: str`
    *   `is_beta: bool`
    *   `raw_data: Dict[str, Any]` (oryginalny JSON)
    *   *Metoda:* `get_event_type() -> str`

#### 2. Komunikaty Wewnętrzne/Przetwarzania (Processing)
Generowane przez Dispatchera po analizie wejścia.

*   **`DbArchivalMessage(DiscoMessage)`** - Do `DbProcessor`
    *   `data: Dict` (dane przygotowane do zapisu)
    *   `table_name: str` (opcjonalnie, jeśli dispatcher decyduje o tabeli)

*   **`ScreenshotProcessingMessage(DiscoMessage)`** - Do `ScreenshotProcessor`
    *   `filename: str`
    *   `system: str`
    *   `body: str`

*   **`GuiUpdateMessage(DiscoMessage)`** - Do wątku GUI
    *   `widget_id: str` (target)
    *   `key: str`
    *   `value: Any`

#### 3. Komunikaty Zapytań (Query)
Generowane przez GUI, kierowane do Bazy.

*   **`DbQueryMessage(DiscoMessage)`**
    *   `query_object: Any` (np. instancja `QStarSystem` z kryteriami wyszukiwania)
    *   `reply_queue: Queue`
    *   *Uwaga:* Obiekt `query_object` definiuje czego szukamy.

*   **`DbResponseMessage(DiscoMessage)`**
    *   `status: str` (OK/ERROR)
    *   `data: Union[Dict, List[Dict], None]` (Zmaterializowane dane, nie obiekty `db.Entity`!)
    *   `error_msg: Optional[str]`

---

## 4. Architektura Wątków i Dispatchera

### 4.1. Model Dwuwątkowy Dispatchera

Zgodnie z wymaganiami, Dispatcher zostanie podzielony na dwa niezależne tory przetwarzania (wątki), aby oddzielić obsługę żądań od dystrybucji zdarzeń zwrotnych.

#### A. Input Dispatcher (Request/Command Router)
*   **Rola:** Obsługa ruchu "w głąb" systemu (od Klientów/Journala do Procesorów).
*   **Wejście:** Główna kolejka `input_queue`.
*   **Logika:**
    1.  Pobiera wiadomość (`DiscoMessage`).
    2.  Analizuje typ wiadomości i zawartość.
    3.  **Normalizacja:** Zamienia `RawJournalMessage` na typowane DTO (np. `ScanMessage`). Dzięki temu GUI i DB operują na tym samym formacie danych.
    4.  **Routing Hybrydowy:**
        *   Dla zdarzeń krytycznych (Jump): Kieruje do DB w trybie "Przetwórz i Zwróć Kontekst".
        *   Dla zdarzeń masowych (Scan): Kieruje RÓWNOLEGLE do DB (zapis) i do GUI (wyświetlanie).

#### B. Output Dispatcher (Event/Notification Router)
*   **Rola:** Obsługa ruchu "zwrotnego" (od Procesorów do Klientów/GUI) oraz broadcasting.
*   **Wejście:** Kolejka `output_queue`.
*   **Logika:**
    1.  Odbiera powiadomienia o zmianie stanu (np. "System Zmieniony", "Pobrano Historię").
    2.  Rozsyła obiekty DTO do zarejestrowanych kolejek konsumentów GUI.

---

## 5. Scenariusze Przepływu Danych (Data Flow Strategies)

System będzie stosował różne strategie w zależności od wagi zdarzenia.

### 5.1. Scenariusz "Context Switch" (FSDJump, Location)
Zdarzenie zmiany systemu. Wymaga pobrania danych historycznych z bazy, aby GUI pokazało pełny obraz (np. notatki, wcześniejsze odkrycia).

1.  `load.py` -> `RawJournalMessage` -> **Input Dispatcher**.
2.  Dispatcher wykrywa zmianę systemu.
3.  Dispatcher -> `SystemContextRequest` -> **DbProcessor**.
4.  **DbProcessor:**
    *   Archiwizuje skok.
    *   Pobiera pełne dane systemu (relacje, historia).
    *   Tworzy `SystemContextMessage` (bogate DTO).
5.  DbProcessor -> `SystemContextMessage` -> **Output Dispatcher**.
6.  Output Dispatcher -> Broadcast do wszystkich aktywnych zakładek GUI.
7.  **GUI:** Czyści widok i ładuje nowe dane.

### 5.2. Scenariusz "Live Feed" (Scan, FSDTarget)
Zdarzenia przyrostowe. Użytkownik chce widzieć efekt natychmiast. Czekanie na bazę danych jest zbędne i szkodliwe (opóźnienia).

1.  `load.py` -> `RawJournalMessage` -> **Input Dispatcher**.
2.  Dispatcher transformuje: `Raw` -> `ScanMessage` (DTO).
3.  **Parallel Push:**
    *   Dispatcher -> `ScanMessage` -> **DbProcessor** (Zapis w tle).
    *   Dispatcher -> `ScanMessage` -> **Output Dispatcher** -> **GUI Queue**.
4.  **GUI:** Otrzymuje gotowy obiekt `ScanMessage` i dopisuje go do listy.
    *   *Zaleta:* GUI nie parsuje JSONa. Używa tego samego DTO co baza.
    *   *Zaleta:* Brak opóźnień wynikających z kolejkowania zapisu SQLite.

#### 5.2.1. Złożona Analiza i Uzupełnianie Danych (Data Enrichment)
W pewnych sytuacjach (np. analiza wielu rekordów skanowania), dane z pojedynczego zdarzenia mogą być niewystarczające.
*   Jeśli GUI po odebraniu `ScanMessage` stwierdzi brak niezbędnych danych (np. historycznych):
    *   GUI wysyła asynchroniczne zapytanie `DbQueryMessage` (Scenariusz 5.3) w celu pobrania uzupełniających informacji.
    *   Zapobiega to blokowaniu wyświetlania podstawowych danych, a pełne dane pojawiają się "z opóźnieniem" po przetworzeniu przez bazę.

### 5.3. Scenariusz "User Query" (Kliknięcie w GUI)
Użytkownik jawnie żąda danych.

1.  GUI -> `DbQueryMessage` (z `reply_queue`) -> **Input Dispatcher**.
2.  Dispatcher -> **DbProcessor**.
3.  DbProcessor wykonuje zapytanie (Priority High).
4.  DbProcessor -> `DbResponseMessage` -> **GUI Reply Queue**.

---

## 6. Implementacja Pony ORM i Bezpieczeństwo Wątków

### 5.1. Problem Lazy Loading
Pony ORM wymaga aktywnej sesji (`db_session`) do dostępu do atrybutów relacyjnych. Przekazanie obiektu `db.Entity` do innego wątku spowoduje błąd, gdy sesja w wątku źródłowym zostanie zamknięta.

### 5.2. Rozwiązanie: Serializacja w Procesorze
1.  **Zapytanie:** `DbProcessor` otrzymuje `DbQueryMessage` z obiektem kryteriów (DTO, np. `QStarSystem`), a nie encją bazodanową.
2.  **Przetwarzanie:** Wewnątrz `db_session`:
    *   Pobierane są encje (np. `TSystem`).
    *   **CRITICAL:** Encje są konwertowane na słowniki lub bezpieczne obiekty DTO (np. `result = entity.to_dict()`). To wymusza pobranie danych z bazy.
3.  **Odpowiedź:** Do `reply_queue` trafia słownik/DTO, który jest bezpieczny dla wątków.

---

## 6. Implementacja Połączeń (Mixins)

### `MessageProducerMixin`
Dla klas wysyłających (np. GUI Widgets, Load.py).
*   `_dispatcher_queue: Queue`
*   `send_to_dispatcher(msg: DiscoMessage)`

### `MessageConsumerMixin`
Dla procesorów (Workers).
*   `_input_queue: Queue`
*   `process_message(msg: DiscoMessage)` (metoda abstrakcyjna)

### `QueryableMixin` (Dla GUI)
Ułatwia wzorzec Request-Reply.
*   `query_database(query: DbQueryMessage, timeout: float) -> DbResponseMessage`
    *   Tworzy tymczasową kolejkę.
    *   Wysyła zapytanie.
    *   Czeka na odpowiedź (blokuje wątek GUI czy używa `root.after`? -> **Preferowane asynchroniczne callbacki w Tkinter**, aby nie zamrozić okna).

---

## 6. Plan Działania

1.  **Struktura Danych:** [x] Stworzenie `disco2/comm_messages.py` z definicjami klas.
2.  **Infrastruktura:** [x] Implementacja Mixinów komunikacyjnych.
3.  **Refaktoryzacja Dispatchera:** [x] Przebudowa pętli `run()` na obsługę typów wiadomości.
4.  **Refaktoryzacja DbProcessor:** [x] Obsługa `DbArchivalMessage` oraz `DbQueryMessage`.
5.  **Refaktoryzacja GUI:** [x] Wdrożenie asynchronicznych zapytań do bazy.

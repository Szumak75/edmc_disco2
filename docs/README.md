# EDMC-Disco2 Documentation Index

**Author:**  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
**Created:** 2025-10-19
**Last reviewed:** 2026-12-19
**Version:** 1.1

## Architecture documentation

- [COMM.md](COMM.md) - Current queue topology, message boundaries,
  fan-out, request-reply and lifecycle semantics.
- [MESSAGES.md](MESSAGES.md) - Reference for every `DiscoMessage` subclass
  and the remaining raw-payload migration boundaries.
- [ENGINES.md](ENGINES.md) - `App`, `Disco2` and dispatcher lifecycle.
- [MODULES.md](MODULES.md) - Queue-connected processors and GUI workers.
- [DATABASE.md](DATABASE.md) - `DbProcessor`, ORM ownership and database
  request/write paths.

## Other documentation

- [DEPENDENCIES.md](DEPENDENCIES.md) - External, EDMC and internal
  dependencies.
- [PLUGIN_API.md](PLUGIN_API.md) - EDMC plugin callbacks and lifecycle API.
- [EXAMPLES.md](EXAMPLES.md) - Practical plugin and testing examples.
- [DATABASE_MODELS.md](DATABASE_MODELS.md) - Database entity reference.
- [EXTERNAL_LIBRARIES.md](EXTERNAL_LIBRARIES.md) - Bundled library usage.

## Recommended reading order

For communication-layer work:

1. [COMM.md](COMM.md)
2. [MESSAGES.md](MESSAGES.md)
3. [ENGINES.md](ENGINES.md)
4. [DATABASE.md](DATABASE.md)
5. [MODULES.md](MODULES.md)

For general plugin work, start with [PLUGIN_API.md](PLUGIN_API.md), then
consult [COMM.md](COMM.md) before adding a worker or queue.

## Documentation rules

- Documentation describes the current implementation, not retired APIs.
- Examples must use concrete `DiscoMessage` subclasses at queue boundaries.
- Raw journal/CAPI payloads are documented only where they are still an
  intentional migration boundary.
- ORM entities and Tk widgets must not be passed between worker threads.
- The external library copies in `disco2/jsktoolbox/` and `disco2/pony312/`
  are read-only and must not be modified.

## Document status

| Document | Last reviewed | Status |
| --- | --- | --- |
| `COMM.md` | 2026-12-19 | Current |
| `MESSAGES.md` | 2026-12-19 | Current |
| `ENGINES.md` | 2026-12-19 | Current |
| `MODULES.md` | 2026-12-19 | Current |
| `DATABASE.md` | 2026-12-19 | Current |

**Maintained by:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>

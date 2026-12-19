# QueueTool Review and Migration TODO

**Scope:** Review of `disco2.jsktoolbox.queuetool` against the current
EDMC-Disco2 communication architecture.

**Review date:** 2026-12-19

**Status:** QueueTool core hardening and the internal Disco2 migration are
complete for the current worker, dispatcher and GUI handoff paths. The
reusable
`CancellationToken`/`Deadline` primitives are now implemented. QueueTool is
now the internal communication model. Only explicit compatibility boundaries
for externally supplied standard-library queues and legacy reply channels
remain.

## Current implementation status

The following universal library work has been completed:

- [x] Typed request results and public request-reply generics.
- [x] Request timeout cancellation and late-reply rejection.
- [x] Runtime worker message-type enforcement.
- [x] Queue close wake-up behavior for blocked consumers and producers.
- [x] Handler exception boundary excluding process-control exceptions.
- [x] Broadcast attempt-all behavior with aggregated delivery failures.
- [x] External diagnostic sink integration without an internal logging backend.
- [x] `CancellationToken` with idempotent cancellation, reason retention and
  timed waiting.
- [x] `Deadline` with monotonic-clock expiration and bounded wait calculation.
- [x] Generic lifecycle state and start/stop/join protocol implemented for
  QueueTool workers.
- [x] Lifecycle coordinator with ordered startup, reverse shutdown, startup
  rollback, shared join deadlines and aggregated failures.
- [x] Generic closeable-resource protocol with explicit close-and-drain
  completion implemented by `MessageQueue`.
- [x] Periodic task primitive with monotonic fixed-delay/fixed-rate scheduling,
  cancellation, exception policy and completion notification.
- [x] Named lifecycle registry with dependency ordering, duplicate detection
  and grouped start/stop/join operations.
- [x] Opt-in retry policy with retryable exception filtering, fixed/exponential
  backoff, jitter, deadlines and exhaustion callback.
- [x] Generic `Result`, `Success` and `Failure` values independent of QueueTool
  transport.
- [x] Typed event emitter with ordered callbacks, removal, weak subscriptions,
  failure isolation and explicit shutdown.
- [x] Backend-independent diagnostic events and metric sample protocols.
- [x] Development-only concurrency helpers for bounded waits, controlled
  barriers and captured thread failures.

The following items remain consuming-project responsibilities and are not
implemented in JskToolBox:

- [x] Initial Disco2 compatibility adapter and migration checklist baseline.
- [x] Tkinter handoff, domain message mapping and application lifecycle.
- [ ] Verification that Pony ORM entities do not cross queue boundaries.

## Assessment

### Already covered sufficiently

- Typed application messages through the `Message` base class.
- Separation of domain messages and transport metadata through `Envelope`.
- FIFO queues with explicit close and bounded/unbounded capacity behavior.
- Direct endpoint delivery.
- Type-based broadcast subscriptions.
- Request-reply correlation and timeout handling.
- Worker-owned queue consumption.
- Explicit drain and discard shutdown policies.
- Distinct transport, routing, request and worker error classes.
- Optional observation and diagnostic hooks.
- Structural protocols for custom queue and handler implementations.

These capabilities cover the essential communication patterns currently used
by Disco2. They can represent the current input dispatcher, output broadcast,
dedicated worker queues and one-shot database request paths.

### Not yet sufficient for a no-regression migration

The current API still requires integration work before it can preserve all
existing behavior:

1. Existing Disco2 workers use message-owned reply queues and often produce
   explicit response messages. The adapter must map that behavior to the
   typed QueueTool reply-channel model.
2. Existing Disco2 lifecycle code uses project-specific `start`, `stop`,
   sentinel and polling behavior. Those calls still require an adapter around
   the generic QueueTool lifecycle protocol.
3. Tkinter polling and GUI-thread handoff are outside QueueTool and require an
   adapter in Disco2.
4. QueueTool's broadcast delivery is not transactional. If one subscription
   queue rejects a message, the others may still receive it; the aggregated
   failure must be handled by the consuming application.
5. The current error and observer behavior needs a precise compatibility policy
   for logging, propagation and shutdown.

## Priority 0 — Required before migration

### [x] Define the initial Disco2 compatibility adapter

The first local adapter was added in `disco2/comm/queuetool_adapter.py`, not in
JskToolBox. It currently translates:

- `DiscoMessage` objects to QueueTool envelopes;
- the `StatusProcessor` legacy queue to a QueueTool message queue;
- the status worker lifecycle to QueueTool worker operations.

The adapter is intentionally incomplete. Output fan-out, request-reply,
Tkinter handoff and the remaining worker queues still require separate
migration work.

The adapter must be temporary and removable. It must not add Disco2 concepts to
the generic QueueTool API.

### [ ] Decide the request-reply compatibility model

Choose one supported migration model:

- update workers so `handle()` returns the response object;
- allow a handler to publish explicitly to `reply_to`;
- provide a request handler callback/protocol separate from one-way handlers;
- support a compatibility message carrying an existing reply channel.

The selected model must preserve typed response objects and current timeout
behavior. A generic `Any` result must not become the permanent public contract.

### [x] Define worker message-type enforcement

`MessageWorker[M]` validates the runtime message type before invoking the
handler. Invalid messages produce a clear `HandlerError`, are observable, and
always complete queue task accounting.

Static `Generic[M]` typing alone is not sufficient because the current
application routes messages dynamically at runtime.

### [x] Define lifecycle compatibility

Document and implement the complete lifecycle expected by consumers:

- start before accepting work;
- idempotent stop request;
- queue closure;
- drain or discard behavior;
- worker join;
- behavior when stopping before start;
- behavior when a handler is still running;
- behavior when a request is pending during shutdown.

The generic lifecycle behavior is implemented and covered by tests. Mapping
Disco2-specific lifecycle calls remains the responsibility of its adapter.

### [x] Define broadcast failure semantics

Specify what happens when one subscription fails during `publish()`:

- stop immediately and report partial delivery;
- attempt every subscriber and aggregate failures;
- retry failed deliveries;
- use a durable or dead-letter mechanism later.

QueueTool attempts every subscriber and raises an aggregated
`BroadcastDeliveryError` when one or more deliveries fail. The result remains
observable and does not imply all-subscriber delivery after partial failure.

## Priority 1 — Required for a robust replacement

### [x] Separate public typed request results from implementation `Any`

Change the request API to use a type parameter or a typed reply protocol, for
example `ReplyChannel[R]` and `request(...)->R`. Runtime behavior should remain
valid even though Python cannot enforce the type parameter by itself.

### [x] Add request cancellation or late-reply policy

Define behavior after `ReplyChannel.wait()` times out:

- mark the channel cancelled;
- discard a later reply;
- retain the reply for explicit polling;
- expose a cancellation exception to the worker.

The policy must prevent unbounded retention and make late handler completion
observable where required.

### [x] Make shutdown policy semantics distinct

Implement the intended difference between:

- `DRAIN`: reject new messages and process accepted messages;
- `DISCARD`: reject new messages and complete pending requests with failure;
- `REJECT_AND_DRAIN`: explicitly reject new messages while draining, with
  observable rejection events.

If two policies are intentionally equivalent, remove the redundant enum value
and document the reason.

### [x] Preserve queue wake-up guarantees

Review `MessageQueue.close()` together with blocked `get()` and `put()` calls.
The close operation should have deterministic wake-up behavior rather than
relying on polling intervals wherever possible. Verify this with concurrent
tests in the JskToolBox test suite.

### [x] Define handler exception boundaries

Review the use of `except BaseException` in `MessageWorker.run()`. Ordinary
handler failures should be captured and returned to requesters, but process
control exceptions such as `KeyboardInterrupt` and `SystemExit` should not be
silently converted into ordinary message failures unless this is an explicit
JskToolBox policy.

### [x] Preserve original error types where useful

Review when `QueueFullError`, `QueueClosedError`, `MessageRejectedError` and
`HandlerError` are wrapped or propagated. Callers should be able to distinguish
capacity exhaustion, endpoint closure, validation rejection and handler
failure.

## Priority 2 — Quality and API cleanup

### [x] Remove the duplicated public export

`DiagnosticSink` appears twice in `queuetool.__all__`. Remove the duplicate.

### [x] Review `Envelope` reply typing

The envelope currently uses a generic `R` for `reply_to`, while dispatcher
operations expose `Any` in the request path. Align the generic parameters so
the intended request and response relationship is clear to type checkers.

### [x] Review observation payload typing

`Observation[M]` uses a covariant type parameter bounded by `Message`, retaining
typed access to custom application messages.

### [x] Define endpoint ownership

`Dispatcher.register()` stores a borrowed queue and never closes it.
`unregister()` removes routing and subscriptions without closing the queue; the
application owns queue shutdown.

### [x] Define registration replacement behavior

Registering an existing endpoint raises `EndpointAlreadyRegisteredError`.
Callers must explicitly unregister before registering a replacement.

### [x] Review validation timing

Document whether message validation occurs:

- only when publishing;
- on direct send and request;
- again when a worker receives the envelope.

Dispatcher send and publish operations perform domain validation once before
enqueueing. Workers perform only runtime message-type enforcement, protecting
custom queues and direct endpoint use without repeating expensive validation.

## Disco2 migration checklist

The following functionality must be demonstrated before replacing the current
communication implementation:

- [x] Status worker delivery through a local compatibility bridge.
- [x] CAPI diagnostic worker delivery through a local compatibility bridge.
- [x] Vessel worker delivery through a typed local compatibility bridge.
- [x] Screenshot worker delivery through a typed local compatibility bridge.
- [x] Database worker delivery through a typed local compatibility bridge.
- [x] Input and output dispatcher worker delivery through typed local
  compatibility bridges.
- [x] QueueTool reply queues adopted by new Disco2 request paths.
- [x] Disco2 domain messages now implement the QueueTool `Message` contract.
- [x] Migrated dispatcher and processor paths to direct domain-message
  envelopes where their handlers support it.
- [x] Migrated status and CAPI workers to direct domain-message envelopes.
- [x] Removed the temporary raw-message transport wrapper from the adapter.
- [x] Replaced default worker input queues with QueueTool `MessageQueue`.
- [x] Migrated core GUI and processor handoff queues to QueueTool-backed
  `DiscoMessageQueue`.
- [x] Removed standard-library queues from production-created communication
  paths.
- [ ] Journal callback to dispatcher input queue.
- [ ] Fan-out to database, screenshot, vessel, status and GUI consumers.
- [ ] Dedicated endpoint delivery for GUI queues.
- [ ] Consumer-side type filtering without raw dictionary routing changes.
- [ ] Database request-reply with materialized response data.
- [ ] System search request-reply with timeout and typed result handling.
- [ ] Tkinter `after()` polling through an application adapter.
- [ ] Correct ordering within each worker queue.
- [ ] Explicit behavior when one broadcast consumer fails.
- [ ] Complete shutdown with no blocked request callers.
- [ ] Preservation of current logging and diagnostic behavior.
- [ ] Verification that no Pony ORM entity crosses a queue boundary.
- [ ] Verification that all existing project tests still pass after adapter
  migration.

## Final migration recommendation

The internal Disco2 communication layer now uses QueueTool directly for domain
messages, worker lifecycle, dispatcher routing, GUI handoff and newly created
request-reply queues. Keep the remaining compatibility boundaries until all
external callers have migrated, then remove those acceptance paths in a
separate breaking release.

The staged migration was validated in this order: simple one-way workers,
database worker, dispatcher routing, direct typed envelopes, request-reply
queues and GUI handoff queues. The remaining work is limited to deprecating
legacy caller APIs and replacing message-owned reply channels with the final
typed request API.

## Universal JskToolBox Extensions

This section contains only proposals for generic JskToolBox facilities. It must
not introduce EDMC, Disco2, database, GUI or other consuming-project concepts
into the library. Disco2 must compose these facilities locally to build its own
lifecycle and application architecture.

### [x] Provide a generic lifecycle contract

Define a small protocol or base abstraction for components that can be started,
stopped and joined. The contract should describe state inspection, idempotent
operations and failure behavior without defining an application-specific
component tree.

Potentially useful states include:

- `CREATED`;
- `STARTING`;
- `RUNNING`;
- `STOPPING`;
- `STOPPED`;
- `FAILED`.

The abstraction must remain usable for threads, queue consumers, timers and
other resources.

### [x] Provide a lifecycle coordinator

Add a generic `LifecycleCoordinator` or `ComponentGroup` that can compose
independent lifecycle-aware components. It should support:

- deterministic start order;
- reverse-order shutdown;
- independent or grouped failure handling;
- idempotent `stop` and `join`;
- configurable startup rollback;
- shutdown timeouts;
- aggregated lifecycle errors.

This would allow applications to build their own local lifecycle without
putting application-specific orchestration into JskToolBox.

### [x] Provide cancellation and stop tokens

Add a reusable cancellation primitive based on an event-like signal. It should
support:

- thread-safe cancellation;
- idempotent cancellation;
- cancellation state inspection;
- waiting with timeout;
- optional cancellation reason;
- composition of multiple cancellation sources.

Workers, polling loops, retry operations and application services should be
able to use the same abstraction instead of each defining a private stop
event convention.

### [x] Provide deadline and timeout utilities

Add a small monotonic-clock based deadline abstraction for operations that
cross multiple waits. It should prevent each layer from independently
restarting the full timeout and should expose remaining time safely.

This is useful for request-reply, worker shutdown, queue operations and nested
service calls without being tied to QueueTool.

### [x] Provide a generic closeable resource protocol

Define a common protocol for resources that reject new work after closing and
may need a final drain or join operation. The protocol should distinguish:

- close request;
- closed state;
- completion of already accepted work;
- forced termination, if supported.

QueueTool can implement this protocol, but the protocol itself should remain
available to unrelated resources.

### [x] Provide a periodic task or polling-loop primitive

Add a generic, thread-based periodic execution helper with:

- monotonic scheduling;
- cancellation support;
- configurable initial delay;
- fixed-delay and fixed-rate modes;
- exception policy;
- optional completion notification.

It must not contain Tkinter or GUI callback logic. GUI projects can adapt the
same scheduling concepts to their event loop locally.

### [x] Provide a task registry and component grouping primitive

Consider a generic registry for named running components. It should support:

- unique component names;
- lookup and state inspection;
- bulk stop and join;
- duplicate-name detection;
- optional dependency metadata.

The registry must not become a global singleton. Ownership should remain with
the consuming application.

### [x] Provide reusable retry and backoff policies

Add standalone policy objects rather than embedding retry behavior into every
worker or queue. A policy may define:

- maximum attempts;
- retryable exception types;
- fixed or exponential delay;
- jitter;
- total deadline;
- callback after exhaustion.

The caller must explicitly opt in because retries are unsafe for non-idempotent
operations.

### [x] Provide generic result and failure transport types

Consider typed `Result`, `Success` and `Failure` abstractions for APIs that
must return either a value or a controlled failure without using a universal
dictionary. These types should remain independent of QueueTool and should not
replace ordinary exceptions where exceptions are more appropriate.

### [x] Provide a thread-safe observer/event utility

Review whether the existing JskToolBox event or observer facilities can expose
a reusable, typed event sink with:

- ordered callback delivery;
- subscription removal;
- callback failure isolation;
- optional weak subscriptions;
- explicit ownership and shutdown.

QueueTool may use such a utility, but the utility should also support unrelated
components.

### [x] Provide concurrency test helpers separately

Consider a development-only test utility package for deterministic concurrency
tests. Possible helpers include:

- controlled barriers;
- wait-until predicates with diagnostic timeout messages;
- thread exception capture;
- temporary bounded queues;
- lifecycle assertions.

These helpers should not become runtime dependencies of JskToolBox consumers.

### [x] Define universal diagnostics and metrics hooks

Provide small protocols for reporting:

- component state transitions;
- queue depth or pending work;
- operation duration;
- retry attempts;
- failures and shutdown outcomes.

The library should not prescribe a metrics backend. Applications should adapt
these hooks to their own logging, metrics or tracing systems.

### [x] Review naming and placement before implementation

Before adding any of the facilities above, verify whether equivalent utilities
already exist in JskToolBox. New functionality should extend existing
abstractions rather than create competing lifecycle, cancellation, observer or
logging models.

No proposal in this section should add Disco2-specific lifecycle logic to
JskToolBox. The consuming project remains responsible for composing generic
primitives into its own application lifecycle.

## Disco2 follow-up: fleet-carrier cargo distribution

- [ ] Define a typed broadcast message for `FleetCarrierCargoData` when another
  module needs the current cargo list.
- [ ] Specify whether consumers receive an immutable snapshot or a shared
  read-only view so one consumer cannot mutate another consumer's calculation
  input.
- [ ] Keep `FleetCarrierCargoData` replacement atomic when a new CAPI snapshot
  arrives.

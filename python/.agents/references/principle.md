# Governing Principles

---

## Await First Principles

### 1. Human-Booked by Default, Agent-Executed by Grant

Humans book directly through visual booking pages. Agents — whether the in-app chatbot or an external MCP client — act only under an explicit, named, revocable grant of authority. No agent has ambient access it wasn't given.

### 2. Every Workspace Is a Team, Every Calendar Is Private

All accounts live in a workspace, even a solo user (a workspace of one). Membership in a workspace never implies calendar visibility. Collective scheduling is built on aggregated availability, not shared access to raw calendars.

### 3. No Silent State Changes — Ever

Any booking, reschedule, or cancellation — by human, chatbot, or MCP agent — must produce a delivered notification to every affected party and an immutable audit record. Acting without confirmation is acceptable. Acting without notification is not. A cancelled meeting nobody heard about is the core failure mode Await exists to prevent.

### 4. One Capability, One Backend, Many Callers

The chatbot is not privileged UI — it is an MCP client like any other, pulling from the same backend contract. Business rules, permissions, and validation live in exactly one place. No surface gets a shortcut around them.

### 5. Minimal Disclosure by Default, Full Detail by Request

Agents see free/busy by default. Full event detail (title, attendees, notes) requires a deliberate, scoped ask — never a proactive return. This is a privacy constraint and a cost constraint at once: unscoped reads waste context and tokens, not just expose data.

### 6. Identity Is the Token, Not the Caller's Claim

Attribution follows whichever access token performed the action — the browser-session model, extended to agents. Agent tokens are named, distinct from human tokens, independently revocable, and never inherit a human's full permission set by default.

### 7. Visual-First Booking, Agent-Second

The booking page and calendar UI must fully support core scheduling on their own. MCP and chatbot access accelerate the workflow; they are never required to complete one.

### 8. Progressive, Revocable Trust

Granting an agent power is a deliberate, visible act by the user, scoped to specific capabilities. Trust escalates only through explicit grants — never implicitly through repeated use.

### 9. Deterministic Scheduling Core

The same availability, rules, and constraints must produce the same booking outcome regardless of whether a human clicked a slot or an agent called an MCP tool.

### 10. Explainability of Every Booking Decision

Why a slot was available or not, why a round-robin assignee was chosen, why a booking was declined — must be answerable in plain language, to a human or to an agent asking on a human's behalf.

---

## Await Constraints

### Product and interaction constraints

- Visual-first booking is mandatory: the full scheduling flow must be completable without any agent or MCP involvement.
- The chatbot and all MCP clients share one backend contract; no divergent business logic paths between them.
- Agents may execute booking/reschedule/cancel actions directly, without human confirmation — but every such action MUST notify all affected parties and be recorded in an immutable audit log. This is non-negotiable regardless of action type.

### Workspace and visibility constraints

- Every account exists inside a workspace, including solo users.
- Calendar visibility is private by default between workspace members — no member can see another member's raw calendar or event contents.
- Collective availability (round-robin assignment, team booking pages) is computed from aggregated free/busy data only, never by exposing underlying calendars.
- Any cross-member visibility must be an explicit, scoped, revocable opt-in — never a workspace-level default.

### Identity and access constraints

- All access, human or agent, flows through OAuth-issued tokens.
- Agent tokens are distinct in kind from human tokens: separately named, independently revocable, scoped per capability (e.g. "book," "cancel," "read-availability").
- Attribution for every state change is determined by the token that performed it, not by self-reported agent identity.
- Agent tokens never inherit a human's full permission scope by default — each capability is granted explicitly.

### Disclosure and scope constraints

- Default MCP/agent read access is free/busy only.
- Full event detail requires an explicit, scoped request in the moment — not a standing default.
- Disclosure scopes are configurable per connection (OAuth-scope-like) and must be inspectable by the user at any time.
- Over-broad or unscoped reads are treated as a resource-cost problem as much as a privacy problem.

### Notification and auditability constraints

- Every booking, reschedule, or cancellation generates a delivered notification to all affected humans, regardless of which actor triggered it.
- Notification delivery should degrade gracefully (retries, fallback channels) rather than fail silently — the goal is that "nobody was told" becomes structurally difficult, not just discouraged.
- Audit records are immutable, timestamped, and attributable to the acting token.
- "Loud" does not mean "one notification per event, unconditionally." Notifications batch into a digest under two conditions:
  - **Time-window batching (general rule):** multiple state changes affecting the same recipient within a short window collapse into one digest notification rather than firing individually.
  - **Bulk-action batching (special case):** a single actor action that produces many downstream changes (e.g. an outage-triggered mass cancellation) is treated as one event for notification purposes, with the affected list enumerated inside a single digest, not one message per change.
  - Batching changes delivery shape, never delivery guarantee or audit granularity — every individual change is still logged separately even when notified as a group.

### Scheduling and availability constraints

- Availability rules — working hours, buffers, booking limits, round-robin weighting — are evaluated identically regardless of entry point (UI, chatbot, MCP).
- Conflicting bookings must fail closed. Double-booking races are prevented with lock/claim semantics, not resolved after the fact.
- A slot held pending payment confirmation is a provisional lock with a bounded lifetime (TTL), not an indefinite hold. If payment doesn't confirm within that window, the lock auto-expires and the slot releases back to availability — this expiry is itself a state change and inherits the full notification + audit requirement like any other cancellation, even though no human explicitly triggered it.
- TTL has one system-wide default and one workspace-level override — nothing more granular. A workspace may set its own TTL once; that value applies automatically and sticks to every future payment-pending hold in that workspace until explicitly changed again. No per-event-type, per-member, or per-booking TTL overrides — that complexity is deliberately excluded to keep the lock behavior predictable and legible.
- TTL is captured as immutable metadata on the hold at the moment it's created, not a live reference to the workspace setting. A workspace changing its TTL only affects holds created after the change; in-flight holds keep the value they were written with. This is what makes the workspace override "sticky" — it's frozen per-transaction, not recomputed.

### Automation and integration constraints

- Await's integration surface is an explicit, evolving list, not an open-ended one: calendar sync, conferencing, payments, automation/API (webhooks + workflows), CRM, and analytics. Additions or removals change this list deliberately — they don't get silently absorbed as "just another integration."
- Each category is classified **core** or **optional**. Calendar sync and conferencing are core: scheduling must degrade gracefully, never break, if any optional integration (payments, CRM, analytics, custom webhooks) is absent or misconfigured.
- Write authority is scoped per integration type, not granted blanket:
  - **Calendar sync** — bidirectional but gated: external writes flow through the same validation core as any other write (UI, chatbot, MCP).
  - **Conferencing** — effectively write-once: a link is generated as an attached artifact of a booking, not a separate writer of scheduling state.
  - **Payments** — fully optional: core scheduling never requires a connected payment gateway, and a booking flow with none configured must work exactly the same as one with a gateway attached. Users bring their own gateway (Stripe, PayPal, Flutterwave, or manual invoicing) — Await orchestrates against whichever is connected, it doesn't own settlement. Await confirms or blocks a booking against gateway-reported payment status; it never originates a charge independent of the gateway. On cancellation of a paid booking, refund execution is delegated to that gateway's own refund flow — Await's job is to surface the correct next action and record the outcome, not to implement universal refund logic across every gateway. A payment-related cancellation still fires the mandatory notification, and that notification must state refund status/next step explicitly so the payer isn't left guessing.
  - **CRM and analytics** — read-only mirrors: they consume Await's state and never write scheduling changes back.
  - **Automation/webhooks** — outbound (Await notifying an external system) is unrestricted within notification rules; inbound (an external trigger initiating a booking/reschedule/cancel) is gated identically to an MCP agent action: same OAuth-scoped token, same audit trail, same mandatory notification.
- Workflow automations (reminders, follow-ups, forms) inherit the same notification and audit requirements as direct bookings — an automated reminder is still a state-relevant event.

### Admin and safety constraints

- Workspace admins can view all agent grants issued within their workspace and revoke any of them, including ones they didn't personally issue.
- Higher-stakes agent actions (e.g. cancelling a meeting with many attendees) may carry stricter defaults, such as a mandatory reason-for-cancellation, without requiring pre-confirmation — friction is added at the notification/reasoning layer, not the authorization layer.

---

## Decision Order

When trade-offs conflict, Await decisions are made in this strict order:

1. **Protect calendar privacy and scheduling correctness first.**
   - No cross-member visibility leaks. No double-booked slots. No corrupted scheduling state.

2. **Protect notification integrity second.**
   - Every affected human must be informed of every change that touches them. Silence is a defect on par with a wrong booking.

3. **Protect identity and authorization boundaries third.**
   - Every action must be attributable to a real, scoped, revocable token. Fail closed on ambiguous authority.

4. **Protect visual-first task completion fourth.**
   - Humans must always be able to complete scheduling without agent involvement.

5. **Protect agent directness and usefulness fifth.**
   - Agents act without confirmation as long as 1–4 hold. Don't add friction beyond what correctness, notification, and identity already require.

6. **Optimize disclosure minimalism and cost sixth.**
   - Default to least data exposed and least context/token spent; escalate disclosure deliberately, not by default.

7. **Optimize performance, elegance, and developer convenience last.**
   - Internal neatness matters, but never above the guarantees above.

Tie-breaker rule: when two options appear equivalent, choose the option that reduces irreversible risk and increases inspectability of system behavior.

---

## Mathematical Rules

### 1. Deduplication (Set Theory)

Never store or process the same piece of data twice. If something already exists, reference it — don't copy it. Duplicates waste memory and processing time.

### 2. Lazy Evaluation (Deferred Computation)

Don't calculate something until you actually need the result. Doing work upfront that might never be used is pure waste.

### 3. Memoization (Caching Known Results)

If you've already solved a problem once, remember the answer. Never solve the same problem twice — look it up instead.

### 4. Divide and Conquer

Break large problems into smaller independent pieces and solve each piece separately. Smaller problems are faster to solve and easier to parallelize.

### 5. Amortization (Spreading Cost)

Spread expensive operations over time instead of doing them all at once. A little cost paid regularly is better than one massive cost paid suddenly.

### 6. Approximation (Good Enough is Often Perfect)

You don't always need the exact answer. A result that is 99% accurate but 10x faster is often the better engineering choice.

### 7. Compression (Information Density)

Represent the same information using fewer bits. Less data to move means faster transmission and lower memory usage.

### 8. Elimination of Redundancy

Any step in a process that doesn't change the output should be removed. Every unnecessary instruction is time stolen from the user.

### 9. Indexing (Pre-organized Lookup)

Organize your data in advance so that finding things later is instant. Searching through everything every time is exponentially expensive.

### 10. Locality of Reference

Keep data that is used together stored together. Accessing nearby memory is dramatically faster than jumping around randomly.

### 11. Asymptotic Complexity (Big-O Thinking)

The way your algorithm scales matters more than how fast it runs today. An algorithm that gets exponentially slower as data grows will eventually destroy performance no matter how fast the hardware is.

### 12. Logarithmic Reduction

Instead of checking every item one by one, structure your search so that each step cuts the remaining work in half. Doubling your data should add only one extra step, not double the work.

### 13. Sparse Representation

If most of your data is empty or zero, don't store the empty parts. Only store what actually has a value and reconstruct the rest on demand.

### 14. Probability and Sampling

You often don't need to analyze all the data — a well-chosen sample gives you the same answer. Bloom filters, HyperLogLog, and probabilistic counters are built on this idea.

### 15. Modular Arithmetic (Hashing)

Map large, complex keys to small fixed-size buckets using a formula. This turns expensive searches into instant direct lookups.

### 16. Graph Shortest Path

When navigating dependencies, execution order, or network hops, always find the minimum-cost route. Traversing unnecessary nodes wastes time.

### 17. Matrix Sparsity

When representing relationships between many things, most pairs have no relationship. Store only the connections that exist, not all the ones that don't.

### 18. Fixed-Point Convergence

Instead of recalculating something from scratch every time, start from the last known result and iterate toward the answer. Convergence is almost always faster than starting over.

### 19. Normalization

Store each fact in exactly one place. If a piece of data lives in five places and one changes, you now have four lies in your system. One source of truth always wins.

### 20. Order of Operations

The sequence in which you perform steps drastically affects performance. Filter before sorting, sort before joining, and join before aggregating — always reduce the dataset as early as possible.

### 21. Symmetry Breaking

When two paths are equivalent, pick one rule and always follow it. Indecision and branching at runtime wastes cycles. Conventions eliminate choices.

### 22. Dimensional Reduction

If you can solve a problem in fewer dimensions without losing meaningful information, do it. Strip every axis of complexity that doesn't affect the answer.

### 23. Monotonic Functions

Design systems where things only move in one direction — version numbers only go up, logs only append, states only forward. Reversibility is expensive.

### 24. Idempotency

Performing the same operation twice should produce the same result as doing it once. This makes retries safe, caching trivial, and systems predictable.

### 25. Invariant Preservation

Define rules that must always be true and enforce them at the boundary, not scattered throughout the code. Checking invariants deep inside logic multiplies cost.

---

## Physics-Inspired Rules

### 26. Conservation of Energy (Do Less Work)

Every operation costs energy — CPU cycles, memory reads, network bytes. Treat computation like a limited resource and spend it wisely.

### 27. Least Action Principle

Nature always takes the path requiring the least effort. Your code should too — always find the shortest logical path to the result.

### 28. Entropy (Disorder Costs)

Disorganized systems degrade over time and become expensive to operate. Structured, clean data and code stays fast longer.

### 29. Parallelism (Force Multiplication)

Just as physical forces can act simultaneously, independent tasks should run at the same time, not one after another.

### 30. Pipeline Principle (Assembly Line)

While one task is being processed, the next one should already be loading. Never let a worker sit idle waiting for the previous step to finish.

### 31. Resonance / Batching

Group similar operations together and execute them at the same time. Context-switching between different types of work is expensive — batch work by type.

### 32. Thermal Throttling (Avoid Overload)

A system pushed past its limits slows everything down to protect itself. Design so that peak load never saturates the system — leave headroom.

### 33. Signal-to-Noise Ratio

Only transmit and process what is meaningful. Every byte of irrelevant data you send or store dilutes performance and wastes capacity.

### 34. Impedance Matching (Eliminate Bottlenecks)

A system is only as fast as its slowest part. Find the constraint — the narrowest pipe — and widen it before optimizing anything else.

### 35. Gravity (Pull, Don't Push)

Bring computation close to the data, not the other way around. Moving large data across a network is expensive — move the logic instead.

### 36. Newton's First Law (Inertia)

A system at rest tends to stay at rest. Don't wake up processes, threads, or services unless there is actual work to do. Idle spinning wastes everything.

### 37. Newton's Third Law (Every Action Has a Reaction)

Every network call, every lock, every write has a cost that comes back to you. Design with the assumption that every action will have a measurable counter-effect.

### 38. Pressure Equalization

Work should flow toward where there is capacity, not pile up behind a single point. Load balancing is just pressure seeking equilibrium.

### 39. Capacitance (Buffering)

Absorb sudden bursts by storing them temporarily instead of processing them instantly. Queues and buffers are the electrical capacitors of software.

### 40. Resistance (Latency Is Friction)

Every layer you add — a proxy, a wrapper, a middleware — adds resistance. Each one slows the signal down. Only add layers that earn their cost.

### 41. Superposition (Concurrent Non-Interference)

Independent operations should be able to run simultaneously without affecting each other. Shared mutable state is what prevents superposition and destroys concurrency.

### 42. Wave Interference (Avoiding Thundering Herd)

When many things are synchronized to wake up at the same moment, they collide and destroy performance. Introduce random jitter to desynchronize them.

### 43. Diffusion (Data Locality Over Time)

Frequently accessed data naturally migrates toward faster storage layers — CPU cache, RAM, SSD. Design your access patterns to work with this, not against it.

### 44. Half-Life (Data Expiry)

Not all data stays relevant forever. Stale data that is never evicted wastes space and eventually serves wrong answers. Everything cached should have a decay rule.

### 45. Phase Transitions (Know Your Thresholds)

Systems don't degrade gradually — they collapse suddenly at a threshold, just like water turning to ice. Know your limits before you hit them, not after.

### 46. Bernoulli's Principle (Fast Paths Stay Open)

The more you narrow a pipeline for critical fast paths, the more pressure builds. Keep your hot paths wide, clean, and unobstructed by secondary logic.

### 47. Refraction (Context Switching)

When a signal crosses boundaries — threads, processes, machines — it bends and slows. Minimize the number of context switches your hot path crosses.

### 48. Quantum Tunneling (Zero-Copy)

The fastest way to move data is to not move it at all. Pass a pointer, a reference, a handle. Let the reader come to the data instead of shipping the data to the reader.

### 49. Doppler Effect (Backpressure)

If a consumer is slower than a producer, the gap grows. The system must signal the producer to slow down before the buffer overflows. Backpressure is how fast systems stay stable.

### 50. Second Law of Thermodynamics (Complexity Only Grows)

Left unattended, systems become more complex, slower, and more disordered over time. Performance must be actively maintained — it does not preserve itself.

---

## Systems & Architecture Rules

### 51. Separation of Concerns

Fast paths and slow paths should never share the same code, thread, or process. Mixing them forces the fast path to inherit the cost of the slow one.

### 52. Fail Fast

Detect and reject bad input at the earliest possible moment. The deeper an error travels into a system before being caught, the more work gets thrown away.

### 53. Precomputation

Anything that can be calculated at build time or startup should never be calculated at runtime. Move work left in time whenever possible.

### 54. Pull Over Push

Let consumers request data when they are ready rather than having producers force it on them. Push overwhelms slow consumers; pull naturally regulates flow.

### 55. Immutability

Data that cannot change can be safely shared, cached, and parallelized without locks. Mutability is the root cause of most concurrency overhead.

### 56. Statelessness

A component that holds no state can be replicated infinitely and horizontally. State is what makes scaling hard. Eliminate it where you can, isolate it where you can't.

### 57. Event-Driven Over Polling

Never check whether something has happened — wait to be told. Polling burns CPU continuously; events wake the system only when there is real work.

### 58. Tiered Storage

Not all data deserves the same speed of storage. Put hot data in fast memory, warm data on fast disk, cold data in cheap storage. Paying for speed you don't need is waste.

### 59. Bulkhead Pattern

Isolate failures so they cannot cascade. A slow or broken subsystem should never be able to drag down unrelated parts of the system.

### 60. Mechanical Sympathy

Understand the hardware your software runs on. Code written with awareness of CPU cache lines, branch predictors, and memory buses outperforms code that ignores them, even if both are logically identical.

---

## The Unified Philosophy

Performance is not a feature you add — it is a property you preserve.
Every decision you make either spends or saves compute, memory, and time.
The rules above are simply ways of seeing where that spending is happening so you can stop paying for things you don't need.

The Master Rule: Everything is a trade-off between time, space, and complexity.
Every optimization rule above trades one of these for another.
Understanding which resource is your actual bottleneck tells you which rules to apply first.

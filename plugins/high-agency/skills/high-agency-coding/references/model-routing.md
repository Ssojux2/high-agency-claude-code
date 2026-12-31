# Model routing — Claude Code

Read this when a task may be better served by another model or agent than the current main thread. It lists what this harness offers. Whether to use any of it is your judgment.

## Goal

Spend each subtask on the cheapest model that can do it reliably, and put the strongest reasoning where one decision changes everything after it. The main thread stays the integrator and owns the result. Delegation has a cost (handoff, duplicated context, a second thing to verify), so it has to buy something: lower cost, a stronger view of the bottleneck, or real parallelism.

## Models this harness offers

Roles are bound to family aliases, so they follow new releases without edits to the plugin.

| Alias | Resolves to (Anthropic API, reviewed 2026-12-31) | Good at |
|---|---|---|
| `haiku` | Haiku 5.5 | fast, cheap, deterministic read-heavy work |
| `sonnet` | Sonnet 5.6 | well-scoped implementation |
| `opus` | Opus 5.6 | complex multi-step reasoning; the usual main model |
| `fable` | Fable 5.2 | the hardest, longest-horizon problems |

All four accept effort `low`, `medium`, `high`, `xhigh`, and `max`. Opus 5.6 and Sonnet 5.6 need Claude Code v2.1.354 or later; Fable 5.2 needs v2.1.321 or later.

The table is a snapshot, not a catalog. Other providers can map an alias to an earlier release, admins can pin or restrict models, and a newer release may exist by the time you read this. Trust what the running client reports over this table and over anything remembered from training.

## Roles

| Role | Alias / effort | Tools | Use it for |
|---|---|---|---|
| `high-agency-scout` | `haiku` / low | read-only | mapping an unfamiliar surface without filling the main context |
| `high-agency-verifier` | `haiku` / low | read + shell | running named checks and reporting exactly what happened |
| `high-agency-builder` | `sonnet` / medium | read + write + shell | an isolated work package, written as `high-agency-unit` units |
| `high-agency-planner` | `opus` / high | read-only | one hard architecture or root-cause decision |
| `high-agency-advisor` | `fable` / medium | none | strategy across a large codebase or a long horizon, from a packet you prepare |
| `high-agency-deep-critic` | `fable` / xhigh | none | a rare last look at a security-critical or high-impact surface |

The Fable roles carry no tools on purpose: gather the evidence first and hand over a compact packet, so frontier reasoning goes to the bottleneck rather than to exploration. Bundled roles cannot spawn agents of their own.

## Routes

The preflight's `Route` names the task's main bottleneck. `Model` names the role that answers it.

| Route | Bottleneck | Role |
|---|---|---|
| `DIRECT` | none; the main thread is the right worker | current main model |
| `CHEAP DELEGATE` | broad read-only mapping, deterministic search, command and test reporting | scout or verifier |
| `BUILDER` | an isolated package where delegation saves context or runs in parallel | builder |
| `STRONG REASONING` | ambiguous architecture, a high-impact boundary, a root cause that decides the implementation | planner |
| `FRONTIER ESCALATION` | codebase-wide or long-horizon strategy, or reasoning that stronger attempts did not resolve | advisor; deep-critic for the rare capability-critical case |

A non-DIRECT route is a decision to dispatch, so dispatch before doing that thinking yourself. If later evidence changes what is needed, say so and act on it; the first preflight stays as written.

## Unit tiers

`high-agency-unit` grades a unit T1–T4. When a unit is delegated or escalated, the tier picks the writer.

| Tier | Writer | Model / effort |
|---|---|---|
| T1 mechanical | main thread; bulk edits → `high-agency-builder` | Sonnet / low |
| T2 standard | main thread or `high-agency-builder` | Sonnet / medium (the role default) |
| T3 hard | `high-agency-builder` with `model: "opus"` | Opus / high |
| T4 frontier | `high-agency-advisor` sketches types, signatures, invariants, and unit order; the units are then written at T2/T3 | Fable / medium |

One T3 fact makes the whole unit T3; split a unit that mixes a hard core with mechanical bulk. A unit that fails at its tier moves up one, and one question goes to one tier at a time. Fable advises here and does not write the code.

## A good handoff

A delegate starts cold. Give it the smallest packet that still lets it be right: the goal and the criteria it owns, the evidence it needs (facts kept apart from assumptions), its write boundary and limits, what to send back, and when to stop and return instead of exploring. For the builder, include the Impact line and the installed path of `high-agency-unit/SKILL.md`; it returns the unit report.

Keep fan-out shallow. Two concurrent delegates is the normal ceiling, three only for three independent workstreams with non-overlapping writes, and never two writers in the same files.

## What the runtime decides

- The Agent tool's per-invocation `model` takes a family alias only (`haiku`, `sonnet`, `opus`, `fable`). It outranks the role's frontmatter, which outranks `CLAUDE_CODE_SUBAGENT_MODEL`, which outranks the main conversation's model. Inspect the live input schema instead of assuming this one.
- `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` makes the runtime ignore both the per-invocation model and the frontmatter. Report the forced route; do not describe a dispatch that did not happen.
- User and admin pins (`ANTHROPIC_DEFAULT_HAIKU_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL`, `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_FABLE_MODEL`) and `availableModels` restrictions are intentional. Report a conflict with the latest release; never unset or rewrite them.
- Use only effort levels the resolved model supports. A role whose effort cannot be served is a reason to pick another role or stay on the main model, not to edit the installed plugin.

Routing needs no API key, SDK install, paid model probe, nested Claude session, or settings rewrite, and a discovered version is never written back into the plugin.

## When a model is unavailable

Do not block the task on a preferred model. Fall back once along the chain, then continue on the current main model and say so.

- scout / verifier: Haiku → Sonnet → current main model
- builder: Sonnet → current main model
- planner: Opus → Fable → current main model
- advisor: Fable → Opus → current main model
- deep-critic: Fable xhigh → Opus high → current main model

## Evidence

A requested model, the model the host resolved, and the model that actually served the work are three different facts. `hooks/routing_observer.py` records what the host exposes for native `Agent`/`Task` calls (`requested`, `resolvedModel`, `modelsUsed`); read it with `--report --session-id <current-session-id>`. Fields the host does not expose stay UNVERIFIED, and an async launch does not prove completion. `high-agency-doctor` reports the same evidence read-only.

## Sources

Contracts reviewed 2026-12-31. Documentation is not proof of what a given account can access:

- https://code.claude.com/docs/en/model-config
- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/hooks

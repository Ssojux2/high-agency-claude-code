# high-agency

Version: **0.18.0**

Version 0.18.0 rewrites the skills and role prompts as goal statements: they say what a finished task, unit, or pass looks like and leave the method to the model. The routing reference names the models the aliases resolve to today (Haiku 5.5, Sonnet 5.6, Opus 5.6, Fable 5.2). Hooks, the preflight format, the roles, and the T1–T4 unit tiers are unchanged.

Earlier releases: 0.17.0 unit difficulty tiers; 0.16.0 feature branch and pull request; 0.15.0 direction and unit layers ([attribution](skills/high-agency-unit/references/unit-craft.md)); 0.14.0 rerun denial in the verification hook; 0.13.0 assumptions and proportional change ([attribution](skills/high-agency-coding/references/coding-principles.md)); 0.12.1 non-error Stop feedback.

## Install

```text
/plugin install high-agency --marketplace Ssojux2/high-agency-claude-code
```

This one-step form needs Claude Code 2.1.275 or later. On older clients, run `/plugin marketplace add Ssojux2/high-agency-claude-code` and then `/plugin install high-agency@high-agency`.

## Prerequisites

Claude Code **2.1.163+** is required for non-error Stop feedback; CI tests 2.1.358. Opus 5.6 and Sonnet 5.6 need 2.1.354+, and Fable 5.2 needs 2.1.321+. Clients older than 2.1.139 do not support the native hook `args` field.

**Python 3.10+ must be available as `python` on the PATH inherited by Claude Code on native Windows, Linux, and macOS.** Hooks use native `command: "python"` with an `args` array on every platform. An installation exposed only as `python3`, or a shell-only alias, does not satisfy that launcher.

An activated virtual environment is acceptable if Claude Code inherits its PATH. The plugin does not install Python, create global aliases, or edit global PATH/configuration. CI runs native Windows, Linux, and macOS regression suites, configuration checks and real Claude hook execution against a deterministic loopback model fixture. Authenticated task execution remains a separate acceptance check.

Since 0.12.1 the plugin sends normal Stop continuation through `additionalContext`, avoiding the former “Stop hook blocking error” label. It also fixes a hook timeout on whitespace-heavy transcripts. Run `python scripts/diagnose_hooks.py` from this directory to check the exact launcher and client version using isolated temporary state. An existing `python3` or `py -3` can start the diagnostic when `python` is missing; the report still flags that launcher mismatch.

## Contents

Lightweight Claude Code plugin containing:

- `high-agency-coding`: direction — what done looks like, the judgment that belongs to the model, and the commitments the guard reads.
- `high-agency-unit`: what a finished unit of code is, its difficulty tier, and the unit report.
- `bounded-autonomy`: opt-in bounded continuation via the bundled Stop hook.
- `high-agency-doctor`: read-only configuration and routing diagnostics.
- bounded native scout, builder, verifier, planner, advisor, and deep-critic roles.
- `hooks/routing_observer.py`: read-only reporting of routing evidence.

## Routing and evidence

The current main model stays the integrator. Native subtask delegation is optional skill guidance; plugin code does not force dispatch or launch agents. Inspect the selected Haiku/Sonnet/Opus/Fable family in the active host's current catalog and use only supported effort controls. An exact model ID is valid only when the exposed native input schema accepts it; an alias-only schema requires a supported family alias. Versionless role aliases are compatibility defaults and do not guarantee freshness or served identity. Preserve explicit user/admin pins and record supported fallbacks.

Catalog query success, freshness, account entitlement/availability, native dispatch, and served-model evidence are separate checks. An alias, allowlist, or successful catalog parse does not establish all of them.

From this plugin directory, run `python hooks/routing_observer.py --report --session-id "<current-session-id>"` on native Windows, Linux, or macOS, using the current session ID supplied by the host. `--report` alone returns capabilities and **UNVERIFIED** observations; it never chooses a current/latest session automatically. Add `--agent-id "<current-agent-id>"` for child scope. A missing session/state record stays **UNVERIFIED** rather than selecting another session.

The scoped report separates observer capability and requested-model, resolved-model, and `modelsUsed` statuses. `PostToolUse` observations for `Agent|Task` can capture the requested model and explicit host model metadata when exposed. A role name, alias, forced-model setting, or response text does not prove served identity; absent explicit host metadata, it remains **UNVERIFIED**.

State is kept per session under the plugin state directory, without copying prompts, tool output, or credentials. Diagnostics do not run paid probes automatically, install SDKs, or start nested Claude sessions.

The 0.12.1 checks exercise actual Claude hook event delivery and bounded continuation using deterministic local model responses on Windows, Linux, and macOS CI. Authenticated end-to-end evaluation is still needed; token, latency, and cost savings are not established by this patch.

See the [repository README](../../README.md), [routing scenarios](../../evals/routing-scenarios.md), and [runtime validation](../../docs/runtime-validation.md) for installation, usage, and evaluation evidence.

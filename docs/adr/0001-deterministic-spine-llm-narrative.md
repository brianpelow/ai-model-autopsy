# 0001. Deterministic spine, LLM narrative

**Status:** Accepted

## Context

This is an agentic tool: it uses a language model to investigate incidents. The obvious way to build it is to hand the whole incident to the model and ask for a post-mortem, failure classes and all.

That would make every conclusion only as reliable as a free model on a given day. The failure classes would shift between runs. The tool would assert findings that no rule backs, which is exactly the anti-pattern the surrounding governance portfolio argues against: an audit artifact that changes between runs is not evidence.

## Decision

The structural analysis -- failure classes, applicable controls, replay verdict -- is derived deterministically from the incident's established facts. The same incident always produces the same analysis. The language model receives that completed analysis and writes narrative about it: prose, framing, recommendations. It is instructed not to contradict or extend the findings, and structurally it cannot change them, because the findings are computed before it runs and are not fed back from its output.

## Consequences

**Gained:** The conclusions are stable and verifiable independent of the model. The tool produces a complete, correct structural report with no model at all. The narrative adds readability and executive framing without becoming the source of truth.

**Accepted:** The model cannot surface a failure class the deterministic rules do not encode. New failure patterns require new rules, not a cleverer prompt. That is the correct trade: a governance tool should be extended by adding inspectable rules, not by hoping the model notices more.

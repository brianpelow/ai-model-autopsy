# 0002. Designed for free-model instability

**Status:** Accepted

## Context

This tool runs on free inference. Free models have two properties that would break a naive implementation: they rate-limit aggressively, and they lose free status without warning -- a model that worked last week returns an error this week.

A tool that hard-codes one free model is broken the day that model changes.

## Decision

The LLM layer takes an ordered chain of models and tries them in turn. A rate limit or provider error on one model moves to the next. If every model in the chain fails, the layer returns nothing, and the orchestrator produces a complete deterministic report marked as having no narrative.

The narrative is treated as an optional enhancement at every layer, never a required output.

## Consequences

**Gained:** The tool survives the instability of its own dependency. A model disappearing degrades the output from "analysis plus narrative" to "analysis," which is still a complete post-mortem. The `degraded` flag records honestly when a fallback or a full failure occurred.

**Accepted:** The narrative model is not guaranteed, so the deterministic analysis has to carry the report on its own. That constraint is why the analysis was built to be a complete, readable post-mortem before the model was ever added -- which is the right dependency direction anyway.

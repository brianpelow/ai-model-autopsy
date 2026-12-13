# ai-model-autopsy

> An agentic post-mortem investigator for AI failures. It reads a documented AI incident, derives which governance controls would have caught it, and writes an executive post-mortem -- with a deterministic structural spine that stands even when the language model behind it is mediocre, rate-limited, or gone.

![CI](https://github.com/brianpelow/ai-model-autopsy/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-green.svg)

## What it does

Give it an AI incident -- a credit model that drifted into disparate impact, an assistant that fabricated legal citations, a pricing agent that ran away, a model swapped in production with no record -- and it produces a governance post-mortem: which failure classes apply, which controls would have helped, whether the decision could have been replayed, and a written investigator narrative.

It ships with five synthetic incident cases (illustrative composites reconstructed from public failure patterns, not accounts of any specific organization) so it runs out of the box.

## The design that matters

The structural analysis is deterministic. Given an incident's established facts, the failure classes, applicable controls, and replay verdict are derived from rules -- the same incident always produces the same analysis. **A language model then writes narrative about that analysis. It never creates, removes, or reweights a finding.**

This split is the whole point, and it shows up in two ways:

1. **Free models are unreliable.** They rate-limit and they lose free status without warning. So the LLM layer has a fallback chain, and if every model fails, the tool degrades to a complete deterministic report rather than crashing. The narrative is an enhancement, not a dependency.

2. **A tool that investigates unreplayable failures should itself be replayable.** Every run emits a decision record: the incident signals, the deterministic analysis, which model wrote the narrative, and whether the run degraded, sealed with a content hash.

## Run it

```bash
uv sync
uv run autopsy list
uv run autopsy run biased-lending --no-llm      # deterministic only
```

For the investigator narrative, set a free OpenRouter key and run without --no-llm:

```bash
export OPENROUTER_API_KEY=sk-or-...
uv run autopsy run silent-model-swap
```

The key is read from the environment and never stored. If it is absent, the tool prints the deterministic analysis and says so.

```bash
uv run autopsy run biased-lending --json        # the decision record
uv run autopsy run biased-lending --out report.md
```

## The failure taxonomy

The governance failure classes are shared with the rest of the portfolio, so an autopsy speaks the same language as the tools that enforce and test these controls: inadequate testing, no human oversight, absent audit trail, unregistered model, unmonitored drift, missing change record, unauthorized deployment, disabled control.

Three agentic classes map to the OWASP Top 10 for Agentic Applications (2026): goal hijack (ASI01), tool misuse (ASI02), and identity and privilege abuse (ASI03). The hijacked-payables-agent case shows why they matter together. Every step was logged and the model was recorded, so the autopsy rates it replayable. It still fails, because replay reconstructs what the agent did and cannot establish who authorized it.

Each run's decision record names the model the provider actually resolved, alongside the alias requested. The default route is OpenRouter's free router, which picks a model per request, so recording only the alias would make the record unreplayable.

## The model fallback chain

Free, tool-capable models as of build time, tried in order. Because free status changes without notice, the chain exists precisely so that one model disappearing is survivable rather than fatal:

1. `qwen/qwen3-coder:free`
2. `meta-llama/llama-3.3-70b-instruct:free`
3. `openrouter/free` (random free model router)

Update the chain as availability shifts. The point is not which models -- it is that no single model is load-bearing.

## Related work

| Repo | Relationship |
|------|-------------|
| [ai-governance-framework](https://github.com/brianpelow/ai-governance-framework) | Defines the replay imperative this tool applies to real failures |
| [mcp-governance-gateway](https://github.com/brianpelow/mcp-governance-gateway) | Enforces the controls this tool finds were missing |
| [compliance-chaos-engineer](https://github.com/brianpelow/compliance-chaos-engineer) | Tests whether those controls actually fire |

The framework asserts the controls, the gateway enforces them, the chaos engine tests them, and this tool shows what happens when they are absent. Same taxonomy across all four.

## Design decisions

- [0001](./docs/adr/0001-deterministic-spine-llm-narrative.md) -- The structural analysis is deterministic; the LLM writes only narrative
- [0002](./docs/adr/0002-designed-for-free-model-instability.md) -- The architecture assumes the model layer is unreliable

## License

Apache 2.0

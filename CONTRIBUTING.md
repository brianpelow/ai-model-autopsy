# Contributing

## Setup

```bash
uv sync --all-extras
uv run pytest
uv run ruff check src tests
```

## The two rules that define this tool

1. **The analyzer stays deterministic.** Failure classes, controls, and the replay verdict are derived from rules. No language model participates in producing a finding. If you add a failure class, add it as an inspectable rule with a test, not as a prompt instruction.

2. **The narrative stays optional.** Every code path must produce a complete deterministic report when no model is available. Tests must not require network access; inject a fake HTTP client as the existing tests do.

## Adding an incident case

Cases are illustrative composites reconstructed from public patterns. Do not add an account of a specific organization's systems or reproduce a proprietary incident report. Add the case to `src/autopsy/cases/__init__.py` with its established signals.

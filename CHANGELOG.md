# Changelog

## 2026-12-30

### Fixed
- The replay verdict said evidence was not recorded when it was only unknown. It now says which.

### Changed
- Withdrawn model names removed from the README.

### Security
- GitHub Actions are pinned to commit hashes, and workflows run with read-only tokens unless a job needs more.
- The dependency lock file is committed, checked in CI and refreshed.

## [0.2.0] - 2026-12-13

### Added
- Agentic failure classes `goal_hijack`, `tool_misuse` and `identity_privilege_abuse`, mapped to OWASP Agentic ASI01, ASI02 and ASI03. Findings carry the reference in JSON and Markdown output.
- Incident signals `agent_authority_verified`, `acted_on_tool_output_instruction` and `tool_use_within_granted_scope`. Unknown stays unknown and produces no finding.
- Synthetic case `hijacked-payables-agent`: replayable, and still unauthorized.

### Changed
- The decision record names the model the provider resolved, plus the alias requested.
- The default model chain is `openrouter/free` alone. The two named free models in the old chain were withdrawn.

## [0.1.0] - 2026-07-25

### Added
- Deterministic governance analyzer: failure classes, applicable controls, replay verdict
- Four synthetic incident cases (illustrative composites from public failure patterns)
- Agentic narrative via free OpenRouter models with an ordered fallback chain
- Graceful degradation to deterministic-only when no model is available
- Per-run decision record with content hash
- `autopsy` CLI: list, run, --no-llm, --json, --out
- 22 tests, all offline (LLM calls mocked)

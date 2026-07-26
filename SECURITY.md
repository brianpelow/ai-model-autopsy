# Security Policy

## Reporting

Open a [security advisory](https://github.com/brianpelow/ai-model-autopsy/security/advisories/new) rather than a public issue.

## Keys

The OpenRouter API key is read from the OPENROUTER_API_KEY environment variable and is never written to disk, logged, or committed. The decision log records which model produced a narrative, never any credential.

## Scope

The tool makes outbound calls only to the OpenRouter inference API, and only when a key is present and narrative is requested. With --no-llm or no key, it makes no network calls at all. Incident cases are synthetic composites, not real organizational data.

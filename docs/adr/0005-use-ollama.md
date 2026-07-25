# ADR 0005 - Use Ollama for Local AI Inference

## Status

Proposed

## Context

The project currently uses cloud-based AI providers (Google Gemini and OpenAI-compatible API) for refund assessment and validation analysis. A local AI inference solution would eliminate dependency on external API availability, reduce latency, and avoid API key requirements for demo scenarios.

## Decision

This decision is **proposed for future evaluation**. Ollama is not currently implemented.

The current AI stack uses:
- **Google Gemini** (`google-genai` library) — primary refund assessment
- **OpenAI-compatible API** (`openai` library) — validation summaries
- **Mock fallback** — deterministic logic when API keys are absent

Ollama would be evaluated as a replacement or complement to provide:
- Local LLM inference without API keys
- Consistent availability for demos
- Data privacy — no data sent to external providers

## Alternatives Considered

- **Cloud AI (current):** Simple to integrate, access to powerful models, but requires API keys and internet connectivity. Dependency on external service availability.
- **Mock fallback (current):** Reliable but limited to deterministic responses. No actual AI reasoning.
- **Hugging Face Transformers:** More flexible but higher integration complexity and resource requirements.

## Consequences

- Local inference removes external API dependency
- Requires GPU or sufficient CPU resources for acceptable performance
- Model quality may not match cloud providers (Gemini, GPT-4o-mini)
- Additional deployment complexity (Ollama server setup, model management)
- Two-tier architecture may be optimal: Ollama for fallback, cloud AI for primary when available

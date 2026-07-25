# ADR 0004 - Use RAG (Retrieval-Augmented Generation)

## Status

Proposed

## Context

As the project evolves, the AI assessment of refund eligibility could benefit from retrieving relevant policy documents, fare rules, and historical case outcomes to ground AI-generated summaries in authoritative sources rather than relying solely on model training data.

## Decision

This decision is **proposed for future evaluation**. RAG is not currently implemented.

When implemented, RAG would:
- Index airline refund policies, fare rules, and regulatory documents
- Retrieve relevant policy sections based on case context
- Augment AI prompts with retrieved context for grounded assessment
- Reduce hallucination risk in AI-generated summaries

## Alternatives Considered

- **Direct prompt engineering** (current approach): Simpler, faster to implement, but limited to static policy text included in prompts. Prompt size constrained by model context window.
- **Fine-tuned model:** Would require labeled training data and ongoing model maintenance. Higher complexity.
- **Rule-based only:** Deterministic but cannot handle nuanced or ambiguous policy scenarios.

## Consequences

- Improved accuracy and grounding of AI assessments
- Increased architectural complexity (embedding pipeline, vector store, retrieval service)
- Additional dependency on vector database (ChromaDB / FAISS / pgvector)
- Need for document ingestion and chunking strategy
- No immediate implementation required — current approach sufficient for hackathon scope

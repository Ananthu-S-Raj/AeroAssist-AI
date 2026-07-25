# ADR 0002 - Frontend Framework

## Status

**Superseded**

The original decision to use React was accepted during the architecture planning phase. However, during implementation the team chose to use Vanilla JavaScript (ES6+ modules) with HTML5 and CSS3 to reduce complexity, eliminate build tooling overhead, and maintain focus on the hackathon delivery timeline.

**Replaced by:** ADR-0002a (informal) — Use Vanilla JavaScript (ES6+)

## Context

The project requires a modern, efficient, and scalable frontend for the refund operations interface. The frontend must communicate with the FastAPI backend via REST, display case data, and support form-based intake workflows.

### Implemented Solution

The actual frontend implementation uses:
- **HTML5** for markup
- **CSS3** with CSS Custom Properties, Grid, and Flexbox for styling
- **Vanilla JavaScript (ES6+)** with ES modules for logic
- **Fetch API** for backend communication
- No build tools, no transpilation, no npm dependencies

Rationale for the actual decision:
- Zero build tooling overhead — open HTML files directly or serve via `python -m http.server`
- No npm dependency maintenance
- Simpler deployment — no build step required
- Sufficient for the hackathon scope and feature set
- Faster iteration during development

## Alternatives Considered

- **Angular:** Full-featured but heavier and more opinionated. Excessive for the scope.
- **Vue.js:** Lighter than Angular but still requires build tooling for optimal use.
- **React:** Was the original plan but introduced unnecessary complexity for the hackathon timeline.

## Consequences

- No build step — frontend runs directly in browser or via simple HTTP server
- No npm dependencies to maintain or audit
- Limited component reusability compared to framework-based approach
- No virtual DOM — full page sections re-render on state changes
- Simpler onboarding for team members without JS framework experience
- Future migration to React/Svelte/Vue is possible without breaking the backend contract

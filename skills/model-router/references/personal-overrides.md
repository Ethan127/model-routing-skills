# Personal overrides

The user's own experience. **Entries here win over the routing table.** The refresh skill keeps this
file intact and re-checks each entry against new models. An override that names a retired model
is flagged to the user, not silently dropped.

Format: one entry per line or short block:

```
- <category-id or "all"> / <column or "all">: use `SURFACE model@effort` (instead of ...). Why: <reason>. Added <YYYY-MM-DD>.
- avoid: `SURFACE model@effort` for <category or "all">. Why: <reason>. Added <YYYY-MM-DD>.
- policy: <free-text rule, e.g. "Fable usage credits are pre-approved for SOTA up to $X/week">. Added <YYYY-MM-DD>.
```

## Overrides

- avoid: every Claude tuple (`CC claude-*`, `AG claude-*`; worst: `claude-fable-5-2`, `claude-opus-5-5`) for **biology /
  chemistry / molecular** work, **cybersecurity**, and safety- or bio-adjacent **ML**. Use the GPT or Gemini side of the
  cell instead. Why: Claude flags these far more than equivalent GPT/Gemini models, even when they are benign. The user's
  **CVIE molecular-generation project** is unusable on Claude because it gets flagged as biology. Added 2026-12-12.
  (Implemented as the "Refusal risk" rule in SKILL.md and the GPT/Gemini-only `security` row.)

## Policies

- Paid usage credits (Fable on Claude Pro, Codex credits, Antigravity overages): **ask first** (default).

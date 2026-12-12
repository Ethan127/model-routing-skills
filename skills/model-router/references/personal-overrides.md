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

_None yet. The user plans to add their own experience here._

## Policies

- Paid usage credits (Fable on Claude Pro, Codex credits, Antigravity overages): **ask first** (default).

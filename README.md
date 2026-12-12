# model-routing-skills

Two agent skills for picking the right AI tool for each job across a personal **Claude Pro +
ChatGPT Plus + Google AI Pro** setup.

| Skill | What it does |
|---|---|
| [`skills/model-router`](skills/model-router/SKILL.md) | 30 task categories × **Cheap / Default / Smart / SOTA** columns. Each cell is a specific `surface model@effort` tuple with a fallback in another quota pool, plus quota-pool balancing, a cost guard, and dispatch instructions: **Omnigent native sessions first** (`claude-native-ui` / `codex-native-ui` / `antigravity-native-ui`, plus `polly` and `debby`), with terminal commands as a fallback. |
| [`skills/refresh-model-router`](skills/refresh-model-router/SKILL.md) | The procedure (and scripts) to redo the research when new models or plan changes land: gather per-effort Artificial Analysis and Epoch AI data, re-check plans, re-decide every cell, validate, publish. |

**Snapshot: 2026-12-12.** The main sources are the Artificial Analysis Intelligence Index v5.0.2 (scored per effort level),
Epoch AI (ECI plus per-variant benchmark CSVs) and LMArena, plus official plan pages. See
[`sources.md`](skills/model-router/references/sources.md).

## Design choices

- **Every (model, version, effort) tuple is its own model.** `gpt-6.3-astra@medium` (AA 57) and
  `claude-sonnet-5-5@medium` (AA 31) are not comparable just because both say "medium".
- **Subscription economics.** Tokens inside a plan are free; the scarce resources are four
  independent 5h/weekly quota pools: Claude Pro, ChatGPT Plus/Codex, the Google Gemini meter, and
  Antigravity's separate Claude meter. Defaults are spread across the pools, and every cell has a
  cross-pool fallback.
- **Paid paths are opt-in.** Claude Fable 5.2 is credits-only on Pro, so it appears only in SOTA
  cells, marked †. The agent asks before using it unless a personal override pre-approves it.
- **Personal experience wins.** [`personal-overrides.md`](skills/model-router/references/personal-overrides.md)
  overrides the benchmark-derived table, and refreshes preserve it.

## Install

Symlink (or copy) the skill folders into each agent's skills directory:

```bash
for d in ~/.claude/skills ~/.codex/skills; do
  ln -s "$PWD/skills/model-router" "$d/model-router"
  ln -s "$PWD/skills/refresh-model-router" "$d/refresh-model-router"
done
```

## Maintenance

```bash
python3 skills/refresh-model-router/scripts/score_tuples.py      # regenerate references/tuples.md from data/tuples.csv
python3 skills/refresh-model-router/scripts/validate_router.py   # every table cell must be a known tuple
python3 -I skills/refresh-model-router/scripts/epoch_rank.py /tmp/epoch --since 2026-06-01   # pull and rank Epoch data
```

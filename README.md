# model-routing-skills

Two agent skills for picking the right AI tool for each job across a personal **Claude Pro +
ChatGPT Plus + Google AI Pro** setup.

| Skill | What it does |
|---|---|
| [`skills/model-router`](skills/model-router/SKILL.md) | **Fine-grained grids for the core domains** (40 subcategories across coding, ML research, literature and paper writing, each **Difficulty (routine/hard/frontier) × Cheap / Default / Smart / SOTA**), plus 30 general task categories × the same four columns. Each cell is a specific `surface model@effort` tuple with a fallback in another quota pool, plus quota-pool balancing, a cost guard, and dispatch instructions: **Omnigent native sessions first** (`claude-native-ui` / `codex-native-ui` / `antigravity-native-ui`, plus `polly` and `debby`), with terminal commands as a fallback. Says when to use a **subagent** (the user won't interact) and when a **nested agent** (the user will). Includes a **usage watchdog** (`scripts/check_usage.py`) and an automatic **vendor handoff** before a quota runs out. |
| [`skills/refresh-model-router`](skills/refresh-model-router/SKILL.md) | The procedure (and scripts) to redo the research when new models or plan changes land: gather per-effort Artificial Analysis and Epoch AI data, re-check plans, re-decide every cell and domain ladder, validate, reinstall in Omnigent, publish. |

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
- **Refusal risk.** Claude (especially Fable and Opus) over-flags biology/chemistry, security and some ML, so those
  tasks route to GPT or Gemini, and a Claude session hands off rather than retrying when it gets flagged.
- **Personal experience wins.** [`personal-overrides.md`](skills/model-router/references/personal-overrides.md)
  overrides the benchmark-derived table, and refreshes preserve it.

## Install (Omnigent only)

The skills are installed into **Omnigent only**, never into `~/.claude`, `~/.codex`, `~/.gemini` or
`~/.agents`, so standalone Claude Code, Codex and Antigravity are unaffected:

```bash
python3 omnigent/install.py --default claude-routed
```

This registers three Omnigent agents: `claude-routed`, `codex-routed` and `antigravity-routed`. Each one is the
matching built-in `*-native-ui` agent (same harness, terminals and spawning) plus:

- an always-on `AGENTS.md` ([template](omnigent/AGENTS.template.md)) telling it to route tasks, delegate with
  Omnigent's native tools, choose subagent vs nested agent, watch usage, and hand off to another vendor automatically;
- both skills, bundled, so they can be invoked inside the session.

`--default` makes `claude-routed` the agent a fresh New Chat starts on (`default_agent_name` in
`~/.omnigent/config.yaml`; the old file is backed up and the change takes effect after the Omnigent server restarts).
If the picker remembers an earlier choice, pick a `*-routed` agent once. **Re-run the installer after changing
anything under `skills/`**, because the agents carry copies.

Usage data needs no setup in Omnigent:
- **Claude Pro:** read from the status data Omnigent already captures in every Claude Code session.
- **Codex:** read from its rollout logs.
- **Antigravity:** read from `agy usage`.

`scripts/claude_statusline_tap.py` exists only for standalone Claude Code outside Omnigent.

## Maintenance

```bash
python3 skills/refresh-model-router/scripts/score_tuples.py      # regenerate references/tuples.md from data/tuples.csv
python3 skills/refresh-model-router/scripts/build_domains.py     # regenerate domain grids from data/domains.json
python3 skills/refresh-model-router/scripts/validate_router.py   # every cell is a known tuple; grids up to date
python3 skills/model-router/scripts/check_usage.py               # quota per pool (ok / warn / handoff)
python3 skills/model-router/scripts/check_usage.py --claude-pick # which Claude meter background work should use
python3 omnigent/install.py                                      # re-install the Omnigent agents
python3 -I skills/refresh-model-router/scripts/epoch_rank.py /tmp/epoch --since 2026-06-01   # pull and rank Epoch data
```

## License

Code and docs: [MIT](LICENSE). Third-party data keeps its own terms: `skills/model-router/data/epoch-eci-*.csv` is
from [Epoch AI](https://epoch.ai/data) (CC BY 4.0), and benchmark figures in `data/tuples.csv` come from
[Artificial Analysis](https://artificialanalysis.ai). See `skills/model-router/references/sources.md` for every source.

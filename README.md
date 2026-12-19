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

## Setup: Omnigent with automatic vendor cycling

The goal: you work in one Omnigent chat, and when one subscription's quota is about to run out, the agent
commits its work, hands the task to another vendor's model in a session next to yours, and hands it back
once the first quota resets. You never get stuck halfway through a change.

The skills are installed into **Omnigent only**, never into `~/.claude`, `~/.codex`, `~/.gemini` or
`~/.agents`, so standalone Claude Code, Codex and Antigravity are unaffected.

### 1. Prerequisites

- **[Omnigent](https://pypi.org/project/omnigent/)** with the Antigravity extra: `uv tool install "omnigent[antigravity]"`
  (or run `omnigent setup` on an existing install).
- **The three CLIs, each signed in with its subscription, not an API key:**
  - `claude` (Claude Code) signed in with Claude Pro. Keep `ANTHROPIC_API_KEY` unset, or Claude Code bills the API instead.
  - `codex` signed in with ChatGPT Plus.
  - `agy` (Antigravity) signed in with Google AI Pro. In Antigravity's settings, set **AI Credit Overages** to **Never**.
- `python3` (3.10+), `git`, and `zstd` (`brew install zstd`; Codex compresses older logs).
- Work in a **git repository**: a handoff saves unfinished work as a WIP commit on a `handoff/<task>` branch.

### 2. Install the routed agents

```bash
git clone https://github.com/Ethan127/model-routing-skills && cd model-routing-skills
python3 omnigent/install.py --default claude-routed
omnigent server stop && omnigent server --background   # so the new default takes effect
```

This registers three Omnigent agents: `claude-routed`, `codex-routed` and `antigravity-routed`. Each one is the
matching built-in `*-native-ui` agent (same harness, terminals and spawning) plus:

- an always-on `AGENTS.md` ([template](omnigent/AGENTS.template.md)) telling it to route tasks, delegate with
  Omnigent's native tools, choose subagent vs nested agent, watch usage, and hand off to another vendor automatically;
- both skills, bundled, so they can be invoked inside the session.

`--default` makes `claude-routed` the agent a fresh New Chat starts on (`default_agent_name` in
`~/.omnigent/config.yaml`; the old file is backed up). If the New Chat picker remembers an earlier choice,
pick a `*-routed` agent once. **Re-run the installer after changing anything under `skills/`**, because the
agents carry copies. `--dry-run` shows what would be installed; `--only codex-routed` installs one agent.

### 3. Check that usage can be read

```bash
python3 skills/model-router/scripts/check_usage.py
```

You should see four pools with numbers: `claude`, `codex`, `gemini` and `ag-claude` (Antigravity's
"Claude and GPT models" meter). No extra setup is needed:
- **Claude Pro:** read from the status data Omnigent captures in every Claude Code session. It shows
  `unknown` until you've had at least one Claude Code turn inside Omnigent.
- **Codex:** read from Codex's session logs; `unknown` until you've run one Codex turn.
- **Antigravity:** read from `agy usage`.

If `claude` stays `unknown` with "login has expired", run `claude auth login --claudeai`: Claude Code only reports plan
usage for a valid subscription login, even though sessions keep running on an expired one. A pool stuck at `unknown` still works, but the agent can't hand off *before* it runs out. Fix that first.
(`scripts/claude_statusline_tap.py` exists only for standalone Claude Code outside Omnigent.)

### 4. Use it

Start a New Chat (it opens on `claude-routed`, or pick any `*-routed` agent) and work normally. For any
task longer than ~15 minutes the agent:

1. **Checks all pools** and sets an Omnigent timer to re-check its own pool every 20 minutes.
2. **Judges each usage window by time, not just percentage**: burn rate vs. time to reset, for any window
   length (5-hour, weekly, whatever the vendor uses). 90% used with 5 minutes to reset means keep going;
   95% used with 4 hours to reset means switch.
3. **Hands off on `handoff`:** finishes the current step, commits WIP, writes a brief
   (`.git/model-router-handoff.md`), and continues the task in a **nested agent** on another vendor, next to
   your session so you can talk to it. It tells you in one line which session now has the work.
4. **Keeps sessions to a minimum:** it hands back to your original session as soon as that quota has room
   again, reuses an existing handoff session for the same vendor before creating a new one, and archives
   idle handoff sessions (reversibly) when the task is done.
5. **Uses both Claude meters:** background Claude work goes to Antigravity's Claude meter when that meter has
   more room, so it doesn't reset unused.

If every pool is near empty, it stops at a clean commit and tells you when the first one resets. It never
spends paid credits (Fable usage credits, Codex credits, Antigravity overages) without asking.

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

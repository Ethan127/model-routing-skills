# Changelog

## 2026-12-18: Gemini Helium, GPT-6.3 Astra evidence, AA Intelligence Index v5.1

- **AA moved to Intelligence Index v5.1** (FrontierPhysics replaces CritPt v2; AutomationBench-AA 1.5; GDP.pdf v1.1), which
  isn't comparable with v5.0.2, so all 62 tuples were re-collected per effort. Scores fell 2-5 points almost uniformly and the
  order barely moved. Tier cut-offs moved from 62/57/50/40 to 58/53/46/35; only Astra@high (A→S) and Fable@medium (B→A) changed tier.
- **New: Gemini Helium** (`AG gemini-helium@low|medium|high|xhigh`, Gemini meter; also in the Gemini app on AI Pro). It replaces
  Hydrogen as Google's fast tier at the same price: AA 55/50/40/25 vs Hydrogen 50/47/36/22 at the same token use, ~250 tok/s.
  - Hydrogen → Helium effort for effort in 6 general-table cells, the category fallbacks and 35 domain-ladder rungs.
  - **Kept Hydrogen** in `quick-facts`, `lit.lookup` and `lit.verify`: Helium hallucinates more on AA-Omniscience (15.8% vs 8.7% at high).
- **GPT-6.3 Astra evidence** (already routed since 2026-12-12): #1 Epoch ECI (174.7), ARC-AGI-2, FrontierMath T4; #1 LMArena Text,
  Expert, Hard Prompts and WebDev (1942, +123 over Opus 5.5 Max).
  - `frontend` Smart: `CC claude-opus-5-5@max` → `CX gpt-6.3-astra@xhigh`; SOTA fallback Fable@xhigh † → Opus@max. `code.frontend`
    ladder: Astra leads the top three rungs (was Opus).
  - `terminal-devops`: per-effort Terminal-Bench 4.1 puts Astra@xhigh first (66.7 on 24k tokens) and Sonnet@xhigh at only 56.6
    (the old 65.2 was Sonnet@max). Smart Neon@xhigh → Astra@xhigh; SOTA Carbon@high → Astra@xhigh + Carbon@high panel;
    Default fallback Sonnet@xhigh → Astra@high; Cheap fallback Terra@xhigh → Sol@high. `code.infra` ladder rebuilt the same way.
  - Evidence lines refreshed for code.feature, code.algorithms, ml.theory, lit.ideate and professional-domain.
- Codex on Plus: learn.chatgpt.com says Plus gets only "Light and Medium" Astra options, but Codex ran Astra@xhigh on Plus today;
  that line describes the ChatGPT app. All Astra efforts kept.
- `check_usage.py`: matches Antigravity meters on their first word (the docs now say "Claude models" instead of "Claude and GPT
  models"), and says "window just started" instead of "window length unknown" early in a window.
- Epoch ECI snapshot replaced with `data/epoch-eci-2026-12-18.csv`.
- Open: Helium has no Epoch scores yet; AA's leaderboard intro text disagrees with its table; Antigravity caps Helium at 512K context (1M in the API).


## 2026-12-18: make handoffs work from Codex sessions without the user

- `check_usage.py` explains a missing Claude reading: an expired Claude Code login stops `rate_limits` from being
  reported while sessions keep running. It now says to run `claude auth login --claudeai`.

- `check_usage.py` no longer crashes in Codex's workspace-write sandbox: history falls back to the temp dir, and
  `agy usage` readings are cached so a sandboxed run (no network) can use one up to 45 min old.
- Codex sessions are told to run `check_usage.py` with sandbox escalation.
- Successor choice: if no target pool reads `ok`, take the first `unknown` one instead of running the own pool dry.
- Antigravity successors start in manual approval mode, so `CC`/`CX` successors come first (the `claude` row now
  starts with `CX gpt-6.3-astra@high`), and an `AG` successor must warn the user it will ask for approvals.

## 2026-12-12: use both Claude meters

- Antigravity's "Claude and GPT models" meter (`ag-claude`) runs the same Opus/Sonnet 5.5 as Claude Pro and resets
  whether used or not, so it is no longer only overflow. New `check_usage.py --claude-pick` chooses the meter for
  background Claude work at effort ≤ high: `ag-claude` when it is `ok` and Claude Pro is at `warn`/`handoff`, an
  Antigravity window resets within 90 min with ≥ 40% unused, or it has ≥ 20 points more room; otherwise `claude`.
- Interactive sessions, nested agents, xhigh/max, Fable and Haiku stay on Claude Pro. The refusal-risk rule covers both meters.

## 2026-12-12: reuse sessions before creating them

- Successor order: (1) hand back to an earlier chain session with `--room` (original first); (2) reuse an idle
  `handoff:` sibling in the same family on an `ok` pool; (3) only then create a new nested agent.
- A session is reused only if it is alive, idle (never mid-turn), in the same workspace, at most one tier below the
  needed cell (model/effort can't change after creation), not Claude for refusal-prone work, and from the chain or a `handoff:`
  session (never one the user started for something else). Reused siblings are retitled.
- When the task is done, idle `handoff:` sessions are archived (reversible). The original session, the current
  session and user-started sessions are never archived.

## 2026-12-12: time-aware, window-generic usage verdicts

- `check_usage.py` treats each pool as **any number of windows of any length**, taken from the data
  (Codex `window_minutes`; names like `five_hour` / `seven_day` / `Weekly Limit` for Claude and Antigravity). It
  makes no assumption that vendors share window lengths or reset times.
- Verdicts are **time-aware**, based on an estimated burn rate (the faster of the recent rate from a local history
  of readings and the window average), time to reset, and time to empty, against a 30-min horizon (20-min check
  interval plus 10 min to hand off).
  - 90% with 5 min left → ok; 95% with 4 h left → handoff.
  - ≤ 5% left on a window that resets far away → handoff.
- `--room` tells a session whether an earlier session's pool can take work back; it replaces the fixed "5h ≤ 50%" rule.

## 2026-12-12: hand-back and chained handoffs

- When a successor runs low, it first **hands back** to an earlier session in the handoff chain (original
  session first) whose pool has room again (verdict `ok` and 5h ≤ 50%, the margin that stops bouncing), via
  `sys_session_message` with a `[model-router hand-back]` brief. Only if none qualifies does it create a new nested agent.
- Briefs carry the **handoff chain** (session id, tuple, pool, title). Sessions get their own id from
  `sys_session_get_info()`, and `created_by_session_id` gives the creator.
- Confirmed in Omnigent's code: a nested agent can create another nested agent. Nested agents form one flat family of
  siblings under the original session (no depth limit; it needs a private, user-owned session and the nested-agent
  feature, which is on by default).
- Sessions don't close themselves after handing off, so work can come back to them.

## 2026-12-12: Claude usage via Omnigent, refusal-risk routing

- `check_usage.py` now reads Claude Pro's 5h/7-day usage from the status data Omnigent captures in every Claude
  Code session (`context_raw.json` → `rate_limits`). No change to `~/.claude/settings.json` is needed; the
  statusline tap is now only for standalone Claude Code.
- New **Refusal risk** rule: biology/chemistry/molecular work, cybersecurity and safety- or bio-adjacent ML go to GPT/Gemini,
  never Claude (Fable and Opus flag these most). This holds even for clearly benign projects.
  - Claude sessions on such projects hand off at the start; a flagged request triggers a handoff, not a retry.
  - `security` row: Claude Opus/Fable → `CX gpt-6.3-astra` (+ `AG gemini-4-neon` panel at SOTA).
  - Added to `personal-overrides.md` and the Omnigent agents' `AGENTS.md`.

## 2026-12-12: core-domain grids, usage watchdog, Omnigent-only install

- **Fine-grained core domains** (`data/domains.json` → `references/domains/*.md`, built by `build_domains.py`):
  40 subcategories across coding (15), ML research (8), literature (8) and paper writing (9), each a
  Difficulty (routine/hard/frontier) × Cheap/Default/Smart/SOTA grid from a ladder of tuples, with a
  cross-pool fallback in every cell. They override the general 30-row table.
  - New evidence used: AA-Omniscience (Carbon lowest hallucination; Fable highest accuracy),
    LMArena Expert / Writing / Creative / Science categories (no GPT-6.x in the top 15), Epoch WeirdML,
    FrontierSWE, MirrorCode, DTBench, CritPt, METR Q4 2026 time horizons.
  - Routine SOTA never uses paid credits; Default and Smart never do.
- **Subagent vs nested agent:** a subagent when the user won't interact (child session or the built-in harness
  subagent), a nested agent (`placement="same_host"`) when the user will.
- **Usage watchdog and automatic vendor handoff:** `scripts/check_usage.py` reads Codex rate limits from
  rollout logs, the Antigravity meters from `agy usage`, and Claude Pro from an optional statusline tap
  (`scripts/claude_statusline_tap.py`). There are thresholds, a periodic check via `sys_timer_set`, and a
  handoff protocol (WIP commit, brief, nested-agent successor on another pool, notify the user).
- **Omnigent-only install:** `omnigent/install.py` registers `claude-routed`, `codex-routed` and
  `antigravity-routed`: the built-in native agents plus an always-on `AGENTS.md` and both bundled skills.
  The README no longer suggests symlinking into `~/.claude/skills` / `~/.codex/skills`.
- The validator now covers the domain grids. The refresh skill covers ladders, the handoff table, the usage
  parsers, and reinstalling the agents.

## 2026-12-12: initial snapshot

- 30 categories × Cheap/Default/Smart/SOTA, 62 benchmarked (surface, model, effort) tuples and 10 app features.
- Models covered:
  - Claude: Fable 5.2 (credits), Opus 5.5, Sonnet 5.5, Haiku 5.5
  - OpenAI: GPT-6.3 Astra (released 2026-12-11), GPT-6.2 Sol, GPT-6.1 Terra, GPT-6 Luna
  - Google: Gemini 4 Neon, Carbon, Hydrogen
  - Images and video: ChatGPT Images 2.6, Nano Banana 3, Gemini Omni Flash
- Smoke-tested ids: `codex exec -m gpt-6.3-astra`, `agy --model gemini-4-hydrogen-low`,
  `agy --model claude-sonnet-5-5-low`, `claude -p --model claude-haiku-5-5`.
- Open questions:
  - GPT-6.3 Astra has no Epoch scores yet.
  - Security, computer use and code review have no current independent benchmarks.
  - Fable on Pro is billed to usage credits, so it always needs a go-ahead.

## 2026-12-12: Omnigent-native dispatch

- model-router now says to dispatch through **Omnigent native sessions** (`sys_session_create` + `sys_session_send`
  on `claude-native-ui`, `codex-native-ui` or `antigravity-native-ui`, passing `model` and `reasoning_effort`) instead of terminal
  commands. The harness's built-in subagent is for quick same-family helpers; `polly` handles coding orchestration with review
  and `debby` handles Claude+GPT panels. The CLI commands are kept only as a fallback outside Omnigent.
- Smoke-tested via Omnigent: Codex `gpt-6.3-astra` @ `low` and Antigravity `gemini-4-hydrogen-low` both replied OK.
  Antigravity takes the effort inside the model id.
- refresh-model-router now inventories Omnigent agents and smoke-tests through Omnigent sessions.

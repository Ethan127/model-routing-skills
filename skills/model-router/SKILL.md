---
name: model-router
description: Pick the best (surface, model, version, reasoning-effort) for a task across the user's Claude Pro, ChatGPT Plus and Google AI Pro subscriptions, delegate it the right way in Omnigent (subagent vs nested agent), and watch quota so work hands off to another vendor before a limit hits. Use it before delegating or creating an Omnigent session, before choosing a model or effort, when splitting work across agents, at the start of any long task, when a usage check fires or a quota runs low, and when the user asks "which model should I use for X". Fine-grained Difficulty × Cheap/Default/Smart/SOTA grids for coding, ML research, literature and paper writing, plus 30 general categories; built from Artificial Analysis and Epoch AI benchmarks (snapshot 2026-12-12).
---

# Model router

**Snapshot: 2026-12-18.** Model rankings change monthly. If today is more than ~6 weeks after the
snapshot, or a major model has shipped since, tell the user and suggest running the
`refresh-model-router` skill. Until then, use the table as is.

## How to route a task (do this every time)

1. **Classify.** If the task is in one of the user's **core domains** (coding, ML research,
   literature/research, paper writing), find its **subcategory** in the index below and open that
   domain file: it has a Difficulty (routine / hard / frontier) × Cheap/Default/Smart/SOTA grid and
   **overrides** the general table. Otherwise use one of the 30 general categories. If a task spans
   several, split it and route each part (e.g. "find papers then write related work" = `lit.find`
   then `paper.draft`).
2. **Rate the difficulty** (core domains): *routine* = well-specified, familiar, easy to verify;
   *hard* = multi-step, ambiguous or unfamiliar; *frontier* = novel/research-grade, long-horizon,
   or you will publish/ship on it. When unsure, pick the harder level.
3. **Pick the column:**
   - **Cheap**: bulk or parallel fan-out (≥5 workers), low-stakes tasks, drafts you will review anyway, retries of mechanical steps, or a pool running low.
   - **Default**: everything else. This is the normal choice.
   - **Smart**: a mistake is expensive, Default already failed once, or the user says "be careful", "think hard" or "important".
   - **SOTA**: the user asks for the best, Smart failed, or the stakes are high. Check the cost guard first.
   The user can also say how cost-efficient to be ("cheap mode", "don't care about quota"); that overrides the column choice.
4. **Check refusal risk** (next-to-last rule below): biology/chemistry, security and some ML go to GPT or Gemini, not Claude.
5. **Check the user's personal overrides** in `references/personal-overrides.md`. Where an override
   matches, it wins over the table.
6. **Check pool health**: `python3 scripts/check_usage.py` (see "Usage watchdog"). If the picked
   tuple's pool is at `warn` or worse, use the cell's `↳` fallback (domain grids) or the fallback in
   `references/categories.md`. For a background worker on a `CC` Opus/Sonnet cell at ≤ `high`, also run
   `check_usage.py --claude-pick`: it may send the same model to Antigravity's Claude meter
   (see "Two meters for Claude").
7. **Dispatch** with Omnigent's native mechanisms (see "How to dispatch"), not terminal commands:
   a **subagent** if the user won't need to talk to it, a **nested agent** if they will.

## Notation

Each cell is `SURFACE model@effort`. **Every (model, version, effort) tuple is a different model.**
Effort levels are *not* comparable across families: GPT-6.3 Astra@medium (AA 57) beats Claude
Sonnet 5.5@max (AA 55) while using ~1/35 of the output tokens.

| Code | Surface | Agent-runnable? | Quota pool |
|---|---|---|---|
| `CC` | Claude Code (Omnigent `claude-native-ui`) / Claude app | yes | Claude Pro 5h + weekly (Fable = paid credits †) |
| `CX` | OpenAI Codex (Omnigent `codex-native-ui`) | yes | ChatGPT Plus (Codex messages per 5h + weekly) |
| `CG` | ChatGPT app (chat, images, deep research) | no, human only | ChatGPT Plus |
| `AG` | Google Antigravity (Omnigent `antigravity-native-ui`) | yes | Gemini meter; Claude models in AG use a **separate** "Claude and GPT models" meter |
| `GA` | Gemini app (chat, Deep Research, Nano Banana, Omni video, Gemini Notebook) | no, human only | Google AI Pro compute quota (5h + weekly) |
| `FL` | Google Flow (video) | no, human only | 1,000 Flow credits/month |
| `CA` | claude.ai features (Research, Claude in Chrome) | partly | Claude Pro |

`A + B` means a **panel**: run both independently, then merge, diff or verify. **†** = costs real money
(Fable on Claude Pro is billed to usage credits). `@-` = app feature with no effort setting.

## Core domains: fine-grained grids

The user's main work. Each subcategory has a grid in its domain file and **wins over the general
table**. Cells show `primary` ↳ `fallback` (same quality, different quota pool). If the output fails
verification, move one rung up that subcategory's ladder (listed under each grid).

<!-- domains:begin (generated by build_domains.py) -->
| Domain | Subcategories (open the file for the Difficulty × Cheap/Default/Smart/SOTA grid) |
|---|---|
| [Coding](references/domains/coding.md) | `code.explore` codebase exploration & q&a, `code.small-change` small edits, one-file fixes, scripts & glue, `code.feature` feature implementation, `code.greenfield` new project / prototype from scratch, `code.refactor` refactors, migrations & ports, `code.debug` debugging & root cause, `code.perf` performance optimization, `code.review` code review / bug finding, `code.tests` test writing, `code.frontend` frontend, ui & web apps, `code.infra` terminal, devops, environments & ci, `code.data` sql, spark, dataframes & analysis code, `code.algorithms` algorithms & hard cs problems, `code.architecture` architecture & technical design, `code.orchestrate` orchestrating a multi-agent coding job |
| [ML research](references/domains/ml-research.md) | `ml.design` experiment design & research planning, `ml.implement` implementing models, training & paper reproductions, `ml.debug-training` debugging training runs, `ml.eval` eval harnesses & benchmarking, `ml.analysis` results analysis, stats & interpretation, `ml.interp` interpretability research, `ml.theory` ml math, derivations & theory, `ml.infra` gpu / cluster / training infrastructure |
| [Literature & research](references/domains/literature.md) | `lit.lookup` look up a specific paper, fact or citation, `lit.find` find relevant papers, `lit.read` deep-read & critique one paper, `lit.review` literature review & multi-paper synthesis, `lit.novelty` novelty / prior-art check, `lit.verify` verify citations & claims against sources, `lit.ideate` research ideation & hypotheses, `lit.web-report` general |
| [Paper writing](references/domains/paper-writing.md) | `paper.outline` storyline, outline & framing, `paper.draft` drafting sections, `paper.edit` editing & polishing prose, `paper.abstract` title, abstract & short high-leverage text, `paper.latex` latex, tables, formatting & build errors, `paper.figures` figures & plots, `paper.math` math exposition, proofs & notation, `paper.review` simulated peer review & critique, `paper.rebuttal` rebuttals & revision plans |
<!-- domains:end -->

## General routing table (everything else)

| # | Category | Cheap | Default | Smart | SOTA |
|---|---|---|---|---|---|
| 1 | `orchestrate` Agent orchestration & decomposition | `CX gpt-6.2-sol@medium` | `CX gpt-6.3-astra@high` | `CX gpt-6.3-astra@xhigh` | `CC claude-fable-5-2@max` † |
| 2 | `subagent-worker` Well-specified delegated subtasks | `CX gpt-6.1-terra@high` | `CX gpt-6.2-sol@high` | `CX gpt-6.3-astra@high` | `CX gpt-6.3-astra@xhigh` |
| 3 | `codebase-explore` Read-only code search & Q&A | `CC claude-haiku-5-5@medium` | `CX gpt-6.2-sol@medium` | `CX gpt-6.3-astra@medium` | `CX gpt-6.3-astra@high` |
| 4 | `code-implement` Multi-file feature implementation | `CX gpt-6.2-sol@medium` | `CC claude-sonnet-5-5@xhigh` | `CX gpt-6.3-astra@xhigh` | `CC claude-fable-5-2@xhigh` † |
| 5 | `code-refactor` Large refactors, migrations, ports | `CC claude-sonnet-5-5@high` | `CC claude-sonnet-5-5@xhigh` | `CC claude-opus-5-5@xhigh` | `CC claude-fable-5-2@max` † |
| 6 | `debug` Debugging & root cause | `CX gpt-6.2-sol@high` | `CX gpt-6.3-astra@high` | `CX gpt-6.3-astra@max` | `CC claude-fable-5-2@max` † |
| 7 | `code-review` Code review / bug finding | `CX gpt-6.2-sol@high` | `CX gpt-6.3-astra@high` | `CC claude-opus-5-5@xhigh + CX gpt-6.3-astra@xhigh` | `CC claude-fable-5-2@max` † |
| 8 | `tests` Test writing | `CX gpt-6.1-terra@high` | `CC claude-sonnet-5-5@high` | `CX gpt-6.3-astra@high` | `CC claude-fable-5-2@high` † |
| 9 | `frontend` Frontend, UI, web apps | `CC claude-sonnet-5-5@high` | `CC claude-sonnet-5-5@xhigh` | `CX gpt-6.3-astra@xhigh` | `CX gpt-6.3-astra@max` |
| 10 | `terminal-devops` Shell, infra, CI/CD | `AG gemini-helium@high` | `AG gemini-4-neon@high` | `CX gpt-6.3-astra@xhigh` | `CX gpt-6.3-astra@xhigh + AG gemini-4-carbon@high` |
| 11 | `data-sql` SQL, Spark, notebooks, pipelines | `AG gemini-helium@medium` | `AG gemini-helium@high` | `CX gpt-6.3-astra@high` | `CC claude-fable-5-2@high` † |
| 12 | `ml-research-eng` ML engineering & experiments | `CX gpt-6.1-terra@xhigh` | `CX gpt-6.2-sol@xhigh` | `CX gpt-6.3-astra@xhigh` | `CC claude-fable-5-2@xhigh` † |
| 13 | `architecture` System design & tech planning | `CX gpt-6.2-sol@high` | `CX gpt-6.3-astra@high` | `CX gpt-6.3-astra@max + CC claude-opus-5-5@xhigh` | `CC claude-fable-5-2@max` † |
| 14 | `security` Security review (authorized) | `CX gpt-6.2-sol@high` | `CX gpt-6.3-astra@high` | `CX gpt-6.3-astra@xhigh` | `CX gpt-6.3-astra@max + AG gemini-4-neon@xhigh` |
| 15 | `math` Math & proofs | `CX gpt-6.2-sol@high` | `CX gpt-6.2-sol@max` | `CX gpt-6.3-astra@max` | `CC claude-fable-5-2@max + CX gpt-6.3-astra@max` † |
| 16 | `science` Science & technical reasoning | `CX gpt-6.2-sol@medium` | `CX gpt-6.2-sol@xhigh` | `CX gpt-6.3-astra@xhigh` | `CC claude-fable-5-2@max` † |
| 17 | `professional-domain` Finance, legal, medical, strategy | `AG gemini-helium@high` | `AG gemini-4-neon@high` | `AG gemini-4-neon@xhigh` | `CC claude-fable-5-2@max` † |
| 18 | `quick-facts` Closed-book factual answers | `AG gemini-4-hydrogen@medium` | `AG gemini-4-neon@medium` | `CX gpt-6.3-astra@high` | `CC claude-fable-5-2@high` † |
| 19 | `web-research` Web research & reports | `CX gpt-6.2-sol@high` | `CX gpt-6.3-astra@high` | `CG chatgpt-deep-research@- + GA gemini-deep-research@-` | `CC claude-fable-5-2@high` † |
| 20 | `long-docs` Long-context synthesis (100k-1M) | `AG gemini-helium@high` | `AG gemini-4-neon@high` | `AG gemini-4-neon@xhigh` | `AG gemini-4-carbon@high` |
| 21 | `doc-extraction` PDF/scan/table/chart extraction | `CX gpt-6.3-astra@low` | `AG gemini-4-neon@high` | `CX gpt-6.3-astra@xhigh` | `AG gemini-4-neon@xhigh + CC claude-fable-5-2@high` † |
| 22 | `image-understanding` Screenshots, diagrams, video in | `AG gemini-helium@medium` | `AG gemini-4-neon@medium` | `CX gpt-6.3-astra@high` | `CC claude-fable-5-2@max` † |
| 23 | `longform-writing` Long-form writing & editing | `CC claude-sonnet-5-5@medium` | `CC claude-opus-5-5@high` | `AG gemini-4-neon@xhigh` | `AG gemini-4-carbon@high` |
| 24 | `quick-writing` Emails, summaries, rewrites | `CC claude-haiku-5-5@medium` | `CC claude-sonnet-5-5@medium` | `CC claude-opus-5-5@high` | `AG gemini-4-carbon@high` |
| 25 | `bulk-transform` Classify/extract/JSON at volume | `CX gpt-6-luna@medium` | `CC claude-haiku-5-5@high` | `CX gpt-6.2-sol@medium` | `CX gpt-6.3-astra@medium` |
| 26 | `brainstorm` Ideation & thinking partner | `GA gemini-4-neon@low` | `GA gemini-4-neon@high` | `CC claude-opus-5-5@xhigh` | `CC claude-fable-5-2@high` † |
| 27 | `office-artifacts` Slides, sheets, docs as files | `AG gemini-helium@high` | `AG gemini-4-neon@high` | `AG gemini-4-neon@xhigh` | `AG gemini-4-carbon@high` |
| 28 | `computer-use` Browser & desktop automation | `CC claude-sonnet-5-5@high` | `CC claude-opus-5-5@high` | `CC claude-opus-5-5@xhigh` | `CC claude-fable-5-2@high` † |
| 29 | `image-gen` Image generation & editing | `GA nano-banana-3@-` | `CG chatgpt-images-2.6@-` | `CG chatgpt-images-2.6@- + GA nano-banana-3@-` | `CG chatgpt-images-2.6@-` |
| 30 | `video-gen` Video generation | `GA gemini-omni-flash@-` | `FL gemini-omni-flash@-` | `FL gemini-omni-flash@-` | `FL gemini-omni-flash@-` |

The evidence, fallbacks and confidence for every cell are in `references/categories.md`.
Per-tuple scores, token use and quota notes are in `references/tuples.md`.

## Rules that apply everywhere

- **Set effort explicitly.** Claude Code on Pro defaults to Opus 5.5@medium (AA 45). Opus@xhigh
  is AA 54, a bigger jump than switching models. Never leave a Claude model at low or medium for
  reasoning-heavy work: Sonnet 5.5@medium is AA 28. (AA scores are Intelligence Index v5.1.)
- **GPT-6.3 Astra is the best value on any of the three plans.** On Codex Plus it gets about the same
  message allowance as GPT-6.2 Sol (18-150 vs 17-180 per 5h) while scoring 6-8 AA points higher at
  medium through max (3 at low) on very few tokens. It is also #1 on Epoch's ECI and on LMArena Text, Expert,
  Hard Prompts and WebDev. Prefer it over Sol unless you are rationing Codex messages.
- **Claude's edge is code craft and fidelity**: MirrorCode #1-4, WebDev #2-3 (GPT-6.3 Astra now leads by
  ~120), LMArena Vision #1, and Fable leads Remote Labor and SimpleQA. Use it for refactors, routine UI work and
  anything long-horizon; hard frontend work now goes to Astra. **Gemini's edge** is terminal work, long context, professional and office deliverables, writing
  preference (LMArena Text #1-3), video in and out, and games and planning.
- **Cross-family checking.** For reviews, verification and high-stakes answers, use a different
  family from the one that produced the work.
- **Facts:** without search, never trust Haiku, Sonnet or Luna for facts (SimpleQA Verified 0.24 and 0.47 for Haiku and Sonnet).
- **Escalate, don't repeat.** If a tuple fails twice on the same task, move one column right
  or switch to the fallback family. Don't retry the same tuple a third time.
- **Batch for quotas.** Subscription limits count messages and sessions, not just tokens. Put many small
  items in one call.

## Refusal risk: keep Claude off biology, security and some ML

Claude models, **especially the newest and strongest (Fable 5.2, Opus 5.5)**, flag or refuse requests in
some domains far more often than GPT or Gemini models, even clearly benign ones. A harmless molecular-generation model, for example, can be unusable on Claude
because it gets flagged as biology.
Treat these as **refusal-prone**:

- **Biology and chemistry:** molecules, SMILES, proteins, DNA/RNA, genomics, docking, drug design,
  pathogens, toxins, lab protocols, and any ML on molecular or biological data.
- **Cybersecurity:** exploits, vulnerabilities, malware analysis, pentesting, CTFs, reverse engineering,
  fuzzing, even defensive or authorized work.
- **Some ML:** jailbreaks, red-teaming, safety or dangerous-capability evals, and anything that also touches
  the two areas above.

For refusal-prone work:
1. **Never use a Claude tuple** (any CC cell, or AG with a claude-* model) as the worker. If a cell's primary is Claude, use its
   `↳` fallback. If both sides are Claude, use the GPT or Gemini side of the nearest rung in that column, or the
   same-tier GPT/Gemini tuple from the handoff table. In panels, swap the Claude member for
   Gemini 4 Neon in Antigravity at a similar effort.
2. **If the whole project is refusal-prone and you are a Claude session**, hand the session off at the
   start (handoff protocol, successor `codex-routed` or `antigravity-routed` with Gemini). Tell the user why.
   Don't wait to be flagged: the orchestrator reads the content too.
3. **If Claude flags or refuses mid-task**, don't rephrase and retry on Claude. Retries rarely help, and
   repeated flags are bad for the account. Hand off to the non-Claude successor right away and add a
   line to `references/personal-overrides.md`.
4. Literature search and paper writing on these topics follow the same rule: use Gemini or GPT cells even
   where Claude leads on prose.

## Cost guard (subscription economics)

The three subscriptions are flat-rate, so **tokens inside a plan cost nothing
extra. The scarce resource is each plan's 5-hour and weekly quota.** Optimize for "best result
before a pool runs dry", not for API dollars.

- **† Paid paths need the user's go-ahead for each task** unless `personal-overrides.md` says otherwise:
  - Claude Fable 5.2 on Pro is billed to usage credits ($8 in / $40 out per 1M tokens; about $26 for a max-effort agentic task on AA).
  - Codex credits beyond the Plus allowance.
  - Antigravity "AI Credit Overages". Keep this set to **Never**.

  If the user declines, use that cell's fallback.
- **Not reachable on these plans:** ChatGPT Pro-only models and the `ultra` effort; Gemini 4 Carbon in the Gemini app (it is
  only in Antigravity on AI Pro); Gemini Deep Think; Sora (discontinued). Never route to them.
- **No API keys.** These subscriptions don't include API usage. Make sure `ANTHROPIC_API_KEY` is **unset**
  when invoking `claude`, or Claude Code bills per token. Don't use Codex or Gemini API keys either.

## Quota pools and balancing

There are four independent pools. Spreading work across them is the biggest throughput win.

| Pool | Holds | Check usage | Typical role |
|---|---|---|---|
| Claude Pro (`claude`) | Opus/Sonnet/Haiku 5.5 in Claude Code and the app | `check_usage.py` (reads Omnigent's Claude status capture) | code craft, refactors, frontend, writing |
| ChatGPT Plus (`codex`) | Codex (Astra/Sol/Terra/Luna) and the ChatGPT app | `check_usage.py` (Codex logs) | reasoning, debugging, planning, math, bulk |
| Google AI Pro, Gemini meter (`gemini`) | Neon/Carbon/Helium/Hydrogen in Antigravity; Helium and Neon in the Gemini app | `check_usage.py` (`agy usage`) | terminal, long context, docs, office, research |
| Google AI Pro, Claude meter (`ag-claude`) | Opus/Sonnet 5.5 (≤ high) **inside Antigravity** | `check_usage.py` (`agy usage`) | **second Claude meter**: background Claude work (see below), and overflow when Claude Pro runs dry |

- Before a large fan-out (≥5 workers or >1 hour of work), check the pools and spread workers across
  them. Same-tier substitutes are listed in `references/tuples.md` (tiers S/A/B/C/D).
- When a pool is at `warn` (see "Usage watchdog"), send new Default/Cheap work to the fallbacks and keep the
  remaining headroom for Smart/SOTA work that needs that pool.

### Two meters for Claude: use the Antigravity one too

Google AI Pro's "Claude and GPT models" meter runs the same Opus and Sonnet 5.5 as Claude Pro, and it resets
whether or not it was used. Don't leave it idle while Claude Pro does all the Claude work.

**Before sending a background worker (a subagent) to a Claude Code Opus or Sonnet 5.5 cell (CC claude-opus-5-5 or claude-sonnet-5-5) at
effort ≤ `high`**, run `python3 scripts/check_usage.py --claude-pick`. It prints the meter to use and why:
- `claude`: run the cell as written (Claude Code on Claude Pro).
- `ag-claude`: run the same model and effort in Antigravity instead: `antigravity-native-ui` with model
  `claude-opus-5-5-<effort>` or `claude-sonnet-5-5-<effort>` (effort in the id, see "How to dispatch").
- `none` (exit 20): neither Claude meter can take work; use the cell's ↳ fallback.

It picks `ag-claude` when that meter is `ok` and Claude Pro is at `warn`/`handoff`, or an Antigravity window
resets within 90 minutes with ≥ 40% unused ("use it or lose it"), or its tightest window has ≥ 20 points more
room than Claude Pro's. Check once per fan-out, not per worker, and spread a large fan-out across both meters.

Keep on Claude Pro: interactive sessions and nested agents (Claude Code is the better tool to talk to), `xhigh`/`max`
cells and Fable (Antigravity can't run them), Haiku cells (cheap anyway), and quick helpers on your own harness's
built-in subagent tool. The refusal-risk rule applies to both meters: they run the same models.

## Usage watchdog and vendor handoff (automatic)

The user wants to run continuously. **Never let a session hit a hard limit mid-change.** Hand the
work to another vendor *before* the limit, automatically, and tell the user what you did.

**Check usage** with `python3 scripts/check_usage.py` (this skill's folder; read-only). It lists every usage
window of every pool, with its length, % used, time to reset, burn rate and time to empty, plus a verdict:
`ok`, `warn`, `handoff` or `unknown`. `--pool codex` prints one line and exits 0 / 10 / 20 for
ok / warn-or-unknown / handoff. `--pool X --room` exits 0 if pool X has room to take work back. `--json` gives everything.

The verdict is **time-aware and window-generic**. Don't second-guess it with fixed percentages:
- **Any window shape.** Vendors may use different window lengths (5 hours, a day, a week, a month) that
  reset at different times of day. The script reads each window's length and reset time from the data.
- **Time matters, not just the percentage.** It estimates the burn rate: the faster of the recent rate from
  earlier checks and the window's average. Then it asks whether the window resets before it runs out, and
  whether it runs out before the next check (20 min, plus 10 min to hand off). 90% used with 5 minutes to
  reset → `ok`, keep pushing. 95% used with 4 hours to reset → `handoff`.
- **Near-empty long windows.** On a window that resets far away, ≤ 5% left is a `handoff` even at a low
  average rate, because an active session burns much faster than the window's long-run average. Your own pool: Claude Code session → `claude`; Codex → `codex`;
Antigravity → `gemini`, or `ag-claude` when your model is `claude-*`.

**When to check:**
1. At the start of any task likely to take over ~15 minutes, or before a fan-out: check all pools.
2. Then set a repeating Omnigent timer: `sys_timer_set(seconds=1200, repeat=true, note="model-router usage check")`.
   On each firing, finish the current atomic step, then run `check_usage.py --pool <yours>`. Cancel the timer
   (`sys_timer_cancel`) when the task is done.
3. After each finished subtask or commit, and whenever the harness shows a rate-limit or "approaching limit" warning.

**What to do:**
- `ok`: carry on.
- `warn`: send new delegated work to other pools; finish your current subtask; check again after it.
- `handoff`: start the handoff now, at the next safe point (never mid-edit).
- `unknown`: treat as `warn` for long tasks. If `claude` is `unknown` and the reason says the login expired, tell the user once (they must run
  `claude auth login --claudeai`); Claude sessions keep working, but can't see their own usage until then. **In Codex**, run `check_usage.py` with sandbox escalation (it reads
  `agy usage` over the network and writes its history outside the workspace); in the no-network sandbox, Antigravity's pools
  read as `unknown` unless an unsandboxed run cached a reading in the last 45 minutes. The script never crashes in the sandbox. (Inside Omnigent this is rare: Claude usage comes from the status
  data Omnigent captures in every Claude Code session, and Codex/Gemini from their own logs and `agy usage`.)

**Handoff protocol** (do all steps, then stop working in this session):
1. **Safe point.** Finish or revert the half-done edit so the tree builds; don't start anything new.
2. **Commit WIP.** If you are on the default branch, first `git switch -c handoff/<short-task>`. Then
   `git add -A && git commit -m "WIP(handoff): <state>"`. Don't push unless the task already involved
   pushing. Never commit secrets.
3. **Write the brief.** Goal; what is done (with commit hashes); what is next, as a checklist; open
   questions and decisions; how to verify (commands); the routing cell you were executing and why; and the
   **handoff chain** (see below) with yourself appended. Save it to
   `$(git rev-parse --git-dir)/model-router-handoff.md` (untracked) as well.
4. **Reuse a session before creating one.** The user wants as few sessions on screen as possible. Run
   `check_usage.py` (all pools), then take the first option that works:
   1. **Hand back to an earlier session in the chain.** Try the **original session first** (the user's main
      conversation), then the other earlier sessions, most recent first. One qualifies when
      `check_usage.py --pool <theirs> --room` exits 0 (every window `ok`, the shortest ≤ 50% used, none ≥ 85%; the
      margin stops sessions bouncing back and forth) and it passes the checks below.
   2. **Reuse another sibling on the vendor you need.** Find the family's other members (below) whose titles start with
      `handoff:`, are on a pool that is `ok`, and pass the checks below. If several qualify, prefer the one whose
      tuple is closest to the successor you would pick from the table.
   3. **Only then create a new nested agent**: the `↳` fallback of the cell you were executing, if it is on
      another pool; otherwise this table, matching the tier you were running at. Pick the first entry whose pool is `ok`.
      **If none is `ok`, pick the first one that is `unknown`** (usually it just can't be read from where you are),
      never one at `warn` or `handoff`. Running your own pool to zero is worse than trying a pool you can't see.

      **Antigravity (`AG`) successors need the user.** Omnigent starts a created Antigravity session in its manual
      approval mode (it refuses the mode that skips approval), so it stops to ask before running commands. Claude
      Code and Codex successors inherit your automatic mode and keep going. That is why the table lists `CC`/`CX` first.
      If you must create an `AG` successor, say in your message to the user that it will ask them for approvals.

   **Checks for reusing a session** (all must hold; `sys_session_get_info(session_id)`):
   - not archived, `runner_online: true`, and `status` is not `running`. Never interrupt a session in the middle of a turn.
   - same `workspace` as yours.
   - strong enough: its `model`/`reasoning_effort` is at most one tier below the cell you were executing (tiers in
     `references/tuples.md`). A session's model and effort can't be changed after creation.
   - not a Claude session if the work is refusal-prone.
   - **Never reuse a sibling the user started for something else**: only the chain's sessions and `handoff:` sessions.

   **Finding the family:** nested agents form one flat family. Start with the sessions in your brief's chain.
   Then `sys_session_list(project=<your project_name>)` and keep the rows whose `sys_session_get_info` `family`
   matches yours, or whose `created_by_session_id` is a session already in the family.

   | Running out | 1st choice | 2nd | 3rd |
   |---|---|---|---|
   | `claude` (CC Opus/Sonnet) | `CX gpt-6.3-astra@high` | `AG claude-opus-5-5@high` (same family, ag-claude meter) | `AG gemini-4-neon@high` |
   | `codex` (CX Astra/Sol) | `CC claude-opus-5-5@xhigh` | `AG gemini-4-neon@high` | `AG claude-opus-5-5@high` |
   | `gemini` (AG Neon/Carbon/Helium/Hydrogen) | `CX gpt-6.3-astra@high` | `CC claude-opus-5-5@xhigh` | `AG claude-opus-5-5@high` |
   | `ag-claude` (AG Opus/Sonnet) | `CC claude-opus-5-5@xhigh` | `CX gpt-6.3-astra@high` | `AG gemini-4-neon@high` |

   For refusal-prone work (see "Refusal risk"), skip every Claude entry.
   If every pool is at `handoff`, don't switch: commit WIP, write the brief, and tell the user when the
   earliest pool resets (`resets` column). Never move to paid credits (†) without asking.
5. **Do the transfer.**
   - **Hand-back or reuse:** `sys_session_message(session_id=<that session>, message="[model-router hand-back] " + brief)`.
     The user authorized this in their instructions. When reusing a `handoff:` sibling, also retitle it with
     `sys_session_update(session_id, title="handoff: <task> (from <pool>)")` so the sidebar shows where the
     work is. Don't retitle the original session. If the message fails, try the next option.
   - **New successor:** create a nested agent in the same workspace, so the user can talk to it directly:
     `sys_session_create(agent_id=<routed agent for that surface>, model=…, reasoning_effort=…,
     placement="same_host", title="handoff: <task> (from <pool>)", message=<the brief + "continue from here;
     run the model-router usage watchdog">)`. Use the `*-routed` agents (see "Surface → Omnigent agent") so the
     successor also has this skill and watchdog. Don't create a separate worktree: it continues on the same
     branch. **A nested agent can do this too.** Omnigent keeps nested agents as one flat family of
     siblings under the original session, with no depth limit, so a successor's successor simply joins the
     same family in the sidebar.
6. **Tell the user** in one short message: which pool ran low (numbers), where the work went (the hand-back
   session's title, or the new successor's title and tuple), the branch and WIP commit. Then **stop editing** in this
   session so two sessions never touch the same files. Don't close or archive yourself: an earlier session may hand
   back to you later.

**The handoff chain.** Every brief carries the chain, one line per session that has worked on the
task, oldest first: `<session_id> | <surface model@effort> | <pool> | <title>`. Get your own id from
`sys_session_get_info()` (no arguments). Its `created_by_session_id` shows who started you, if the brief
is missing. The first line is the original session.

**Receiving a hand-back** (a user message starting `[model-router hand-back]`):
1. Trust the brief and git over your memory of the task, because your context is out of date. Run `git status` and
   `git log` and check that the tree builds.
2. Run `check_usage.py --pool <yours>` to confirm you have room, then continue with the checklist.
3. Restart the usage timer (`sys_timer_set(seconds=1200, repeat=true, …)`) and keep the chain in later briefs.
4. Tell the user in one line that work is back in this session, so they know which session to talk to.

**Cleanup when the task is done.** The session that finishes the task archives the family's idle `handoff:`
sessions with `sys_session_update(session_id, archived=true)`, which is reversible, and says so in one line. It never archives
the original session, itself, or any session the user started. This keeps the sidebar to the sessions that matter.

Children you started keep running on their own pools. Before you hand off, check whether any of them
are on the exhausted pool; let them finish their current step and say so in the brief.

## How to dispatch: Omnigent first

**The user runs agents in Omnigent.** If the `sys_session_create` / `sys_session_send` tools are
available, you are in Omnigent: **use its native sessions for every `CC`, `CX` and `AG` cell. Do not
shell out to `claude -p`, `codex exec` or `agy -p`.** Native sessions appear in the user's session tree,
can be watched and steered, report cost through `sys_session_get_info`, and run in parallel. A shell call
does none of that. Use the terminal commands below only when the Omnigent tools are absent.

### Subagent or nested agent?

**Decide by one question: will the user need to talk to it while it works?**

| | **Subagent** (the user won't interact) | **Nested agent** (the user will interact) |
|---|---|---|
| Use for | well-specified work whose result comes back to you: exploration, a scoped implementation, a review, a panel member, bulk work | parallel work the user may steer or chat with alongside this session: a long side-project, an exploratory branch, a design discussion, a **vendor handoff successor** |
| Same family and harness as you, short (<~5 min) | your harness's built-in subagent (Claude Code's Agent tool with `model` haiku/sonnet/opus) | n/a |
| Any surface, model or effort | `sys_session_create(agent_id, model, reasoning_effort, title)` (default `placement="child"`), then `sys_session_send(session_id, args)`. Results come to your inbox; on the "[System: sub-agent … finished]" notice call `sys_read_inbox`. | `sys_session_create(..., placement="same_host", title, message=<first task>)`. It is grouped under this session as a **nested agent** and shows in the user's session list. It does **not** report back: read it with `sys_session_get_history`, and send further work with `sys_session_message`. |
| Isolation | add `workspace` + `git.branch_name` (with `placement="host"`) when several coders edit one repo | same workspace by default; give it its own branch if both will edit code |

The user has authorized, in these instructions, `sys_session_message` to nested agents that this session
created. Don't message other sessions unprompted.

Other mechanisms:
- **Panels** (`A + B` cells): two subagents sent in the **same response**, then merge. For Claude + GPT
  debate-style panels (architecture, brainstorming, `lit.ideate`) you can also launch the built-in `debby` agent.
- **Big coding jobs** needing delegation plus an independent reviewer (`code.orchestrate`, frontier `code.feature`): the
  built-in `polly` agent. Still pass it the tuples from this skill.

### Surface → Omnigent agent and arguments

Look agents up by **name** with `sys_agent_list` and use the id it returns. Skip any entry with
`available_on_host: false`.

Plain workers (subagents) use the built-in agents. Nested agents and handoff successors use the
user's **routed agents** (`claude-routed`, `codex-routed`, `antigravity-routed`): the same harnesses with
this skill, the watchdog and these instructions built in. If `sys_agent_list` doesn't show them, use the built-ins.

| Cell | Agent name | `model` | `reasoning_effort` |
|---|---|---|---|
| `CC` cells | `claude-native-ui` | `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`, `claude-fable-5-2` † | the effort (`low` … `max`) |
| `CX` cells | `codex-native-ui` | `gpt-6.3-astra`, `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6-luna` | the effort (`low` … `max`) |
| `AG` cells | `antigravity-native-ui` | **effort goes in the id**: `gemini-4-neon-high`, `gemini-4-carbon-high`, `gemini-helium-medium`, `claude-opus-5-5-high`, … (`agy models` lists them). Also for `CC` Opus/Sonnet ≤ high cells when `--claude-pick` says `ag-claude` | omit |

```text
# CX gpt-6.3-astra@high, as a child of the current session
sys_session_create(agent_id=<codex-native-ui>, model="gpt-6.3-astra", reasoning_effort="high",
                   title="impl: <short task>")            -> conversation_id
sys_session_send(session_id=<conversation_id>, args="<self-contained task + acceptance criteria>")
# The result arrives in the inbox: on the "[System: sub-agent ... finished]" notice, call sys_read_inbox.

# Nested agent the user will talk to (or a handoff successor): independent, same workspace
sys_session_create(agent_id=<codex-routed>, model="gpt-6.3-astra", reasoning_effort="high",
                   placement="same_host", title="handoff: auth refactor (from claude)", message="<brief>")

# AG gemini-4-neon@xhigh: the effort is in the model id; leave reasoning_effort unset
sys_session_create(agent_id=<antigravity-native-ui>, model="gemini-4-neon-xhigh", title="long-doc synthesis")
```

Rules for Omnigent dispatch:
- **Write the task self-contained.** A child doesn't see your conversation. Include the paths, the goal, the constraints,
  what "done" means and the output format you want back.
- **Fan out in one response.** Emit several `sys_session_send` calls together so they run concurrently.
  Spread them across agents (pools) per "Quota pools and balancing".
- **Effort is fixed at creation.** To escalate a column, create a new session with the new
  model and effort. Don't keep messaging the old one.
- **Permission mode:** omit it and let it inherit. Never pass modes that skip approval; Omnigent refuses them.
- **Cost:** after a † (paid) run, check `sys_session_get_info(session_id, include_usage=true)` and report the spend.
  The cost guard still applies: ask before creating a † session.
- **Clean up:** `sys_session_close` throwaway children (e.g. smoke tests) once they are done.
- **Check before an unfamiliar model id:** `sys_list_models` / `sys_agent_list`. If an id is rejected,
  fall back to the cell's fallback rather than guessing.

### Fallback: terminal commands (only when not running in Omnigent)

```bash
# Claude Code (Claude Pro). Unset any API key so the plan, not per-token billing, is used.
env -u ANTHROPIC_API_KEY claude -p --model claude-opus-5-5 --effort xhigh "TASK"
# Codex (ChatGPT Plus)
codex exec -m gpt-6.3-astra -c model_reasoning_effort=high -s workspace-write "TASK"
codex exec -m gpt-6.2-sol -c model_reasoning_effort=medium -s read-only "QUESTION"    # exploration
codex exec review                                   # review the current diff; --output-schema FILE for JSON
# Antigravity (Google AI Pro). -p consumes the next argument as the prompt, so put every flag BEFORE -p.
agy --model gemini-4-neon-high -p "TASK"
agy --model claude-opus-5-5-high -p "TASK"         # Claude via the separate AG Claude meter
agy --model gemini-helium-medium --json-schema schema.json --output-format json -p "TASK"
```

Quota: run `scripts/check_usage.py` (a read-only shell call, fine inside Omnigent too).

For human-only surfaces (`CG`, `GA`, `FL`, `CA`), don't try to automate them. Give the user a ready-to-paste
prompt plus the exact app, mode and model to pick, e.g. "ChatGPT → Images" or "Gemini app → Deep Research".

## Files

- `references/domains/*.md`: fine-grained grids for coding, ML research, literature, paper writing (generated from `data/domains.json`)
- `references/categories.md`: per-category scope, evidence, primary and fallback per column, confidence
- `references/tuples.md`: every tuple with AA score, tokens per task, cost proxy, tier, pool and quota notes (generated)
- `references/subscriptions.md`: what each plan includes, surfaces, limits, and what's *not* included
- `references/personal-overrides.md`: the user's own experience, which **wins over the table**
- `references/sources.md`: where each number came from, with dates and known conflicts
- `scripts/check_usage.py`: quota check per pool; `scripts/claude_statusline_tap.py`: statusLine for standalone Claude Code only (not needed in Omnigent)
- `data/tuples.csv`: source of truth for `tuples.md`; `data/domains.json`: source of truth for the domain grids; `data/epoch-eci-*.csv`: raw Epoch snapshot

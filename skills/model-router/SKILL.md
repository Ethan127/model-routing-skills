---
name: model-router
description: Pick the best (surface, model, version, reasoning-effort) for a task when working with the user's Claude Pro, ChatGPT Plus and Google AI Pro subscriptions. Use it before delegating to a subagent or creating an Omnigent session on Claude, Codex or Antigravity, before choosing a model or effort level, when splitting work across agents, when a quota runs out, or when the user asks "which model should I use for X". It has 30 task categories × Cheap/Default/Smart/SOTA columns, built from Artificial Analysis and Epoch AI benchmarks (snapshot 2026-12-12).
---

# Model router

**Snapshot: 2026-12-12.** Model rankings change monthly. If today is more than ~6 weeks after the
snapshot, or a major model has shipped since, tell the user and suggest running the
`refresh-model-router` skill. Until then, use the table as is.

## How to route a task (do this every time)

1. **Classify** the task into one of the 30 categories below. If it spans several, split it into
   subtasks and route each one (e.g. "research then write" = #19 then #23).
2. **Pick the column:**
   - **Cheap**: bulk or parallel fan-out (≥5 workers), trivial or low-stakes tasks, drafts you will review anyway, and retries of mechanical steps.
   - **Default**: everything else. This is the normal choice.
   - **Smart**: a mistake is expensive, the task is ambiguous or novel, Default already failed once,
     or the user says "be careful", "think hard" or "important".
   - **SOTA**: the user asks for the best, Smart failed, or the stakes are high. Check the cost guard first.
3. **Check the user's personal overrides** in `references/personal-overrides.md`. Where an override
   matches, it wins over the table.
4. **Check pool health** (see "Quota pools"). If the primary tuple's pool is exhausted or near its
   limit, use that column's fallback from `references/categories.md`.
5. **Dispatch** via **Omnigent's native sessions** (see "How to dispatch"), not terminal commands. If you
   are already running in the picked family, prefer your harness's built-in subagent for quick helpers.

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

## The routing table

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
| 9 | `frontend` Frontend, UI, web apps | `CC claude-sonnet-5-5@high` | `CC claude-sonnet-5-5@xhigh` | `CC claude-opus-5-5@max` | `CX gpt-6.3-astra@max` |
| 10 | `terminal-devops` Shell, infra, CI/CD | `AG gemini-4-hydrogen@high` | `AG gemini-4-neon@high` | `AG gemini-4-neon@xhigh` | `AG gemini-4-carbon@high` |
| 11 | `data-sql` SQL, Spark, notebooks, pipelines | `AG gemini-4-hydrogen@medium` | `AG gemini-4-hydrogen@high` | `CX gpt-6.3-astra@high` | `CC claude-fable-5-2@high` † |
| 12 | `ml-research-eng` ML engineering & experiments | `CX gpt-6.1-terra@xhigh` | `CX gpt-6.2-sol@xhigh` | `CX gpt-6.3-astra@xhigh` | `CC claude-fable-5-2@xhigh` † |
| 13 | `architecture` System design & tech planning | `CX gpt-6.2-sol@high` | `CX gpt-6.3-astra@high` | `CX gpt-6.3-astra@max + CC claude-opus-5-5@xhigh` | `CC claude-fable-5-2@max` † |
| 14 | `security` Security review (authorized) | `CX gpt-6.2-sol@high` | `CC claude-opus-5-5@high` | `CC claude-opus-5-5@xhigh` | `CC claude-fable-5-2@max` † |
| 15 | `math` Math & proofs | `CX gpt-6.2-sol@high` | `CX gpt-6.2-sol@max` | `CX gpt-6.3-astra@max` | `CC claude-fable-5-2@max + CX gpt-6.3-astra@max` † |
| 16 | `science` Science & technical reasoning | `CX gpt-6.2-sol@medium` | `CX gpt-6.2-sol@xhigh` | `CX gpt-6.3-astra@xhigh` | `CC claude-fable-5-2@max` † |
| 17 | `professional-domain` Finance, legal, medical, strategy | `AG gemini-4-hydrogen@high` | `AG gemini-4-neon@high` | `AG gemini-4-neon@xhigh` | `CC claude-fable-5-2@max` † |
| 18 | `quick-facts` Closed-book factual answers | `AG gemini-4-hydrogen@medium` | `AG gemini-4-neon@medium` | `CX gpt-6.3-astra@high` | `CC claude-fable-5-2@high` † |
| 19 | `web-research` Web research & reports | `CX gpt-6.2-sol@high` | `CX gpt-6.3-astra@high` | `CG chatgpt-deep-research@- + GA gemini-deep-research@-` | `CC claude-fable-5-2@high` † |
| 20 | `long-docs` Long-context synthesis (100k-1M) | `AG gemini-4-hydrogen@high` | `AG gemini-4-neon@high` | `AG gemini-4-neon@xhigh` | `AG gemini-4-carbon@high` |
| 21 | `doc-extraction` PDF/scan/table/chart extraction | `CX gpt-6.3-astra@low` | `AG gemini-4-neon@high` | `CX gpt-6.3-astra@xhigh` | `AG gemini-4-neon@xhigh + CC claude-fable-5-2@high` † |
| 22 | `image-understanding` Screenshots, diagrams, video in | `AG gemini-4-hydrogen@medium` | `AG gemini-4-neon@medium` | `CX gpt-6.3-astra@high` | `CC claude-fable-5-2@max` † |
| 23 | `longform-writing` Long-form writing & editing | `CC claude-sonnet-5-5@medium` | `CC claude-opus-5-5@high` | `AG gemini-4-neon@xhigh` | `AG gemini-4-carbon@high` |
| 24 | `quick-writing` Emails, summaries, rewrites | `CC claude-haiku-5-5@medium` | `CC claude-sonnet-5-5@medium` | `CC claude-opus-5-5@high` | `AG gemini-4-carbon@high` |
| 25 | `bulk-transform` Classify/extract/JSON at volume | `CX gpt-6-luna@medium` | `CC claude-haiku-5-5@high` | `CX gpt-6.2-sol@medium` | `CX gpt-6.3-astra@medium` |
| 26 | `brainstorm` Ideation & thinking partner | `GA gemini-4-neon@low` | `GA gemini-4-neon@high` | `CC claude-opus-5-5@xhigh` | `CC claude-fable-5-2@high` † |
| 27 | `office-artifacts` Slides, sheets, docs as files | `AG gemini-4-hydrogen@high` | `AG gemini-4-neon@high` | `AG gemini-4-neon@xhigh` | `AG gemini-4-carbon@high` |
| 28 | `computer-use` Browser & desktop automation | `CC claude-sonnet-5-5@high` | `CC claude-opus-5-5@high` | `CC claude-opus-5-5@xhigh` | `CC claude-fable-5-2@high` † |
| 29 | `image-gen` Image generation & editing | `GA nano-banana-3@-` | `CG chatgpt-images-2.6@-` | `CG chatgpt-images-2.6@- + GA nano-banana-3@-` | `CG chatgpt-images-2.6@-` |
| 30 | `video-gen` Video generation | `GA gemini-omni-flash@-` | `FL gemini-omni-flash@-` | `FL gemini-omni-flash@-` | `FL gemini-omni-flash@-` |

The evidence, fallbacks and confidence for every cell are in `references/categories.md`.
Per-tuple scores, token use and quota notes are in `references/tuples.md`.

## Rules that apply everywhere

- **Set effort explicitly.** Claude Code on Pro defaults to Opus 5.5@medium (AA 48). Opus@xhigh
  is AA 58, a bigger jump than switching models. Never leave a Claude model at low or medium for
  reasoning-heavy work: Sonnet 5.5@medium is AA 31.
- **GPT-6.3 Astra is the best value on any of the three plans.** On Codex Plus it gets about the same
  message allowance as GPT-6.2 Sol (18-150 vs 17-180 per 5h) while scoring 5-7 AA points higher at
  medium through max (2 at low) on very few tokens. Prefer it over Sol unless you are rationing Codex messages.
- **Claude's edge is code craft and fidelity**: MirrorCode #1-4, top-3 on WebDev, LMArena Vision #1,
  and Fable leads Remote Labor and SimpleQA. Use it for refactors, frontend, UI and anything
  long-horizon. **Gemini's edge** is terminal work, long context, professional and office deliverables, writing
  preference (LMArena Text #1-3), video in and out, and games and planning.
- **Cross-family checking.** For reviews, verification and high-stakes answers, use a different
  family from the one that produced the work.
- **Facts:** without search, never trust Haiku, Sonnet or Luna for facts (SimpleQA Verified 0.24 and 0.47 for Haiku and Sonnet).
- **Escalate, don't repeat.** If a tuple fails twice on the same task, move one column right
  or switch to the fallback family. Don't retry the same tuple a third time.
- **Batch for quotas.** Subscription limits count messages and sessions, not just tokens. Put many small
  items in one call.

## Cost guard (subscription economics)

The three subscriptions are flat-rate and reimbursed by work, so **tokens inside a plan cost nothing
extra. The scarce resource is each plan's 5-hour and weekly quota.** Optimize for "best result
before a pool runs dry", not for API dollars.

- **† Paid paths need the user's go-ahead for each task** unless `personal-overrides.md` says otherwise:
  - Claude Fable 5.2 on Pro is billed to usage credits ($8 in / $40 out per 1M tokens; about $26 for a max-effort agentic task on AA).
  - Codex credits beyond the Plus allowance.
  - Antigravity "AI Credit Overages". Keep this set to **Never**.

  Check whether work reimburses usage credits as well as subscriptions. If the user declines, use that cell's fallback.
- **Not reachable on these plans:** ChatGPT Pro-only models and the `ultra` effort; Gemini 4 Carbon in the Gemini app (it is
  only in Antigravity on AI Pro); Gemini Deep Think; Sora (discontinued). Never route to them.
- **No API keys.** These subscriptions don't include API usage. Make sure `ANTHROPIC_API_KEY` is **unset**
  when invoking `claude`, or Claude Code bills per token. Don't use Codex or Gemini API keys either.

## Quota pools and balancing

There are four independent pools. Spreading work across them is the biggest throughput win.

| Pool | Holds | Check usage | Typical role |
|---|---|---|---|
| Claude Pro | Opus/Sonnet/Haiku 5.5 in Claude Code and the app | `/usage` in Claude Code | code craft, refactors, frontend, writing |
| ChatGPT Plus | Codex (Astra/Sol/Terra/Luna) and the ChatGPT app | Codex app / TUI status | reasoning, debugging, planning, math, bulk |
| Google AI Pro, Gemini meter | Neon/Carbon/Hydrogen in Antigravity and the Gemini app | `agy usage` | terminal, long context, docs, office, research |
| Google AI Pro, Claude meter | Opus/Sonnet 5.5 (≤ high) **inside Antigravity** | `agy usage` | **overflow for Claude** when Claude Pro runs dry |

- Before a large fan-out (≥5 workers or >1 hour of work), check the pools and spread workers across
  them. Same-tier substitutes are listed in `references/tuples.md` (tiers S/A/B/C/D).
- When a pool reaches about 80% of its 5h window, send new Default/Cheap work to the fallbacks and keep the
  remaining headroom for Smart/SOTA work that needs that pool.

## How to dispatch: Omnigent first

**The user runs agents in Omnigent.** If the `sys_session_create` / `sys_session_send` tools are
available, you are in Omnigent: **use its native sessions for every `CC`, `CX` and `AG` cell. Do not
shell out to `claude -p`, `codex exec` or `agy -p`.** Native sessions appear in the user's session tree,
can be watched and steered, report cost through `sys_session_get_info`, and run in parallel. A shell call
does none of that. Use the terminal commands below only when the Omnigent tools are absent.

### Which mechanism

| Situation | Use |
|---|---|
| Quick in-context helper in **your own** family and harness (scoped read, short exploration, <~5 min) | Your harness's built-in subagent tool (Claude Code's Agent/Task tool with a `model` such as `haiku`, `sonnet` or `opus`). Omnigent's own guidance prefers this for light helpers. |
| Any cell on another surface (`CX` ↔ `CC` ↔ `AG`), a different model or effort than yours, or work that should be visible or durable | `sys_session_create` (agent + `model` + `reasoning_effort`), then `sys_session_send` |
| Long or independent work the user may want to drive themselves | `sys_session_create` with `placement="same_host"`, plus `workspace` and `git.branch_name` for an isolated worktree when several coders edit one repo |
| A two-family panel cell (`A + B`) | Two child sessions, each sent its prompt **in the same response** (parallel `sys_session_send` calls), then merge. For Claude + GPT debate-style panels (#13 architecture, #26 brainstorm) you can also launch the built-in **`debby`** agent. |
| A large coding task that needs delegation plus an independent review (#1 with #4, #7) | The built-in **`polly`** agent (a cross-harness coding orchestrator with a reviewer). Still pass it the tuples from this table. |

### Surface → Omnigent agent and arguments

Look agents up by **name** with `sys_agent_list` (ids below were current on 2026-12-12). Skip any entry with
`available_on_host: false`.

| Cell | Agent name (id) | `model` | `reasoning_effort` |
|---|---|---|---|
| `CC` cells | `claude-native-ui` (`58a1bc5bf0bba6d31ceeb7661f8d751c`) | `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`, `claude-fable-5-2` † | the effort (`low` … `max`) |
| `CX` cells | `codex-native-ui` (`16a06503889b0c3034496821afd41b9e`) | `gpt-6.3-astra`, `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6-luna` | the effort (`low` … `max`) |
| `AG` cells | `antigravity-native-ui` (`db097e89797b66fb7e30699813ae09d2`) | **effort goes in the id**: `gemini-4-neon-high`, `gemini-4-carbon-high`, `gemini-4-hydrogen-medium`, `claude-opus-5-5-high`, … (`agy models` lists them) | omit |

```text
# CX gpt-6.3-astra@high, as a child of the current session
sys_session_create(agent_id=<codex-native-ui>, model="gpt-6.3-astra", reasoning_effort="high",
                   title="impl: <short task>")            -> conversation_id
sys_session_send(session_id=<conversation_id>, args="<self-contained task + acceptance criteria>")
# The result arrives in the inbox: on the "[System: sub-agent ... finished]" notice, call sys_read_inbox.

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
agy --model gemini-4-hydrogen-medium --json-schema schema.json --output-format json -p "TASK"
```

Quota meters still come from the tools themselves: `agy usage` (a read-only shell call is fine in Omnigent),
`/usage` in Claude Code, and Codex's status display.

For human-only surfaces (`CG`, `GA`, `FL`, `CA`), don't try to automate them. Give the user a ready-to-paste
prompt plus the exact app, mode and model to pick, e.g. "ChatGPT → Images" or "Gemini app → Deep Research".

## Files

- `references/categories.md`: per-category scope, evidence, primary and fallback per column, confidence
- `references/tuples.md`: every tuple with AA score, tokens per task, cost proxy, tier, pool and quota notes (generated)
- `references/subscriptions.md`: what each plan includes, surfaces, limits, and what's *not* included
- `references/personal-overrides.md`: the user's own experience, which **wins over the table**
- `references/sources.md`: where each number came from, with dates and known conflicts
- `data/tuples.csv`: source of truth for `tuples.md`; `data/epoch-eci-*.csv`: raw Epoch snapshot

---
name: refresh-model-router
description: Re-run the research behind the model-router skill and update it. Use when a new model, model version or effort level ships; when a subscription plan, quota or included feature changes; when the model-router snapshot is more than ~6 weeks old; or when the user asks to refresh, update or re-benchmark the model routing table. Covers gathering Artificial Analysis and Epoch AI data per (model, version, effort) tuple, re-checking what Claude Pro / ChatGPT Plus / Google AI Pro include, re-deciding all 30 categories × Cheap/Default/Smart/SOTA cells and the fine-grained core-domain ladders (coding, ML research, literature, paper writing), keeping the usage watchdog working, validating, reinstalling the Omnigent agents, and publishing.
---

# Refresh the model router

This skill updates `skills/model-router/` in this repo. The target is the same tables, rebuilt
with current evidence. Don't redesign the categories, subcategories or columns unless the user asks.
The repo lives at the path in the Omnigent agents' AGENTS.md (`.../skills/`); work in that checkout.

**Paths:** `R` = the repo root (the folder containing `skills/`). `MR` = `R/skills/model-router`.
`S` = `R/skills/refresh-model-router/scripts`. Put scratch files in a temp/scratchpad dir, never in the repo.

## Principles (non-negotiable)

1. **Every (model, version, effort) tuple is its own model.** Collect scores per effort level, not
   per model name. "Opus" is not a model; `claude-opus-5-5@xhigh` is. Effort names don't line up across
   families: compare scores, never labels.
2. **Primary sources only for numbers.** The priority order:
   1. Artificial Analysis (AA) Intelligence Index and its per-model pages.
   2. Epoch AI CSVs.
   3. LMArena / arena.ai for preference and media.
   4. Lab-reported numbers, marked as vendor.

   Aggregator and blog sites disagree with each other and with the primary sources, so use them only to *discover* that something new exists.
3. **Dispatch through Omnigent.** The router must tell agents to use Omnigent native sessions
   (`sys_session_create` / `sys_session_send`) for Claude, Codex and Antigravity cells, with terminal commands only as
   a fallback outside Omnigent. Keep that section accurate on every refresh.
4. **Subscription economics, not API prices.** Within a flat-rate plan, tokens are free until a quota
   window runs out. Optimize quality per unit of quota burn, and balance across the four pools:
   - Claude Pro
   - ChatGPT Plus
   - the Google Gemini meter
   - the Google Antigravity Claude meter

   API price × tokens per task (the "cost proxy") is the best available stand-in for burn *within* a pool. Codex's published per-model message ranges trump it for the Plus pool.
5. **Reachability first.** A tuple only goes in a cell if the user's plans can reach it, either inside the
   plan or via paid credits (marked †, SOTA only by default). Verify against official plan pages and the
   local CLIs, not memory.
6. **Keep `personal-overrides.md` intact.** Never delete or reword the user's entries. If one names a
   retired model or a tuple the new data contradicts, flag it to the user and suggest an update.
7. **Keep the refusal-risk rule.** Claude over-flags biology/chemistry, security and some ML (user experience).
   Don't route those to Claude just because a new Claude model tops a benchmark. Re-check only if the
   user reports that a newer Claude model stopped flagging their work.
8. **Record uncertainty.** When sources conflict or a category has no fresh benchmark, say so in
   `categories.md` (confidence line) and in `sources.md` (conflicts). Don't invent numbers.

## Procedure

### 1. Inventory the current state
- Read `MR/SKILL.md`, `MR/references/categories.md`, `MR/data/tuples.csv`, `MR/references/personal-overrides.md`,
  and `CHANGELOG.md`. Note the old snapshot date.
- **Omnigent first.** The user runs agents in Omnigent. Call `sys_agent_list` and record the
  name, agent_id and `available_on_host` for `claude-native-ui`, `codex-native-ui`, `antigravity-native-ui`
  and the built-in orchestrators (`polly`, `debby`), plus any new native agent, e.g. a newly configured harness.
  Call `sys_list_models` too. Update the "How to dispatch: Omnigent first" section of `MR/SKILL.md` if ids,
  agent names or argument conventions changed (e.g. Antigravity takes the effort inside the model id).
- Run the local CLIs. These are ground truth for what is selectable:
  - `claude --version`; `claude --help | grep -E -- '--model|--effort'`
  - `codex --version`; `codex exec --help` (model and effort flags)
  - `agy models`, which lists exact Antigravity ids incl. effort, and `agy usage`, which lists the meters
  - Note any new CLI the user has installed (e.g. a Gemini or Jules CLI) and whether it uses a plan quota.

### 2. Check the plans (what's reachable, how it's metered)
Fetch these pages and update `MR/references/subscriptions.md`. Use a web-fetch agent if you have no fetch tool.
- Claude: https://claude.com/pricing, support.claude.com "What is the Pro plan", "How do usage and
  length limits work", "Use Claude Code with your Pro … plan", "Claude Fable models on your plan",
  and https://code.claude.com/docs/en/model-config. Check which models and efforts Pro includes,
  which need usage credits, and Claude Code's default model and effort.
- OpenAI: https://chatgpt.com/pricing, https://learn.chatgpt.com/codex/models,
  https://learn.chatgpt.com/codex/pricing (**per-model messages per 5h on Plus**), and the help article on the
  ChatGPT model picker. Check Codex models and efforts on Plus, the chat models, images, video and deep research.
- Google: https://gemini.google/subscriptions/, https://one.google.com/about/google-ai-plans/,
  https://antigravity.google/docs/models and /pricing, and support.google.com/gemini/answer/17004136. Check the
  Gemini app models on AI Pro vs Antigravity models, Flow credits, and the image and video models.
- Record model retirements and their dates.

### 3. Gather benchmark data per tuple
1. **AA Intelligence Index:** fetch https://artificialanalysis.ai/leaderboards/models for the
   top ~40. Then, for **every model reachable on the plans** (and every new one), fetch
   `https://artificialanalysis.ai/models/<slug>`. Follow links from the leaderboard if the slug guess fails. For each effort variant, record:
   - Intelligence Index
   - output tokens per task
   - output tok/s
   - $/1M input and output
   - any component scores shown, e.g. FrontierCode-AA and Terminal-Bench
   Also note the index version (v5.1 since Dec 2026; it was v5.0.2). If the version changed, scores across versions are not comparable: re-collect *all* tuples, not just new ones.
2. **AA capability indexes** (homepage: Finance, Strategy, Legal, Healthcare, Engineering, Economics), plus
   AA evaluations pages for GDP.pdf, MMMU-Pro and AA-LCR.
3. **Epoch AI:** run
   `python3 -I S/epoch_rank.py <scratch>/epoch --since <6 months ago>`. It downloads the ECI and per-benchmark
   CSVs and ranks *variants* (`model_version` carries the effort, e.g. `gpt-6.2-astra_max`). Use
   `--match 'regex'` to focus on the plan's models. Copy the new `eci.csv` to `MR/data/epoch-eci-<date>.csv`
   and delete the old snapshot.
4. **LMArena** (https://arena.ai/leaderboard): Text, WebDev, Vision, Search, Text-to-Image, Image Edit,
   Text-to-Video, Image-to-Video. Record the top 5 and the best plan-reachable entry.
5. **Vendor pages** for new models: only fill gaps such as BrowseComp, long-context or vision charts, and mark them vendor.
6. **For the core-domain ladders**, also collect, per tuple where available: AA-Omniscience (accuracy and
   hallucination rate; it decides `lit.verify` and `lit.lookup`), LMArena Expert, Writing/Literature, Creative
   Writing, Life/Physical/Social science, Hard Prompts and WebDev; Epoch WeirdML, PostTrainBench, FrontierSWE,
   MirrorCode, GSO, DTBench, FrontierMath, CritPt; METR time horizons. Look for new literature-QA leaderboards
   (SciArena was retired in Jul 2026; AstaBench didn't load) and ML-agent benchmarks (MLE-bench closed Apr 2026),
   and add any that are current to the relevant subcategory's `evidence`.

### 4. Update the tuple data
- Edit `MR/data/tuples.csv`, with one row per (surface, model, effort). If a tuple is reachable on two
  surfaces with different pools, e.g. Opus in `CC` and in `AG`, give it two rows. Remove retired tuples.
  Keep app features (rows with no `aa_index`) current.
- Run `python3 S/score_tuples.py --snapshot <YYYY-MM-DD>` to regenerate `MR/references/tuples.md`
  (tiers, cost proxy, value). Re-check the tier cut-offs (S ≥62, A 57-61, …) if the index was rescaled:
  keep roughly the same share of tuples in each tier.

### 5. Re-decide every cell
For each of the 30 categories in `categories.md`, use its **Evidence** line as the list of benchmarks that
matter, then:
1. List the reachable tuples with scores on those benchmarks. Where a category has no specific benchmark, use
   the AA index plus the closest proxy. Mostly Epoch runs only max effort, so interpolate a lower effort from
   the AA index-per-effort curve of that model and say so.
2. **SOTA** = the highest-scoring reachable tuple, cost ignored (credits allowed, mark †). Use a two-family
   panel (`A + B`) when the top two are within noise and from different families.
3. **Smart** = the best tuple *inside a plan* (no †). Prefer the one with lower burn when two are within ~2 points.
4. **Default** = the best quality per burn. It should land within ~5 index points or ~5% of the benchmark of
   Smart, at roughly ≤½ its cost proxy or a larger quota allowance. Among near-ties, prefer the pool that is
   least loaded across the other categories' Defaults.
5. **Cheap** = acceptable quality (≥ ~70% of Default on the key benchmark) at the lowest burn, or the largest
   message allowance (e.g. Luna or Terra on Codex, Haiku, Helium).
6. **Fallback** for each cell = the best same-column tuple from a *different pool* (or family).
7. Update the evidence numbers, notes and confidence. Then sync the primary tuples into the `MR/SKILL.md` table.
   Keep the row order and ids. If a category is added or renamed, change both files and the validator still
   has to pass.
8. **Core-domain ladders** (`MR/data/domains.json`). For each subcategory with its own `ladder`, rebuild
   the rungs from the same evidence, cheapest-adequate first: each rung must be a clear step up in quality on
   that subcategory's benchmarks (or a big drop in burn at equal quality), the `||` fallback is the
   best same-quality tuple from a **different pool**, and only the top rung may be paid (claude-fable).
   Keep `floors` meaning "the cheapest rung that reliably handles routine / hard / frontier work"; move a floor only
   when the evidence says a tuple got better or worse at that difficulty. Subcategories with `ladder_ref`
   reuse another ladder, so check that the reference still makes sense. Then run
   `python3 S/build_domains.py`, which regenerates `MR/references/domains/*.md` and the index in `MR/SKILL.md`
   (Cheap = floor, Default = floor+1, Smart = floor+2, SOTA = top rung; Default and Smart never pay; routine SOTA never pays).
   Never hand-edit the generated files.
9. **Handoff table** in `MR/SKILL.md` ("Usage watchdog"): the successor for each pool should be the best
   same-tier tuple on another pool. Update it if the tiers moved.
10. Check the global rules in `MR/SKILL.md` ("best value", "Claude's edge / Gemini's edge", the Claude Code
   default effort) and rewrite any that the new data no longer supports.

### 6. Validate
- `python3 S/validate_router.py` must print `OK`. It checks that every cell tuple (general table, categories
  and domain grids) exists in `tuples.csv`, that SKILL.md and categories.md list the same 30 categories, and
  that the domain grids are up to date with `domains.json`.
- Run `python3 MR/scripts/check_usage.py`. Every pool should report numbers. Claude's comes from Omnigent's
  per-session Claude Code status capture (`<tmp>/omnigent-*/claude-native/*/context_raw.json`, `rate_limits`). If a vendor changed its usage output (the `agy usage` columns, or the Codex `rate_limits` event in
  rollout logs), fix the parser. Window lengths are read from the data (`window_minutes`, or names like `five_hour`, `Weekly`), so a new or
  changed window should just work. Confirm each window shows a sensible `length_min` in `--json`, and teach
  `length_from_name` any new naming.
- Check `check_usage.py --claude-pick` prints a meter. If Antigravity changes which Claude models or efforts it
  offers, update model-router's "Two meters for Claude" section (and the AG tuples). If the `ag-claude` meter
  gains GPT models in `agy models`, add them as AG tuples: they draw on the same meter.
- Spot-check reachability: every `AG` tuple must appear in `agy models`. Every `CX` model must be listed on
  learn.chatgpt.com/codex/models for Plus. No `CC` non-† cell may use a credits-only model.
- Do a quick live smoke test of 1-2 changed tuples per surface with a trivial prompt (e.g. "reply OK"), and stop
  if a model id is rejected. **In Omnigent, test the way agents will dispatch:**
  `sys_session_create(agent_id, model, reasoning_effort)` then `sys_session_send`. Confirm that the
  `sys_session_get_info` model and effort match, then `sys_session_close` the test sessions. Use the CLIs only
  outside Omnigent. **Ask the user first if the test would use paid credits.**
- Review `personal-overrides.md` against the new data and list any conflicts for the user.

### 7. Reinstall in Omnigent
The Omnigent agents (`claude-routed`, `codex-routed`, `antigravity-routed`) carry **copies** of the skills,
so run `python3 R/omnigent/install.py` after any change under `skills/` or `omnigent/`. It re-adds the three
agents in place. If Omnigent added a new native harness the user uses, add it to `AGENTS` in `install.py`. If
Omnigent's built-in `*-native-ui` spec changed (terminals, spawn, os_env), mirror the change there. Then
check with `sys_agent_list` that all three are listed and `available_on_host`.

### 8. Publish
- Update the snapshot date in `MR/SKILL.md` (the header line and the description), `tuples.md` (via the script),
  `categories.md` and `sources.md`.
- Add a `CHANGELOG.md` entry covering new or retired tuples, every cell that changed (old → new, with a one-line
  reason), and conflicts and open questions.
- Commit on a branch and open a PR (or push, if the user prefers). Summarize the biggest changes for the
  user in 5-10 bullets, including which defaults moved between pools.

## Shortcuts for small updates

- **One new model or version:** run steps 1-2 only for its provider and step 3 only for that model's tuples plus
  its direct competitors. Then do step 5 only for categories whose Evidence benchmarks it scores in the top 3
  on, plus the domain ladders that use its family, then 6-8.
- **Plan or quota change only:** do steps 2, 5 (reachability and Default/Cheap/fallback only, plus ladders and the handoff table), 6, 7 and 8.
- **User adds personal experience:** append it to `personal-overrides.md` in the documented format with the
  date. Re-check whether it should change a table cell, and ask the user which they want: a table change or an override only.

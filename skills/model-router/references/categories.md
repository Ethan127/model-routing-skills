# Category breakdown (snapshot 2026-12-18; AA Intelligence Index v5.1)

For each of the 30 categories: what it covers, the evidence behind the picks, and a **primary**
and a **fallback** tuple per column. The fallback is in a *different quota pool* where possible,
so you can keep working when the primary pool is exhausted. † = paid usage credits (see the cost
guard in SKILL.md). Tuples are `SURFACE model@effort`; surfaces are defined in SKILL.md.

Benchmark abbreviations: **AA** = Artificial Analysis Intelligence Index v5.0.2 (per effort, see
`tuples.md`); **TB4.1** = Terminal-Bench 4.1 (AA); **FC** = FrontierCode-AA 2.0; **FSWE** =
FrontierSWE (Epoch); **MC** = MirrorCode (Epoch); **FM** = FrontierMath (Epoch); **WD** =
LMArena WebDev; **Text** = LMArena Text; **SQA** = SimpleQA Verified (Epoch); **RLI** = Remote
Labor Index (Epoch). Scores marked "vendor" are lab-reported and less trustworthy than AA/Epoch.

---

## A. Agentic engineering

### 1. `orchestrate` — Agent orchestration & task decomposition
Lead agent that plans, splits work, delegates to workers, integrates results, decides when done.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.2-sol@medium` | `AG gemini-helium@high` |
| Default | `CX gpt-6.3-astra@high` | `CC claude-opus-5-5@xhigh` |
| Smart | `CX gpt-6.3-astra@xhigh` | `CC claude-opus-5-5@max` |
| SOTA | `CC claude-fable-5-2@max` † | `CX gpt-6.3-astra@max` |

Evidence: AA puts GPT-6.3 Astra@high at 61 using 14k output tokens per task. Opus 5.5@xhigh scores 58 using 103k. RLI, the closest measure of long-horizon real work: Fable 5.2 0.412, then a big gap to Opus 5.5 at 0.212, GPT-6 Astra 0.208 and Gemini 4 Carbon 0.200. On APEX-Agents, Gemini 4 Carbon (0.842) and Neon (0.829) lead.
Notes: if you are *already* the lead agent in a Claude Code session, stay there; don't hand
orchestration to another CLI. Raise your own effort to xhigh for hard plans, and use this table for what you
delegate. Confidence: medium (GPT-6.3 Astra: #1 Epoch ECI 174.7 and #2 LMArena Agent Arena, but no RLI score yet).

### 2. `subagent-worker` — Delegated, well-specified subtasks
A worker given a clear spec ("implement this function", "rename X across these files", "summarize these 5 files").

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.1-terra@high` | `CC claude-haiku-5-5@high` |
| Default | `CX gpt-6.2-sol@high` | `AG gemini-helium@high` |
| Smart | `CX gpt-6.3-astra@high` | `AG gemini-4-neon@high` |
| SOTA | `CX gpt-6.3-astra@xhigh` | `CC claude-fable-5-2@high` † |

Evidence: AA by effort. GPT-6.2 Sol@high scores 55 using 20k tokens, and Codex on Plus allows 17-180 Sol messages per 5h. Hydrogen@high scores 51 at about 190 tok/s and is the default executor in Antigravity's Orchestrator. Terra@high scores 43 with a larger message allowance (35-285 per 5h). Haiku 5.5 tops out at 37, even at max.
Notes: for very short tasks (<~3 min) when you are in Claude Code, an in-harness `CC` subagent
beats shelling out (no cold start, shared context); use `CC claude-sonnet-5-5@high` there.

### 3. `codebase-explore` — Read-only codebase search & Q&A
"Where is X handled?", "How does auth flow work?", mapping a repo before a change.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CC claude-haiku-5-5@medium` | `AG gemini-helium@medium` |
| Default | `CX gpt-6.2-sol@medium` | `AG gemini-helium@high` |
| Smart | `CX gpt-6.3-astra@medium` | `CC claude-opus-5-5@high` |
| SOTA | `CX gpt-6.3-astra@high` | `CC claude-fable-5-2@medium` † |

Evidence: no exploration-specific benchmark. Picks are general AA intelligence per token, because exploration
is read-heavy and low-stakes. Run Codex with `-s read-only`. In Claude Code, the built-in Explore
subagent with `model: haiku` is the zero-friction cheap option.

### 4. `code-implement` — Feature implementation (multi-file)
Writing new functionality in an existing codebase, end to end, with tests passing.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.2-sol@medium` | `AG gemini-helium@high` |
| Default | `CC claude-sonnet-5-5@xhigh` | `CX gpt-6.3-astra@high` |
| Smart | `CX gpt-6.3-astra@xhigh` | `CC claude-opus-5-5@xhigh` |
| SOTA | `CC claude-fable-5-2@xhigh` † | `CX gpt-6.3-astra@max` |

Evidence:
- FC: Fable 48.8, Astra 48.1, Opus 46.9, Sol 44.4, Neon 44.4, Terra 42.1, Sonnet 41.9.
- FSWE: Fable 5.2 0.699, GPT-6 Astra 0.655, Neon 0.624, Opus 0.623, Sonnet 0.619.
- TB4.1: Sonnet 65.2.
- MC: Fable 0.989, Sonnet 0.978, Opus 0.956. The best GPT scores 0.767.

Sonnet 5.5's general AA score understates it: on agentic coding it matches Opus at half the Claude-pool burn. Fable@xhigh matches Fable@max on AA (62 vs 65 overall) at about 60% of the tokens.

### 5. `code-refactor` — Large refactors, migrations, ports
Behaviour-preserving change across many files: framework upgrades, language ports, API migrations.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CC claude-sonnet-5-5@high` | `CX gpt-6.2-sol@high` |
| Default | `CC claude-sonnet-5-5@xhigh` | `AG claude-sonnet-5-5@high` |
| Smart | `CC claude-opus-5-5@xhigh` | `CX gpt-6.3-astra@xhigh` |
| SOTA | `CC claude-fable-5-2@max` † | `CC claude-opus-5-5@max` |

Evidence: MC, which re-implements a program to match its behaviour, is the closest benchmark. Claude
takes #1 through #4 there: Fable 0.989, Sonnet 0.978, Opus 0.956, Fable 5.1 0.933. The best GPT is 6.1 Terra at 0.767, and 6.2 Astra scores 0.678. On GSO-Bench, an older run, Claude Fable 5.1 was also top. This is the
strongest Claude-family signal in the data.

### 6. `debug` — Debugging & root-cause analysis
Failing tests, prod incidents, flaky behaviour, "why is this slow".

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.2-sol@high` | `AG gemini-helium@high` |
| Default | `CX gpt-6.3-astra@high` | `CC claude-opus-5-5@xhigh` |
| Smart | `CX gpt-6.3-astra@max` | `AG gemini-4-neon@xhigh` |
| SOTA | `CC claude-fable-5-2@max` † | `CX gpt-6.3-astra@max` |

Evidence: debugging is mostly reasoning plus terminal work. On AA, Astra@max scores 64 using 45k tokens. On TB4.1, Astra scores 63.6 and Neon 65.2. On FSWE, Fable leads.
Notes: if Default fails once, escalate to Smart *in a different family* rather than retrying the same tuple.

### 7. `code-review` — Code review / bug finding in diffs
PR review, pre-merge audits, "find bugs in this change".

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.2-sol@high` | `AG gemini-helium@high` |
| Default | `CX gpt-6.3-astra@high` | `CC claude-opus-5-5@xhigh` |
| Smart | `CC claude-opus-5-5@xhigh + CX gpt-6.3-astra@xhigh` | `AG gemini-4-neon@xhigh` |
| SOTA | `CC claude-fable-5-2@max` † | `CC claude-opus-5-5@xhigh + CX gpt-6.3-astra@xhigh` |

Rule: **review with a different family than the author.** If Claude wrote it, swap a `CC` pick for
the same-column `CX` or `AG` tuple, and vice versa. Smart is a two-family panel: union the findings,
then verify each one. `codex exec review` reviews the current repo diff directly.
Confidence: medium. There is no clean public review benchmark; the picks rest on reasoning (AA) and FSWE/MC.

### 8. `tests` — Test writing & coverage
Unit and integration tests, fixtures, property tests, test refactors.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.1-terra@high` | `CC claude-haiku-5-5@xhigh` |
| Default | `CC claude-sonnet-5-5@high` | `CX gpt-6.2-sol@high` |
| Smart | `CX gpt-6.3-astra@high` | `CC claude-opus-5-5@xhigh` |
| SOTA | `CC claude-fable-5-2@high` † | `CX gpt-6.3-astra@xhigh` |

Evidence: same coding signals as #4. Tests are lower-stakes and well-specified, so each column sits one notch cheaper than in #4.

### 9. `frontend` — Frontend, UI & web apps
React/HTML/CSS, components, styling, visual polish, small web apps.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CC claude-sonnet-5-5@high` | `AG claude-sonnet-5-5@high` |
| Default | `CC claude-sonnet-5-5@xhigh` | `CX gpt-6.3-astra@high` |
| Smart | `CX gpt-6.3-astra@xhigh` | `CC claude-opus-5-5@max` |
| SOTA | `CX gpt-6.3-astra@max` | `CC claude-opus-5-5@max` |

Evidence: WD (Dec 18) ranks GPT-6.3 Astra Max 1942, Opus 5.5 Max 1819, Fable 5.2 xHigh 1818, GPT-6.2 Astra Max 1777, Sonnet 5.5 xHigh 1771 and Helium xHigh 1755. Astra's lead grew from 12 to 123 points, so it takes Smart (was Opus@max). Sonnet keeps Cheap/Default: cheap, and Claude's UI craft at lower effort has no newer counter-evidence.

### 10. `terminal-devops` — Shell, infra, CI/CD, DevOps
Shell scripting, Docker/K8s, CI pipelines, cloud CLIs, environment setup, sysadmin.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `AG gemini-helium@high` | `CX gpt-6.2-sol@high` |
| Default | `AG gemini-4-neon@high` | `CX gpt-6.3-astra@high` |
| Smart | `CX gpt-6.3-astra@xhigh` | `AG gemini-4-neon@xhigh` |
| SOTA | `CX gpt-6.3-astra@xhigh + AG gemini-4-carbon@high` | `AG gemini-4-neon@xhigh` |

Evidence: TB4.1 per effort (AA v5.1) ranks Astra@xhigh 66.7 (24k tokens), Astra@max and Carbon@high 66.2 (134k tokens), Sonnet@max and Neon@xhigh 65.2, Astra@high 64.1, Neon@high 63.6, Helium@xhigh 61.6, Helium@high and Sol@high 58.1. Sonnet@xhigh scores only 56.6 (the old 65.2 was its max effort), so it no longer backs up Default. Neon keeps Default to spare the Codex pool; Astra and Carbon tie at the top, so SOTA is a panel.

### 11. `data-sql` — Data engineering, SQL, Spark, notebooks
SQL, PySpark/Databricks, dataframes, pipelines, data cleaning, exploratory analysis.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `AG gemini-helium@medium` | `CX gpt-6.1-terra@high` |
| Default | `AG gemini-helium@high` | `CX gpt-6.2-sol@high` |
| Smart | `CX gpt-6.3-astra@high` | `AG gemini-4-neon@high` |
| SOTA | `CC claude-fable-5-2@high` † | `CX gpt-6.3-astra@xhigh` |

Evidence: on Epoch's DTBench, Hydrogen@high, Fable 5.2 and Neon@high tie at 0.987 (Helium, its successor at the same price and higher AA score at every effort, is not on DTBench yet), ahead of Opus@max (0.982) and 6.2 Astra@xhigh (0.960). Hydrogen gets there cheaply and fast. Beyond that, the general coding signals from #4 apply.
Confidence: medium. DTBench is near saturation.

### 12. `ml-research-eng` — ML engineering & experiments
Training loops, eval harnesses, debugging models, post-training, research code.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.1-terra@xhigh` | `AG gemini-helium@xhigh` |
| Default | `CX gpt-6.2-sol@xhigh` | `CC claude-opus-5-5@xhigh` |
| Smart | `CX gpt-6.3-astra@xhigh` | `CC claude-opus-5-5@xhigh` |
| SOTA | `CC claude-fable-5-2@xhigh` † | `CX gpt-6.3-astra@max` |

Evidence:
- WeirdML v3 (Epoch): Fable@xhigh 0.725, a big lead. GPT-6 Astra@xhigh 0.601, 6.1 Sol@xhigh 0.562, Opus@xhigh 0.554, Argon 0.460, Terra@xhigh 0.449, Sonnet@xhigh 0.411.
- PostTrainBench: all frontier models tie at about 0.44.

### 13. `architecture` — System design & technical planning
Design docs, trade-off analysis, API design, migration plans, "how should we build X".

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.2-sol@high` | `AG gemini-4-neon@medium` |
| Default | `CX gpt-6.3-astra@high` | `AG gemini-4-neon@high` |
| Smart | `CX gpt-6.3-astra@max + CC claude-opus-5-5@xhigh` | `AG gemini-4-neon@xhigh` |
| SOTA | `CC claude-fable-5-2@max` † | `CX gpt-6.3-astra@max` |

Evidence: general reasoning (AA, ECI). Smart is a two-family panel: diverse opinions catch more
design flaws than one deeper run.

### 14. `security` — Security review & vulnerability analysis
Threat modelling, auditing code for vulnerabilities, CTF-style analysis (authorized work only).

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.2-sol@high` | `AG gemini-helium@high` |
| Default | `CX gpt-6.3-astra@high` | `AG gemini-4-neon@high` |
| Smart | `CX gpt-6.3-astra@xhigh` | `AG gemini-4-neon@xhigh` |
| SOTA | `CX gpt-6.3-astra@max + AG gemini-4-neon@xhigh` | `CX gpt-6.3-astra@max` |

**No Claude in this category (refusal risk, user experience 2026-12-12):** Claude, especially Fable and Opus,
flags security work far more often than GPT or Gemini, even authorized or defensive work. Before that, the cells were
Opus@high / Opus@xhigh / Fable@max.

Evidence: **weak.** The only per-model data is from 2025-era runs: Cybench (Claude led, Opus 4.6 0.93) and ExploitBench (GPT-5.5 led). AA's new Cyber Index showed no values when fetched. Confidence: low. This category is a prime candidate for your personal override.

## B. Reasoning

### 15. `math` — Mathematics & quantitative proofs
Competition/research math, proofs, derivations, quantitative modelling.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.2-sol@high` | `AG gemini-helium@xhigh` |
| Default | `CX gpt-6.2-sol@max` | `AG gemini-4-neon@high` |
| Smart | `CX gpt-6.3-astra@max` | `AG gemini-4-neon@xhigh` |
| SOTA | `CC claude-fable-5-2@max + CX gpt-6.3-astra@max` † | `CX gpt-6.3-astra@max` |

Evidence:
- FM Tiers 1-3: Fable 5.2 1.00, GPT-6 Astra and 6.1 Sol 0.986, 6.2 Astra and 6.2 Sol 0.975, Neon 0.960, Opus 0.960.
- FM Tier 4: 6.2 Astra, Fable 5.2 and 6.1 Sol 1.00; Neon 0.976; 6.2 Sol, Carbon and Opus about 0.95; Hydrogen 0.878.
- GPT-6.2 Sol@max reaches Tier-4 0.951 at a cost proxy of about $0.40 per task, the best math value anywhere.
- SOTA runs two families and checks that they agree.

For humans in chat, use `CG gpt-6.2-sol@high` ("GPT-6.2 Thinking").

### 16. `science` — Science & technical reasoning
Physics, chemistry, biology and engineering reasoning, paper-level technical questions.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.2-sol@medium` | `AG gemini-helium@high` |
| Default | `CX gpt-6.2-sol@xhigh` | `AG gemini-4-neon@high` |
| Smart | `CX gpt-6.3-astra@xhigh` | `AG gemini-4-carbon@high` |
| SOTA | `CC claude-fable-5-2@max` † | `CX gpt-6.3-astra@max` |

Evidence:
- GPQA Diamond is saturated: every frontier model scores 0.98-0.998.
- CritPt v2: Fable 5.2 0.863, GPT-6 Astra@medium 0.840, 6.2 Astra 0.837, Carbon 0.823, Opus 0.817, Hydrogen 0.806, 6.2 Sol 0.786.
- AA Engineering index: Fable 73, Neon 67, Carbon 65, Opus 65.

### 17. `professional-domain` — Finance, legal, medical, economics, strategy & ops
Professional analysis: financial models, contract review, medical literature, policy and economics questions, business strategy.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `AG gemini-helium@high` | `CX gpt-6.2-sol@high` |
| Default | `AG gemini-4-neon@high` | `CX gpt-6.3-astra@high` |
| Smart | `AG gemini-4-neon@xhigh` | `CC claude-opus-5-5@max` |
| SOTA | `CC claude-fable-5-2@max` † | `AG gemini-4-neon@xhigh` |

Evidence:
- AA capability indexes (rank and score):
  - Fable 5.2: #1 in Strategy, Healthcare, Engineering and Economics; #2 in Finance and Legal.
  - Gemini 4 Neon: #1 in Finance (65) and Legal (64); #2 in the rest.
  - Carbon and Opus: #3-4. Hydrogen@xhigh: #5-8. GPT-6.3 Astra@max (v5.1): Finance #3, Strategy #3, Legal #4, Healthcare #3, Engineering #2, Economics #2. Helium@xhigh would sit about #3-4 (not on the homepage tables).
- APEX-Agents (Epoch): Carbon 0.842, Neon 0.829.

For humans in the app, use `GA gemini-4-neon@high`. Not a substitute for a licensed professional.

## C. Research & knowledge

### 18. `quick-facts` — Factual lookups (closed-book)
Short questions answered from model knowledge, without browsing.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `AG gemini-4-hydrogen@medium` | `CX gpt-6.2-sol@low` |
| Default | `AG gemini-4-neon@medium` | `CX gpt-6.3-astra@medium` |
| Smart | `CX gpt-6.3-astra@high` | `AG gemini-4-carbon@high` |
| SOTA | `CC claude-fable-5-2@high` † | `CX gpt-6.3-astra@high` |

Evidence: on SQA, Fable 5.2 scores 0.94, then 6.2 Astra 0.785, Carbon 0.777, 6.3 Astra 0.764, Neon 0.752, Opus 0.722, Hydrogen 0.709, 6.2 Sol 0.708, Sonnet 0.465 and Haiku 0.238. Fable is in a class of its own.
Hydrogen stays in Cheap rather than Helium: Helium@medium hallucinates more on AA-Omniscience (19.9% vs 12.5%).
**Rule: never use Haiku, Sonnet or Luna for closed-book facts.** If the fact matters, turn on search, which moves the task to #19.

### 19. `web-research` — Web research & research reports
Multi-source web research, competitive/market scans, literature reviews, cited reports.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.2-sol@high` | `AG gemini-4-neon@medium` |
| Default | `CX gpt-6.3-astra@high` | `CC claude-opus-5-5@high` |
| Smart | `CG chatgpt-deep-research@- + GA gemini-deep-research@-` | `CA claude-research@-` |
| SOTA | `CC claude-fable-5-2@high` † | `CG chatgpt-deep-research@- + GA gemini-deep-research@-` |

Evidence: vendor-reported only, so treat with caution.
- BrowseComp (OpenAI): GPT-6 Astra 91.5, Claude Opus 5 90.8, Fable 5 87.4.
- WANDR (Anthropic): Fable 5.2 82.1, Opus 5.5 72.3.
- LMArena Search: GPT-5.6 Sol is the top model reachable on these subscriptions.

Agent-runnable cells use the CLI with web search on: the user's Codex config already sets `web_search = "live"`, and Claude Code has WebSearch. The Smart cell is human-triggered: run both deep-research products and merge them, because they find different sources. Confidence: medium-low.

### 20. `long-docs` — Long-document & large-context synthesis
Reading 100k-1M tokens (books, big specs, many files, transcripts) and reasoning across them.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `AG gemini-helium@high` | `CX gpt-6.2-sol@high` |
| Default | `AG gemini-4-neon@high` | `CX gpt-6.3-astra@high` |
| Smart | `AG gemini-4-neon@xhigh` | `CX gpt-6.3-astra@xhigh` |
| SOTA | `AG gemini-4-carbon@high` | `AG gemini-4-neon@xhigh` |

Evidence: vendor-reported.
- GraphWalks BFS at 256K-1M (Google): Carbon 96.2, Neon 95.2, GPT-6 Astra 71.8, Opus 66.8.
- MRCR v2 8-needle at 512K-1M (OpenAI, OpenAI models only): GPT-6 Astra 96.3.

All tuples here have 1M context. For a human working over a fixed corpus, use `GA gemini-notebook@-`.

### 21. `doc-extraction` — PDF, scan, table & chart extraction
Turning PDFs, scans, invoices, tables and charts into structured data or faithful text.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6.3-astra@low` | `AG gemini-helium@medium` |
| Default | `AG gemini-4-neon@high` | `CX gpt-6.3-astra@medium` |
| Smart | `CX gpt-6.3-astra@xhigh` | `AG gemini-4-neon@xhigh` |
| SOTA | `AG gemini-4-neon@xhigh + CC claude-fable-5-2@high` † | `AG gemini-4-neon@xhigh` |

Evidence:
- AA GDP.pdf all-pass: Neon@high 33.4, **GPT-6.3 Astra@low 33.4**, Astra@xhigh 33.2. Low effort is enough here.
- Chartography (vendor): Neon 73.5, Fable 73.4, Carbon 72.5, GPT-6 Astra 71.0, Opus 64.4.
- MMMU-Pro (AA): 6.2 Astra 89, Carbon 89, 6.3 Astra 88.

The SOTA panel extracts twice and diffs the results.

### 22. `image-understanding` — Screenshots, diagrams, photos, UI & video input
Reading screenshots, UI mocks, whiteboard photos, diagrams, plots; also video understanding.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `AG gemini-helium@medium` | `CC claude-haiku-5-5@high` |
| Default | `AG gemini-4-neon@medium` | `CX gpt-6.3-astra@medium` |
| Smart | `CX gpt-6.3-astra@high` | `CC claude-opus-5-5@high` |
| SOTA | `CC claude-fable-5-2@max` † | `AG gemini-4-neon@xhigh` |

Evidence: LMArena Vision ranks Claude Fable 5 1309 and Fable 5.2 Max 1302 first and second, with older Opus models next. MMMU-Pro, as in #21. LVBench (Google-reported): Neon 89.
**Video input: use Gemini (Neon in Antigravity or the Gemini app) in every column.** It is the only family here with first-class video input and a strong video score.

## D. Writing & data

### 23. `longform-writing` — Long-form writing & editing
Essays, docs, blog posts, narratives, substantial edits for voice and structure.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CC claude-sonnet-5-5@medium` | `AG gemini-helium@high` |
| Default | `CC claude-opus-5-5@high` | `AG gemini-4-neon@high` |
| Smart | `AG gemini-4-neon@xhigh` | `AG claude-opus-5-5@high` |
| SOTA | `AG gemini-4-carbon@high` | `CC claude-fable-5-2@high` † |

Evidence: Text (human preference, Nov 22) ranks Carbon@high 1527, Argon@high 1520, Neon@xhigh 1512, Muse Wonder 1512 and Opus 5.5@high 1507. Fable 5.2 is not yet ranked there.
Style is personal: **this category should follow the user's personal override when one exists.**

### 24. `quick-writing` — Emails, messages, summaries, rewrites
Short professional writing: emails, Slack replies, meeting summaries, tightening a paragraph.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CC claude-haiku-5-5@medium` | `CX gpt-6-luna@medium` |
| Default | `CC claude-sonnet-5-5@medium` | `GA gemini-4-neon@low` |
| Smart | `CC claude-opus-5-5@high` | `AG gemini-4-neon@high` |
| SOTA | `AG gemini-4-carbon@high` | `CC claude-opus-5-5@xhigh` |

Evidence: Text (preference). Outputs are short, so even Smart is cheap. Confidence: medium-low,
and it is preference-driven.

### 25. `bulk-transform` — Classification, extraction & JSON at volume
Hundreds to thousands of items: labelling, entity extraction, normalization, schema mapping.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CX gpt-6-luna@medium` | `CC claude-haiku-5-5@medium` |
| Default | `CC claude-haiku-5-5@high` | `CX gpt-6-luna@high` |
| Smart | `CX gpt-6.2-sol@medium` | `AG gemini-helium@medium` |
| SOTA | `CX gpt-6.3-astra@medium` | `AG gemini-4-neon@medium` |

Subscription quotas count *messages*, so **batch 50-200 items per call.** GPT-6 Luna has the largest
allowance (350-3,000 per 5h). Enforce the schema with `codex exec --output-schema FILE` or
`agy --json-schema FILE -p`. Spot-check about 5% of the outputs with the Smart tuple. If the spot-check disagrees, rerun the whole set one column up.

### 26. `brainstorm` — Ideation, thinking partner, conversation
Open-ended ideation, rubber-ducking, exploring options, conversational help.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `GA gemini-4-neon@low` | `CG gpt-6.2-sol@medium` |
| Default | `GA gemini-4-neon@high` | `CC claude-opus-5-5@high` |
| Smart | `CC claude-opus-5-5@xhigh` | `AG gemini-4-carbon@high` |
| SOTA | `CC claude-fable-5-2@high` † | `AG gemini-4-carbon@high` |

Evidence: Text (preference). SimpleBench (common-sense trick questions): Fable 0.939, Neon 0.933, Carbon 0.911, Opus 0.861, 6.2 Sol 0.639.

### 27. `office-artifacts` — Slides, spreadsheets, documents as files
Producing finished deliverables: decks, models in spreadsheets, formatted reports.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `AG gemini-helium@high` | `CC claude-sonnet-5-5@high` |
| Default | `AG gemini-4-neon@high` | `CC claude-sonnet-5-5@xhigh` |
| Smart | `AG gemini-4-neon@xhigh` | `CC claude-opus-5-5@xhigh` |
| SOTA | `AG gemini-4-carbon@high` | `CC claude-fable-5-2@high` † |

Evidence: APEX-Agents (professional deliverables, Epoch) ranks Carbon 0.842, Neon 0.829, Argon 0.824, Fable 5.2 0.801, Hydrogen 0.780, Sonnet 0.755, Opus 0.735 and 6.2 Astra 0.722.
Tooling caveat: if you need a real .xlsx/.pptx/.docx and only one harness has the file tooling installed, the tooling wins. Claude Code has the docx/xlsx/pptx skills, and Codex has the documents, spreadsheets and pdf plugins enabled.

## E. Action & media

### 28. `computer-use` — Browser & desktop automation
Driving a browser or desktop apps: forms, web apps without APIs, GUI testing.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `CC claude-sonnet-5-5@high` | `AG claude-sonnet-5-5@high` |
| Default | `CC claude-opus-5-5@high` | `CX gpt-6.2-sol@high` |
| Smart | `CC claude-opus-5-5@xhigh` | `CX gpt-6.3-astra@high` |
| SOTA | `CC claude-fable-5-2@high` † | `CX gpt-6.3-astra@xhigh` |

Evidence: **weak and stale.** The newest OSWorld 2.0 numbers are previous-generation: Claude Opus 5 0.314, GPT-5.6 Sol 0.273. RLI favours Fable 5.2 (0.412). Claude Code's computer-use/Chrome tools, Codex's computer-use plugin and
Antigravity's browser agent all work. Confidence: low.

### 29. `image-gen` — Image generation & editing
Creating or editing images: illustrations, mockups, diagrams, photo edits.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `GA nano-banana-3@-` | `CG chatgpt-images-2.6@-` |
| Default | `CG chatgpt-images-2.6@-` | `GA nano-banana-3@-` |
| Smart | `CG chatgpt-images-2.6@- + GA nano-banana-3@-` | `CG chatgpt-images-2.6@-` |
| SOTA | `CG chatgpt-images-2.6@-` | `GA nano-banana-3@-` |

Evidence:
- AA Text-to-Image: GPT Image 2.6 Sunburst 1266 is #1; Nano Banana 3 1212 is #5, at about 1/6 the API price.
- LMArena image: GPT-Image-2.5/2.6 hold the top 3.
- LMArena single-image edit: Nano Banana 3 1480 is roughly level with GPT-Image-2.6 (1481).

For edits, Nano Banana 3 is an equal Default. Claude Pro has no image generation. These are human-in-app surfaces; agents should hand over a ready prompt.

### 30. `video-gen` — Video generation
Text-to-video, image-to-video, short clips with audio.

| Column | Primary | Fallback |
|---|---|---|
| Cheap | `GA gemini-omni-flash@-` | none |
| Default | `FL gemini-omni-flash@-` | `GA gemini-omni-flash@-` |
| Smart | `FL gemini-omni-flash@-` | `GA gemini-omni-flash@-` |
| SOTA | `FL gemini-omni-flash@-` | `GA gemini-omni-flash@-` |

Evidence: LMArena Text-to-Video ranks Gemini Omni 1.2 Flash 1541, Omni 1.1 Flash 1514 and Omni Flash 1511 as #1-#3, ahead of Kling 4.0 (1505). Image-to-Video is also #1. Google AI Pro is the only subscription here with video: Sora was discontinued in April 2026 and Claude has none.
Column differences are about *process*, not the model:
- Cheap: one take in the Gemini app.
- Default: Google Flow, which has 1,000 credits a month on AI Pro.
- Smart: several takes, plus image-to-video from a `GA nano-banana-3@-` keyframe.
- SOTA: the newest Omni version Flow offers, with the most takes.

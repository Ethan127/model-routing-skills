# Sources (snapshot 2026-12-12)

Primary sources come first. Aggregator sites (modelcap, benchleader, aisocratic etc.) were **not** used
for numbers, because they disagreed with each other and with the primary pages.

## Benchmarks (primary)

| Source | What was used | Notes |
|---|---|---|
| Artificial Analysis leaderboard: https://artificialanalysis.ai/leaderboards/models | Intelligence Index v5.0.2 (9 evals: AA-Briefcase, AutomationBench-AA, Terminal-Bench 4.1, FrontierCode-AA 2.0, AA-Omniscience, GDP.pdf, HLE-Diamond, CritPt v2, Terminal-Bench-Science), cost/time per task | page shows no update date |
| AA model pages: https://artificialanalysis.ai/models/{claude-fable-5-2, claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5, gpt-6-3-astra, gpt-6-2-sol, gpt-6-1-terra, gpt-6-luna, gemini-4-neon, gemini-4-carbon, gemini-4-hydrogen, gemini-4-argon} | **per-effort** index, output tokens/task, speed, price, FrontierCode and TB4.1 component scores | the source for `data/tuples.csv` |
| AA homepage capability indexes | Finance, Strategy, Legal, Healthcare, Engineering, Economics ranks | 15 models; GPT-6.3 Astra not yet included |
| AA evaluations: GDP.pdf, MMMU-Pro, AA-LCR | doc and vision signals | |
| AA media arenas: text-to-image, image editing, text-to-video, speech-to-text | image/video leaders | most AA video leaders are not on these plans |
| Epoch AI: https://epoch.ai/data/eci_scores.csv | ECI (copy in `data/epoch-eci-2026-12-12.csv`) | Fable 5.2 ECI is from pre-launch testing and may change |
| Epoch AI: https://epoch.ai/data/processed_data_for_eci.csv | per-benchmark, **per-variant** scores: FrontierMath, CritPt, SimpleQA Verified, WeirdML v3, FrontierSWE, MirrorCode, RLI, APEX-Agents, DTBench, Chess, etc. | parsed with `refresh-model-router/scripts/epoch_rank.py`; Epoch mostly runs max effort |
| LMArena (now arena.ai) | Text, WebDev, Vision, Search, Text-to-Image, Image Edit, Text-to-Video, Image-to-Video | snapshots Nov 20 to Dec 10 2026 |

## Vendor-reported (lower trust; used only where nothing independent exists)

- OpenAI GPT-6 Astra page: BrowseComp, MRCR v2.
- Google Gemini 4 pages: GraphWalks, LVBench, Chartography.
- Anthropic Fable 5.2 page: WANDR, Chartography.

## Plans and surfaces

claude.com/pricing; support.claude.com articles 8325606 (Pro plan), 11647753 (usage limits),
11145838 (Claude Code with Pro), 15424964 (Fable on your plan), 12429409 (extra usage);
code.claude.com/docs/en/{model-config, costs, sub-agents}; chatgpt.com/pricing; chatgpt.com/codex/pricing;
learn.chatgpt.com/codex/{models, pricing, config-file/config-reference}; help.openai.com 11909943,
6950777, Sora discontinuation; gemini.google/subscriptions; one.google.com/about/google-ai-plans;
support.google.com/gemini/answer/17004136; antigravity.google/{pricing, docs/models, docs/plans};
geminicli.com/docs; jules.google. Plus local `agy models`, `agy usage`, `codex --help`, `claude --help`.

## Known conflicts and gaps

- Codex limits: chatgpt.com/codex/pricing still lists GPT-5.5/5.6, while learn.chatgpt.com lists the GPT-6.x range.
  The learn.chatgpt.com figures were used.
- ChatGPT Plus: the pricing table says GPT-6.3 Astra is in Chat, but the help article says Work/Codex only.
- No current independent benchmarks were found for computer use (OSWorld 2.0 data is previous-gen), security,
  code review or deep-research *products*. Those cells are marked low or medium confidence.
- Epoch's Terminal-Bench, METR, Fiction.liveBench and GDPval rows stop at 2025/early-2026 models, so they were not used.
- AA Coding Agent Index and Agentic Index values render client-side and could not be read; component
  scores (FrontierCode, TB4.1) from the model pages were used instead.

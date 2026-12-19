# Subscriptions: what's reachable and how it's metered (snapshot 2026-12-18)

The user pays for three ~$20/month plans. Inside a plan the marginal cost of a
token is zero; **the constraint is each plan's rolling 5-hour window and weekly cap.** Exact caps are
not published for most surfaces, so use the in-product meters (`/usage`, `agy usage`, Codex status).

## Claude Pro ($20/mo; $17/mo billed annually)

| Item | Detail |
|---|---|
| Models in plan | Opus 5.5, Sonnet 5.5, Haiku 5.5. Effort levels low, medium, high, xhigh, max; thinking can't be turned off. |
| Not in plan | **Fable 5.2 / 5.1 / 5**: Pro runs them on pay-as-you-go **usage credits** from the first token ($8/$40 per 1M on the API). Max/Ultra plans include Fable. |
| Limits | One shared pool for claude.ai, the desktop and mobile apps, and Claude Code (incl. IDE). A 5-hour session window plus a weekly cap; Pro = 1x (Max 5x). No published message counts. Pro gets one "wrap-up" over the limit per week. |
| Claude Code | Included. Default model on Pro = Opus 5.5 at **medium** effort. Aliases: `opus`, `sonnet`, `haiku`, `fable`, `opusplan` (Opus in plan mode, Sonnet to execute). Subagents take `model:` and `effort:`. `CLAUDE_CODE_SUBAGENT_MODEL` / `CLAUDE_CODE_SUBAGENT_EFFORT` set defaults. |
| Burn | Not published per model. Docs say Sonnet "costs less than Opus" and suggest Haiku for simple subagents. Assume burn scales roughly with API price × tokens (see the cost proxy in `tuples.md`). |
| Other | Research (web), Claude in Chrome, Claude Design/Slides/Docs. **No image or video generation.** |
| API | Not included. If `ANTHROPIC_API_KEY` is set, Claude Code bills per token instead of using the plan. |

## ChatGPT Plus ($20/mo)

| Item | Detail |
|---|---|
| Codex models | GPT-6.3 Astra (newest, 2026-12-11; all five efforts work in Codex on Plus, confirmed from Omnigent Codex logs on 2026-12-18 at xhigh, although learn.chatgpt.com says "On Plus, the Astra options are Light and Medium", which describes the ChatGPT app picker; needs Codex CLI ≥ 0.177.1; installed 0.177.3), GPT-6.2 Sol, GPT-6.2 Astra, GPT-6 Astra, GPT-6.1 Sol, GPT-6.1 Terra, GPT-6 Luna. Effort `model_reasoning_effort` = low, medium, high, xhigh, max (`ultra` is Pro-only; Luna caps at max). |
| Codex limits (Plus, local messages per 5h) | 6.3 Astra 18-150 · 6.2 Astra 6-50 · 6.2 Sol 17-180 · 6.1 Sol 15-160 · 6.1 Terra 35-285 · 6 Luna 350-3,000. Local and cloud share the allowance, and weekly limits may apply. Higher effort uses the allowance faster. 6.3 Astra gets about 3x the usage of 6.2 Astra. |
| ChatGPT chat | GPT-6.2 Sol (Instant, or Thinking at Medium or High; Plus has no Extra High), GPT-6 Sol, GPT-5.6 Sol. GPT-6.3 Astra is in Work mode and Codex, not regular Chat. No Pro models (GPT-6 Pro). |
| Images | ChatGPT Images 2.6 (GPT Image 2.6, #1 AA text-to-image). No published cap. |
| Video | **None.** Sora was discontinued (app Apr 2026, API Sep 2026). |
| Deep research | "Expanded" on Plus (no count published). |
| API | Separate and billed independently. Codex uses "Sign in with ChatGPT". |
| Retirements | GPT-5.6 Sol/Terra leave the picker on 2026-12-02. From 2026-12-23 Codex moves those users to GPT-6.2 Sol and 6.1 Terra. |

## Google AI Pro ($19.99/mo)

| Item | Detail |
|---|---|
| Gemini app | Picker on AI Pro: Auto, **Gemini Helium** (new 2026-12-18; also behind Auto), Gemini 4 Neon (low, medium or high thinking); Gemini Omni Flash (video). Rollout of Helium to Pro was still in progress on launch day. **Carbon is Ultra-only in the app.** Compute-based limits refresh every 5h up to a weekly cap; AI Pro = 4x standard. Deep Research, extended thinking and media all burn more quota. |
| Antigravity (`agy`) | Gemini 4 Neon (low-xhigh), Carbon (low-high), **Gemini Helium (low-xhigh; released 2026-12-18; replaces Hydrogen as the fast tier, same price, ~250 tok/s; Antigravity caps its context at 512K vs 1M in the API)**, Hydrogen (low-xhigh), Orchestrator (Neon/Carbon/Argon planner + Hydrogen or Helium executor), all on the Gemini meter, **plus Claude Opus 5.5 and Sonnet 5.5 (low-high) on a separate "Claude and GPT models" meter** (the docs now call it "Claude models"; no GPT models are offered). "Generous" 5h quota and higher weekly limits; no published numbers. `agy usage` shows the remaining share of each meter. Keep AI Credit Overages set to **Never**. |
| Gemini CLI | Replaced by the Antigravity CLI (2026-06-18) for unpaid and Google One users; not installed here. Use `agy`. |
| Jules | 100 tasks/day on the Pro tier per jules.google, but the page still cites Gemini 3 Pro and may be stale. Not routed to. |
| Images | Nano Banana 3 ("expanded" access) in the Gemini app and AI Studio. |
| Video | Gemini Omni Flash in the app; **Google Flow 1,000 credits/month**. |
| Research | Deep Research ("expanded"). Gemini Notebook (formerly NotebookLM): 500 notebooks, 300 sources each. |
| Other | Colab 200 compute units/month; 5 TB storage. |

## Machine facts (checked 2026-12-12; Antigravity models re-checked 2026-12-18)

- **Omnigent** is the user's agent runtime. Native agents available on this host are `claude-native-ui`
  (Claude Code), `codex-native-ui` (Codex) and `antigravity-native-ui` (Antigravity), plus the built-in `polly`
  (cross-harness coding orchestrator with reviewer) and `debby` (Claude + GPT debate partner).
  Smoke-tested on 2026-12-12 via `sys_session_create` + `sys_session_send`:
  - `codex-native-ui` with `model="gpt-6.3-astra"` and `reasoning_effort="low"` replied OK.
  - `antigravity-native-ui` with `model="gemini-4-hydrogen-low"` and no `reasoning_effort` (Antigravity takes the effort inside the model id) replied OK.

- `claude` 2.1.346 at `~/.local/bin/claude`. `codex` 0.177.3 at `/usr/local/bin/codex` (config default:
  `gpt-6.2-sol`, effort `xhigh`, `web_search = "live"`). `agy` at `~/.local/bin/agy`.
- `agy models` listed: gemini-4-neon-{low,medium,high,xhigh}, gemini-4-carbon-{low,medium,high},
  gemini-helium-{low,medium,high,xhigh} (added 2026-12-18), gemini-4-hydrogen-{low,medium,high,xhigh},
  gemini-pro-orchestrator{,-neon} (no -argon on 2026-12-18),
- Smoke-tested OK on 2026-12-18: `agy --model gemini-helium-low -p` replied "OK Gemini Helium". Through Omnigent
  (`antigravity-native-ui`, `model="gemini-helium-low"`) the model id was accepted, but the session stopped at
  Antigravity's one-time "Do you trust the contents of this project?" prompt for the workspace: answer it once per folder.
  claude-opus-5-5-{low,medium,high}, claude-sonnet-5-5-{low,medium,high}.
- Smoke-tested OK on 2026-12-12: `codex exec -m gpt-6.3-astra -c model_reasoning_effort=low`,
  `agy --model gemini-4-hydrogen-low -p`, `agy --model claude-sonnet-5-5-low -p`,
  `claude -p --model claude-haiku-5-5 --effort low`. Gotcha: `agy -p` consumes the next argument as the prompt.
- Suggestion: change the Codex default to `gpt-6.3-astra` with effort `high`. It is smarter than `gpt-6.2-sol`@xhigh
  (AA 61 vs 56) for fewer tokens per task and a similar message allowance.

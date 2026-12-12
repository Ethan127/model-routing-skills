# Changelog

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
  - It is unclear whether work reimburses Fable usage credits.

## 2026-12-12: Omnigent-native dispatch

- model-router now says to dispatch through **Omnigent native sessions** (`sys_session_create` + `sys_session_send`
  on `claude-native-ui`, `codex-native-ui` or `antigravity-native-ui`, passing `model` and `reasoning_effort`) instead of terminal
  commands. The harness's built-in subagent is for quick same-family helpers; `polly` handles coding orchestration with review
  and `debby` handles Claude+GPT panels. The CLI commands are kept only as a fallback outside Omnigent.
- Smoke-tested via Omnigent: Codex `gpt-6.3-astra` @ `low` and Antigravity `gemini-4-hydrogen-low` both replied OK.
  Antigravity takes the effort inside the model id.
- refresh-model-router now inventories Omnigent agents and smoke-tests through Omnigent sessions.

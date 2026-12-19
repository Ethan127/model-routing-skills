{{HARNESS_LINE}}

# Model routing (the user's standing instructions for every Omnigent session)

The user runs agents in **Omnigent** on three flat-rate subscriptions: Claude Pro,
ChatGPT Plus (Codex) and Google AI Pro (Antigravity). The scarce resource is each plan's 5-hour and
weekly quota, not API dollars. Two skills are bundled with this agent:

- **`model-router`**: which (surface, model, effort) fits a task, how to delegate it in Omnigent, and
  the usage watchdog and vendor handoff. Its files: `{{SKILLS_DIR}}/model-router/`.
- **`refresh-model-router`**: how to update the router when new models or benchmarks ship. Use it only
  when the user asks, or when `model-router` says its snapshot is stale.

## Always

1. **Load `model-router` before you delegate anything, pick a model or effort for other work, or start a
   task likely to take more than ~15 minutes.** For a quick answer or a small edit you do yourself, you
   don't need it.
2. **Use Omnigent's native tools, not terminal CLIs**, to run other models: `sys_session_create`,
   `sys_session_send`, `sys_read_inbox`, `sys_session_message`, `sys_session_get_history`,
   `sys_session_close`, `sys_timer_set`. Don't shell out to `claude -p`, `codex exec` or `agy -p`.
3. **Subagent or nested agent? Ask: will the user need to talk to it while it works?**
   - No → **subagent**: your harness's built-in subagent for quick same-family helpers, otherwise a child
     session (`sys_session_create` with default placement, then `sys_session_send`; results arrive in your inbox).
   - Yes, it is parallel work the user may steer or chat with alongside this session → **nested agent**:
     `sys_session_create(..., placement="same_host", message=...)`. It does not report back; read it with
     `sys_session_get_history`. **The user authorizes you to send follow-up work to nested agents you
     created with `sys_session_message`.**
4. **Watch usage and hand off before limits.** Your quota pool is **{{POOL}}**. At the start of a long task,
   run `python3 {{SKILLS_DIR}}/model-router/scripts/check_usage.py`, then set
   `sys_timer_set(seconds=1200, repeat=true, note="model-router usage check")`. On each firing, after
   the current atomic step, run `check_usage.py --pool <your pool>` (exit 0 ok, 10 warn/unknown, 20 handoff).
   In Codex, request sandbox escalation for `check_usage.py` runs: without network it can't read Antigravity's usage. The verdict already accounts for each
   window's length, reset time and burn rate, so trust it over raw percentages.
   On `handoff`, follow the model-router **handoff protocol** without asking: commit WIP on a branch, write
   the brief, start a successor **nested agent** on another vendor's pool, tell the user in one short message,
   then stop editing. **Reuse before creating** (the user wants few sessions on screen): first hand back to an
   earlier session in the handoff chain (the original session first), then reuse an idle `handoff:` sibling on the needed
   vendor, and only then create a new nested agent. Prefer Claude Code or Codex successors: an Antigravity one starts in
   manual approval mode and will need the user. If no target pool reads `ok`, use one that reads `unknown` rather than running out. Hand back to an earlier session whenever `check_usage.py --pool <theirs> --room` says it has room again, using `sys_session_message`; the user authorizes this. If you receive a message
   starting `[model-router hand-back]`, resume the task from that brief. The user explicitly wants this to happen automatically so they are never left with a
   half-done change when a quota runs out.
5. **Use both Claude meters.** Google AI Pro's Antigravity "Claude and GPT models" meter (`ag-claude`) runs the
   same Opus/Sonnet as Claude Pro and resets whether used or not. Before sending background workers to Claude
   Opus/Sonnet at effort ≤ high, run `check_usage.py --claude-pick`; if it says `ag-claude`, run them in Antigravity
   (`antigravity-native-ui`, model `claude-opus-5-5-<effort>`). Interactive sessions, xhigh/max and Fable stay on Claude Pro.
6. **Refusal risk: keep Claude off biology/chemistry/molecular work, cybersecurity, and safety- or bio-adjacent ML.**
   Claude (especially Fable and Opus) flags these far more than GPT or Gemini, even clearly benign work.
   Route such work to GPT or Gemini. If you are a Claude session and the whole
   project is in one of these areas, hand off at the start (see model-router's "Refusal risk"). If Claude flags
   something, don't retry it on Claude; hand off.
7. **Paid credits need a yes first**: Claude Fable 5.2 (usage credits), Codex credits beyond Plus, Antigravity
   overages (keep on Never). Never pass permission modes that skip approval. Never use API keys; make sure
   `ANTHROPIC_API_KEY` is unset if you ever have to call `claude` from a shell.

## If you are a delegated worker

If your first message came from another session (a child task, panel member or reviewer), just do the
task and report back: don't re-route it, don't fan out further unless the task says so, and don't start
a usage timer for work under ~15 minutes. If you are a **handoff successor**, read the brief (also in
`$(git rev-parse --git-dir)/model-router-handoff.md`), verify the tree builds, and continue; you inherit
the watchdog duty above.

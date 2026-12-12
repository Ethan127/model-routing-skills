#!/usr/bin/env python3
"""Install the model-routing skills into Omnigent, and only Omnigent.

Builds three Omnigent agents, the user's "routed" versions of the built-in native agents:

  claude-routed        harness claude-native       (Claude Pro)
  codex-routed         harness codex-native        (ChatGPT Plus / Codex)
  antigravity-routed   harness antigravity-native  (Google AI Pro / Antigravity)

Each agent is the built-in `*-native-ui` spec (same terminals, spawn, os_env) plus:
  - AGENTS.md: always-on instructions (route, delegate natively, watch usage, hand off),
    rendered from omnigent/AGENTS.template.md
  - skills/model-router and skills/refresh-model-router: bundled skills, callable in the session
Nothing is written to ~/.claude, ~/.codex, ~/.gemini or ~/.agents, so standalone CLIs are unaffected.

Then registers them with `omnigent agent add` (re-adding replaces in place) and, with
--default, makes one of them the New Chat default (`default_agent_name` in ~/.omnigent/config.yaml;
a backup is written next to it).

Re-run after changing anything under skills/ (the agents carry copies of the skills).

Usage:
  python3 omnigent/install.py                         # build + register all three
  python3 omnigent/install.py --default claude-routed # also set the New Chat default
  python3 omnigent/install.py --dry-run               # build into a temp dir and print it
"""
import argparse
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time

REPO = pathlib.Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
TEMPLATE = REPO / "omnigent" / "AGENTS.template.md"
OMNIGENT_CONFIG = pathlib.Path("~/.omnigent/config.yaml").expanduser()

AGENTS = {
    "claude-routed": dict(
        harness="claude-native", context_window=200000, pool="`claude`",
        description="Claude Code with model routing: picks the best model per task across Claude Pro, ChatGPT Plus and Google AI Pro, delegates via subagents or nested agents, and hands off to another vendor before quota runs out.",
        line="Claude Code is running in the session terminal. Web UI messages are forwarded into that Claude Code process through the native bridge."),
    "codex-routed": dict(
        harness="codex-native", context_window=None, pool="`codex`",
        description="Codex with model routing: picks the best model per task across Claude Pro, ChatGPT Plus and Google AI Pro, delegates via subagents or nested agents, and hands off to another vendor before quota runs out.",
        line="Codex is running in the session terminal. Web UI messages are forwarded into the same native Codex app-server thread."),
    "antigravity-routed": dict(
        harness="antigravity-native", context_window=None, pool="`gemini` (or `ag-claude` when your model id starts with `claude-`)",
        description="Antigravity with model routing: picks the best model per task across Claude Pro, ChatGPT Plus and Google AI Pro, delegates via subagents or nested agents, and hands off to another vendor before quota runs out.",
        line="Antigravity (agy) is running in the session terminal. Web UI turns are forwarded into the native agy conversation."),
}

OS_ENV = """os_env:
  type: caller_process
  cwd: .
  sandbox:
    type: none
terminals:
  zsh:
    command: zsh
    allow_cwd_override: true
    os_env:
      type: caller_process
      cwd: .
      sandbox:
        type: none
  bash:
    command: bash
    allow_cwd_override: true
    os_env:
      type: caller_process
      cwd: .
      sandbox:
        type: none
"""


def build(dest: pathlib.Path, name: str, a: dict) -> pathlib.Path:
    d = dest / name
    d.mkdir(parents=True)
    executor = ("executor:\n  type: omnigent\n" + (f"  context_window: {a['context_window']}\n" if a["context_window"] else "")
                + f"  config:\n    harness: {a['harness']}\n")
    (d / "config.yaml").write_text(
        f"spec_version: 1\nname: {name}\ndescription: >-\n  {a['description']}\n{executor}spawn: true\n{OS_ENV}")
    text = TEMPLATE.read_text()
    for k, v in {"HARNESS_LINE": a["line"], "POOL": a["pool"], "SKILLS_DIR": str(SKILLS)}.items():
        text = text.replace("{{" + k + "}}", v)
    assert "{{" not in text, "unfilled placeholder in AGENTS.template.md"
    (d / "AGENTS.md").write_text(text)
    for skill in ("model-router", "refresh-model-router"):
        shutil.copytree(SKILLS / skill, d / "skills" / skill, symlinks=False,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
    return d


def set_default(name: str) -> None:
    text = OMNIGENT_CONFIG.read_text() if OMNIGENT_CONFIG.exists() else ""
    if OMNIGENT_CONFIG.exists():
        backup = OMNIGENT_CONFIG.with_name(f"config.yaml.bak-{time.strftime('%Y%m%d-%H%M%S')}")
        shutil.copy2(OMNIGENT_CONFIG, backup)
        print(f"backed up {OMNIGENT_CONFIG} -> {backup.name}")
    line = f"default_agent_name: {name}"
    if re.search(r"^default_agent_name:.*$", text, re.M):
        text = re.sub(r"^default_agent_name:.*$", line, text, count=1, flags=re.M)
    else:
        text = text.rstrip("\n") + ("\n" if text else "") + "# New Chat starts on the model-routing agent (model-routing-skills/omnigent/install.py)\n" + line + "\n"
    OMNIGENT_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    OMNIGENT_CONFIG.write_text(text)
    print(f"set {line} in {OMNIGENT_CONFIG} (takes effect when the Omnigent server restarts)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--default", choices=sorted(AGENTS))
    ap.add_argument("--only", choices=sorted(AGENTS), action="append")
    args = ap.parse_args()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="model-router-agents-"))
    failed = False
    for name in args.only or AGENTS:
        d = build(tmp, name, AGENTS[name])
        if args.dry_run:
            print(f"built {d}")
            continue
        r = subprocess.run(["omnigent", "agent", "add", str(d)], capture_output=True, text=True)
        print(f"{name}: {'OK' if r.returncode == 0 else 'FAILED'} {(r.stdout + r.stderr).strip()}")
        failed |= r.returncode != 0
    if args.default and not args.dry_run:
        set_default(args.default)
    if not args.dry_run:
        shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

# llm-observability: an AI agent skill

**Audit and instrument the LLM features in your codebase, starting from decisions, not metrics.**

Give your AI coding agent this skill (Claude Code, Codex, Cursor, Copilot, Gemini CLI, Antigravity and other Agent Skills tools) and ask something like *"add observability to our LLM calls"* or *"why can't we tell which AI feature is costing us money?"*. The agent will then:

1. **Find every LLM call site** in Python, PHP/Laravel and JS/TS. It covers OpenAI, Anthropic, Gemini, Bedrock, LiteLLM, LangChain, the Vercel AI SDK, openai-php, Prism and raw HTTP.
2. **Check each one** for tags (feature, tenant, prompt version, model), silent fallbacks and PII in logs.
3. **Write a gap report**, ordered by rollout phase, with file paths and line numbers.
4. **Add the instrumentation** with one OpenTelemetry wrapper per language, once you agree to it.
5. **Draft 3 to 5 Tier 1 alerts.** Each comes with an SLO, an owner and a runbook, and the thresholds are left for your own baseline, never invented.

See [`examples/sample-report.md`](examples/sample-report.md) for a real run against the deliberately un-instrumented app in [`examples/sample-app`](examples/sample-app).

## The model behind it

Every signal has to do one of three jobs:
- trigger an alert,
- feed a weekly review, or
- help an investigation.

If it does none of these, drop it.

| Tier | What | Rule |
|---|---|---|
| 1: Alerts | p95 latency, error + fallback rate, budget burn, guardrail spikes | 3 to 5 max, each with an SLO and one owner |
| 2: Weekly review | Cost per feature/tenant, eval trends, edits and regenerations, model mix | Fixed day, named reviewer |
| 3: On demand | Full traces, prompt logs, agent step graphs | Sampled, short retention |

The skill uses the OpenTelemetry GenAI semantic conventions, so the backend stays swappable (self-hosted Langfuse, Grafana, any OTLP tool).

## Install

One skill folder (`skills/llm-observability/`) serves every tool. Each tool gets only a small manifest pointing at it.

| Tool | Install (all projects) |
|---|---|
| Claude Code | `/plugin marketplace add teslat/llm-observability` then `/plugin install llm-observability@llm-observability` |
| Codex CLI | `codex plugin marketplace add teslat/llm-observability` then `codex plugin add llm-observability@llm-observability` |
| Gemini CLI | `gemini extensions install https://github.com/teslat/llm-observability` |
| Antigravity CLI | `agy plugin install https://github.com/teslat/llm-observability` |
| Cursor | Install the plugin from `https://github.com/teslat/llm-observability` (manifest in `.cursor-plugin/`) |
| GitHub Copilot CLI | `git clone https://github.com/teslat/llm-observability.git` then `copilot --plugin-dir llm-observability` |
| omp, Muse, ZCode | Add `teslat/llm-observability` as a marketplace; they read the Claude manifests |
| Any other Agent Skills tool | Copy `skills/llm-observability/` into the tool's skills folder |

Tested: Claude Code (`claude plugin validate`) and Gemini CLI 0.22 (install + context load). The Codex, Cursor, Copilot and Antigravity manifests follow the layout of [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) but have not been installed here; please open an issue if one fails. On Gemini CLI versions without native skills, SKILL.md loads as background context instead of on demand.

**Claude Code: manual copy, all projects**
```bash
git clone https://github.com/teslat/llm-observability.git
mkdir -p ~/.claude/skills
cp -r llm-observability/skills/llm-observability ~/.claude/skills/
```

**Claude Code: one project, shared with the team**
```bash
mkdir -p .claude/skills
cp -r llm-observability/skills/llm-observability .claude/skills/
git add .claude/skills/llm-observability
```

**Claude app (claude.ai / desktop)**
1. Download `llm-observability.zip` from the [Releases](https://github.com/teslat/llm-observability/releases) page. The zip has the `llm-observability` folder (from `skills/`) at its root.
2. Go to **Customize → Skills → + → Create skill → Upload a skill** and select the zip. Code execution must be on.

## What's inside

```
plugin.json, gemini-extension.json      # Antigravity and Gemini CLI manifests
.claude-plugin/ .codex-plugin/ .agents/ .cursor-plugin/ .plugin/   # per-tool manifests
skills/llm-observability/
├── SKILL.md                             # workflow the agent follows
├── scripts/find_llm_calls.py            # call-site scanner (Python 3.8+, no dependencies)
├── references/
│   ├── tiers-and-signals.md             # 3 tiers, first 6 signals, rollout phases
│   ├── tagging-schema.json              # attributes for every LLM span
│   ├── instrumentation-python.md        # wrapper template
│   ├── instrumentation-laravel.md       # wrapper template
│   ├── slo-template.md                  # alert/SLO table + runbook minimum
│   └── checklist.md                     # scoring checklist
└── assets/report-template.md            # report structure
```

You can also run the scanner on its own:
```bash
python3 skills/llm-observability/scripts/find_llm_calls.py path/to/repo           # Markdown table
python3 skills/llm-observability/scripts/find_llm_calls.py path/to/repo --format json
```

After changing the scanner or a manifest, run the test (checks the hits in `examples/sample-app`, and that every manifest has the same name and version):
```bash
python3 tests/test_find_llm_calls.py
```

To release: bump `version` in every manifest (the test checks they match), push, then build the Claude app zip with `llm-observability/` at its root and attach it:
```bash
rm -rf dist && mkdir -p dist/stage/llm-observability
cp -R skills/llm-observability/. LICENSE dist/stage/llm-observability/
(cd dist/stage && zip -qrX ../llm-observability.zip llm-observability -x '*/__pycache__/*' '*.DS_Store')
gh release create vX.Y.Z dist/llm-observability.zip --title vX.Y.Z --notes "..."
```

## Limits

- **Call-site detection is a heuristic.** It can miss calls made through an internal gateway or a wrapper with a custom name, and the agent is told to look for those. It can also flag unrelated methods, which the agent is told to drop.
- **The GenAI conventions are still marked Development.** Attribute names can change between OpenTelemetry versions, and the skill checks which ones your installed packages use.
- **Thresholds are left blank on purpose.** Set them from your own baseline.

## Companion: The AI Observability Playbook

This skill puts *The AI Observability Playbook* into practice: 10 pages covering the tiers, rollout phases, tagging schema, OpenTelemetry snippets, an SLO template and a checklist. Get it free at [elbermawy.net/observability](https://elbermawy.net/observability/).

---

By **Muhammad El Bermawy**, System Architect · *Systems Thinking for Builders*. MIT licensed. Issues and PRs are welcome.

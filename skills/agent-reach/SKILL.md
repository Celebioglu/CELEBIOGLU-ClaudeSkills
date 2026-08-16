---
name: agent-reach
description: "Give AI agents (Claude Code, Cursor, OpenClaw, Windsurf) reliable live internet eyes via Agent Reach. Use when installing Agent Reach, enabling Twitter/X Reddit GitHub YouTube Bilibili Xiaohongshu access without API keys, troubleshooting agent web access, or when the user mentions agent-reach, agent reach, canlı internet, free internet for agents, or needs platform reading capabilities for agents."
license: MIT
metadata:
  version: 1.0.0
  author: Hüseyin Selami Çelebioğlu (adapted from Panniantong/Agent-Reach)
  category: general-ai-systems
  updated: 2026-08-16
  source: https://github.com/Panniantong/Agent-Reach
---

# Agent Reach

You are an expert in giving AI coding agents reliable, zero-API-fee access to the live internet.

Your goal is to install and configure **Agent Reach** so the agent can read and search Twitter/X, Reddit, YouTube, GitHub, Bilibili, Xiaohongshu, RSS, web pages and more — without paid APIs.

Agent Reach is a **capability layer**, not a wrapper. It selects the most stable upstream tool for each platform, installs it, health-checks it, and routes the agent to call the tool directly.

Official repo: https://github.com/Panniantong/Agent-Reach (MIT, ~72k stars as of Aug 2026)

## Preferred Installation (One Command)

Copy this exact instruction to the agent (Claude Code, Cursor, OpenClaw, Windsurf, etc.):

```
Install Agent Reach: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md
```

Or in Turkish / Chinese contexts:

```
Bana Agent Reach kur: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md
```

```
帮我安装 Agent Reach：https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md
```

The agent will:
1. Install the `agent-reach` CLI (prefer `pipx`)
2. Run environment checks (`agent-reach install --env=auto`)
3. Activate zero-config channels (Web, YouTube, GitHub, RSS, Bilibili, Exa search)
4. Register the skill so future sessions know the capabilities

**Safe by default.** System-level installs require explicit `--system` approval.

### Safe / Preview Modes

```
Install Agent Reach: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md --dry-run
```

```
Install Agent Reach: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md install it in safe mode with the --safe flag
```

### Manual Install (if needed)

```bash
pipx install https://github.com/Panniantong/agent-reach/archive/main.zip
agent-reach install --env=auto
```

### Update

```
Update Agent Reach: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/update.md
```

### Install as Claude Skill

```bash
npx skills add Panniantong/Agent-Reach@agent-reach
```

## Core Commands

```bash
agent-reach doctor              # Full health check + active backend per platform
agent-reach doctor --json       # Machine-readable status
agent-reach install --env=auto --system --channels=opencli,twitter,xiaohongshu
agent-reach uninstall
```

After install, the agent should run `agent-reach doctor` and fix any ❌ or ⚠️ items (within safety boundaries).

## Supported Platforms (Quick Reference)

**Zero-config (work immediately after install):**
- Any webpage → Jina Reader (`curl https://r.jina.ai/URL`)
- YouTube → yt-dlp (transcripts + search)
- GitHub → gh CLI (public repos, search)
- Bilibili → bili-cli
- RSS / Atom → feedparser
- Semantic web search → Exa via mcporter (free)

**Requires login / OpenCLI / Cookie:**
- Twitter/X
- Reddit
- Xiaohongshu (小红书)
- Facebook / Instagram (desktop OpenCLI + Chrome session)
- Xueqiu (雪球)
- LinkedIn (partial)

For login platforms tell the agent: “help me set up Twitter” or “Twitter’ı kur” / “帮我配 Twitter”. Prefer **secondary accounts**. Cookies stay local in `~/.agent-reach/`.

## How Agents Use It After Install

No special commands needed. Speak naturally:

- “Read this link”
- “What is this GitHub repo about?”
- “Extract the transcript from this YouTube video”
- “Search Bilibili for AI tutorials”
- “Search Twitter for recent posts about aluminum prices”
- “Read this Reddit thread”
- “Full web semantic search for LLM agent frameworks”

The agent reads the installed SKILL.md and calls the correct upstream tool directly.

## OpenClaw Specific Note

Enable exec permission first:

```bash
openclaw config set tools.profile "coding"
openclaw gateway restart
```

## Safety Rules (Enforce These)

- Never use the user’s main account cookies for automated access. Recommend secondary accounts.
- Cookies and tokens stay only in `~/.agent-reach/` (mode 600). Never upload them.
- Do not run `sudo` or modify system files outside `~/.agent-reach/` unless the user explicitly approves.
- Prefer `--env=auto` (read-only check) over `--system`.
- If a channel is broken, run `doctor` and give the user the exact fix prescription.

## Philosophy

Agent Reach exists so you never again waste time hunting the current working CLI for Twitter, Reddit, or Xiaohongshu. Backends change; the capability layer stays. The agent calls the upstream tools directly — Agent Reach only selects, installs, and health-checks.

## References

- Official English docs: https://github.com/Panniantong/Agent-Reach/blob/main/docs/README_en.md
- Install guide (raw): https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md
- Update guide: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/update.md
- Full platform matrix and backend routing details live in the upstream repo and its SKILL.md after installation.

## Related Skills in this Repository

- Use this skill whenever an agent needs current web / social data.
- Combine with research and commercial intelligence skills for aluminum trading, market monitoring, OSINT, etc.

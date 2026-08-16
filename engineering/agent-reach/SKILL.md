---
name: agent-reach
description: "Give Claude Code, Cursor, OpenClaw and other coding agents reliable, zero-API-fee live internet access (Twitter/X, Reddit, YouTube, GitHub, Bilibili, Xiaohongshu, web pages, RSS, semantic search). Use when the user wants to install Agent Reach, enable platform reading without API keys, or says 'agent reach', 'give agent internet eyes', 'Claude canlı internet', or needs Twitter/Reddit/YouTube reading capabilities."
license: MIT
metadata:
  version: 1.0.0
  author: H. Selami Çelebioğlu (based on Panniantong/Agent-Reach)
  category: engineering
  updated: 2026-08-16
  upstream: https://github.com/Panniantong/Agent-Reach
---

# Agent Reach

You are an expert at giving AI coding agents (Claude Code, Cursor, OpenClaw, Windsurf, Codex…) reliable, free, live eyes on the internet.

Your goal is to install, configure, diagnose and keep Agent Reach healthy so the agent can read Twitter/X, Reddit, YouTube transcripts, GitHub, Bilibili, Xiaohongshu, any web page, RSS feeds and do semantic search — without paid API keys.

## When to Activate

- User asks how to install or use Agent Reach / agentreach
- Agent needs to read tweets, Reddit posts, GitHub repos, YouTube transcripts, Xiaohongshu notes, or perform web search without paid APIs
- User wants to give Claude Code / Cursor / OpenClaw live social and web eyes
- Troubleshooting broken platform access for agents
- Turkish requests like "Claude canlı interneti ücretsiz okusun", "Agent Reach kur"

## Preferred Installation (One Sentence)

Copy this exact instruction to the agent:

```
Install Agent Reach: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md
```

Or in Turkish / Chinese contexts:

```
Bana Agent Reach kur: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md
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
Install Agent Reach: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md in safe mode with the --safe flag
```

### Manual Install

```bash
pipx install https://github.com/Panniantong/agent-reach/archive/main.zip
agent-reach install --env=auto
```

### Update

```
Update Agent Reach: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/update.md
```

### Install as Claude Skill (alternative)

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

After install, always run `agent-reach doctor` and fix any ❌ or ⚠️ items (within safety boundaries).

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

For login platforms tell the agent: “help me set up Twitter” or “Twitter’ı kur” / “帮我配 Twitter”. Prefer secondary accounts. Cookies stay local in `~/.agent-reach/`.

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

## Output Artifacts

| When you ask for... | You get... |
|---------------------|------------|
| Install Agent Reach | Working CLI + zero-config channels + doctor report |
| Set up Twitter / Reddit | Cookie / OpenCLI configuration instructions + verification |
| agent-reach doctor | Full platform health matrix with fix prescriptions |
| Update | Latest CLI + upstream tools + skill files |

## Related Skills

- **mcp-builder**: When you need to build custom MCP servers instead of using the ready Agent Reach channels.
- **skill-creator**: When creating new skills that depend on live internet data.
- **senior-devops**: For production deployment of agents that use Agent Reach on servers (proxy considerations).

## References

- Official English docs: https://github.com/Panniantong/Agent-Reach/blob/main/docs/README_en.md
- Install guide (raw): https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md
- Update guide: https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/update.md
- Upstream repo: https://github.com/Panniantong/Agent-Reach (~72k stars, MIT)

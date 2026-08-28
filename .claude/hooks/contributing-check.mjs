#!/usr/bin/env node
// Optional Claude Code hook. Off unless you wire it up yourself — see the
// "Commit checklist hook" section of CONTRIBUTING.md.
//
// When wired as a PreToolUse hook on Bash and the agent is about to run
// `git commit` or `git push`, this reads CONTRIBUTING.md and CONVENTIONS.md,
// extracts the rules that bear on a diff, and injects them into the agent's
// context with an instruction to verify them. It does not block the command.
//
// Both files are parsed at fire time, so the checklist is whatever they say
// right now — nothing to regenerate, nothing to go stale. CONVENTIONS.md is
// table-heavy (frontmatter fields, plugin.json schema, script rules, the
// "What NOT to Contribute" list), so extraction covers GFM tables as well as
// bullets and directive-phrased paragraphs.
//
// See what the agent would be told, without wiring anything up:
//   node .claude/hooks/contributing-check.mjs --preview

import { readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const repoRoot = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const SOURCE_FILES = ['CONTRIBUTING.md', 'CONVENTIONS.md'];

// Sections describing what happens *after* a PR is merged, or how to reach a
// maintainer, are not rules to check a diff against. Excluded by name; a
// section added later is picked up automatically unless listed here.
//
// "Commit checklist hook" documents this file. Without it here, the hook
// would quote its own setup instructions back at the agent as if they were
// rules to satisfy.
export const EXCLUDED_SECTIONS = new Set([
  'Recognition',
  'Questions?',
  'After Your PR is Merged',
  'PR Description Template', // fill-in-the-blank boilerplate, not a policy statement
  'Commit checklist hook',
]);

// A paragraph counts as a rule if it is phrased as one.
const DIRECTIVE = /\b(must|should|do not|don't|never|always|before submitting|before opening a pr|run\b.*\bbefore)\b/i;

// Commands worth re-running before a commit — validators and checks, not
// one-off setup like `mkdir` or `git clone`. No leading \b: these tools are
// named skill_validator.py, quality_scorer.py, script_tester.py,
// skill_security_auditor.py — the underscore is a \w character, so a leading
// boundary would never fire before the meaningful suffix.
const VERIFICATION_COMMAND = /(validator|scorer|tester|auditor|check|test)\b/;

const WATCHED_SUBCOMMANDS = new Set(['commit', 'push']);

// Global git options that consume the following token, so `git -C <dir> push`
// is not read as the subcommand being `<dir>`.
const VALUE_OPTIONS = new Set(['-C', '-c', '--git-dir', '--work-tree', '--namespace', '--exec-path']);

// Table headers that mark a GFM table as a rules table worth extracting row
// by row (CONVENTIONS.md and CONTRIBUTING.md state most of their hard rules
// this way: "Requirement | Rule", "Type | Reason", "Type | Why", "What |
// Rule"). A table without one of these headers — e.g. the Domains directory
// listing, or the Platform/Directory/Script cross-platform-sync table — is
// left alone; the paragraph extractor already surfaces the sentence that
// introduces it when that sentence is itself a directive.
const RULE_TABLE_HEADERS = new Set(['rule', 'requirement', 'why', 'reason']);

// --- command matching -------------------------------------------------------

// Finds `git commit` / `git push` anywhere in the command line, including
// behind `git -C <dir>`, `&&`, or a leading `cd`. `--dry-run` still counts:
// the checklist is cheap and a dry run usually precedes the real thing.
export function watchedSubcommand(command) {
  const tokens = command.split(/\s+/).filter(Boolean);
  for (let i = 0; i < tokens.length; i++) {
    if (tokens[i].replace(/^["']/, '') !== 'git') continue;
    for (let j = i + 1; j < tokens.length; j++) {
      const token = tokens[j];
      if (VALUE_OPTIONS.has(token)) {
        j++; // skip the option's value
        continue;
      }
      if (token.startsWith('-')) continue;
      if (WATCHED_SUBCOMMANDS.has(token)) return token;
      break; // some other subcommand — not our business
    }
  }
  return null;
}

// --- markdown extraction -----------------------------------------------------

function stripMarkdown(text) {
  return text
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '$1 ($2)') // links keep their target
    .replace(/\*\*([^*]+)\*\*/g, '$1')
    .replace(/(^|\s)\*([^*]+)\*/g, '$1$2')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/\s+/g, ' ')
    .trim();
}

function parseSections(markdown) {
  const sections = [];
  let current = { title: null, lines: [] };
  let inFence = false;
  for (const line of markdown.split(/\r?\n/)) {
    if (/^\s*```/.test(line)) inFence = !inFence;
    // A bash/python comment inside a fenced block (`# Structure validation`)
    // starts with '#' too, but it is not a heading — CONTRIBUTING.md's own
    // validate-before-submitting snippet is exactly this shape.
    const heading = inFence ? null : /^#{1,2}\s+(.*\S)\s*$/.exec(line);
    if (heading) {
      sections.push(current);
      current = { title: heading[1].replace(/^\d+\.\s*/, ''), lines: [] };
      continue;
    }
    current.lines.push(line);
  }
  sections.push(current);
  return sections.filter((section) => section.title !== null);
}

// Splits a section body into fenced code blocks and everything else, so a
// bullet or table row inside a fence (an example plugin.json, a sample
// script skeleton) is never mistaken for a rule.
function splitFences(lines) {
  const prose = [];
  const fences = [];
  let inFence = false;
  for (const line of lines) {
    if (/^\s*```/.test(line)) {
      inFence = !inFence;
      continue;
    }
    (inFence ? fences : prose).push(line);
  }
  return { prose, fences };
}

// Both extractors carry the prose-line index of each item so lists from
// different extractors can be merged back into document order.
function extractBullets(prose) {
  const bullets = [];
  prose.forEach((line, index) => {
    const bullet = /^\s*[-*]\s+(.*)$/.exec(line);
    if (bullet) {
      bullets.push({ index, text: bullet[1] });
      return;
    }
    // Continuation of the previous bullet: indented, non-empty, mid-list.
    if (bullets.length && /^\s+\S/.test(line)) {
      bullets[bullets.length - 1].text += ' ' + line.trim();
    }
  });
  return bullets
    .map(({ index, text }) => ({ index, text: stripMarkdown(text) }))
    .filter(({ text }) => text);
}

function extractDirectiveParagraphs(prose) {
  const paragraphs = [];
  let buffer = [];
  let start = 0;
  const flush = () => {
    if (buffer.length) paragraphs.push({ index: start, text: buffer.join(' ') });
    buffer = [];
  };
  prose.forEach((line, index) => {
    if (!line.trim() || /^\s*[-*]\s+/.test(line) || /^\s*\|/.test(line)) return flush();
    if (!buffer.length) start = index;
    buffer.push(line.trim());
  });
  flush();
  return (
    paragraphs
      .map(({ index, text }) => ({ index, text: stripMarkdown(text) }))
      // A paragraph ending in ':' introduces the list/table that follows; the
      // items are the rules, the lead-in is not one.
      .filter(({ text }) => text && !text.endsWith(':') && DIRECTIVE.test(text))
  );
}

function splitTableRow(line) {
  return line
    .trim()
    .replace(/^\|/, '')
    .replace(/\|$/, '')
    .split('|')
    .map((cell) => cell.trim());
}

const TABLE_SEPARATOR = /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/;

// Extracts data rows from GFM tables whose header names this rule cares about
// (see RULE_TABLE_HEADERS). Each row becomes one rule text, columns joined
// with " → " so e.g. "Type: Skills requiring paid API keys | Reason: Must
// work without external services" reads as "Skills requiring paid API keys →
// Must work without external services".
function extractTableRows(prose) {
  const rows = [];
  for (let i = 0; i < prose.length; i++) {
    if (!/^\s*\|/.test(prose[i]) || !TABLE_SEPARATOR.test(prose[i + 1] ?? '')) continue;
    const headers = splitTableRow(prose[i]).map((h) => h.toLowerCase());
    if (!headers.some((h) => RULE_TABLE_HEADERS.has(h))) {
      i++; // skip the separator; still not a rules table
      continue;
    }
    let j = i + 2;
    for (; j < prose.length && /^\s*\|/.test(prose[j]); j++) {
      const cells = splitTableRow(prose[j]).filter(Boolean);
      if (cells.length) rows.push({ index: j, text: stripMarkdown(cells.join(' → ')) });
    }
    i = j - 1;
  }
  return rows;
}

// CONVENTIONS.md documents commands with sample names/paths. Keep the
// command, drop the sample so it does not read as something to run verbatim.
function normalizeCommand(command) {
  return command
    .replace(/\s+#.*$/, '')
    .replace(/<your-skill-path>/g, '<skill-path>')
    .trim();
}

function extractCommands({ prose, fences }) {
  const commands = new Set();
  for (const line of fences) {
    const command = line.trim();
    if (!command || command.startsWith('#')) continue;
    if (VERIFICATION_COMMAND.test(command)) commands.add(normalizeCommand(command));
  }
  // Commands named inline in prose, e.g. "run `npm test` before opening a PR".
  for (const line of prose) {
    for (const [, inline] of line.matchAll(/`([^`]+)`/g)) {
      if (/^(python3?|npm|npx|node|\.\/|\.\\)/.test(inline) && VERIFICATION_COMMAND.test(inline)) {
        commands.add(normalizeCommand(inline));
      }
    }
  }
  return [...commands];
}

export function extract(markdown) {
  const rules = [];
  const commands = new Set();

  for (const section of parseSections(markdown)) {
    if (EXCLUDED_SECTIONS.has(section.title)) continue;

    const { prose, fences } = splitFences(section.lines);
    const items = [
      ...extractDirectiveParagraphs(prose),
      ...extractBullets(prose),
      ...extractTableRows(prose),
    ].sort((a, b) => a.index - b.index);
    for (const { text } of items) rules.push({ section: section.title, text });
    for (const command of extractCommands({ prose, fences })) commands.add(command);
  }

  return { rules, commands: [...commands] };
}

// --- context construction ---------------------------------------------------

export function buildContext(action, bySource) {
  const nonEmpty = bySource.filter(({ rules }) => rules.length);

  // Extraction yielding nothing from every source means CONTRIBUTING.md and/or
  // CONVENTIONS.md were restructured past what this parser understands. Say
  // so — silence would read as "all clear".
  if (!nonEmpty.length) {
    return (
      `Could not extract any rules from ${SOURCE_FILES.join(' or ')} before this \`git ${action}\`. ` +
      'Read them directly and verify the change against them, and mention that ' +
      '.claude/hooks/contributing-check.mjs needs its parser updated.'
    );
  }

  const lines = [
    `Before this \`git ${action}\`, verify the repo's own contribution rules have been followed.`,
    'These are extracted verbatim from CONTRIBUTING.md and CONVENTIONS.md — treat each one as a check against the actual diff, not a formality.',
    '',
  ];
  const allCommands = new Set();
  for (const { source, rules, commands } of nonEmpty) {
    lines.push(`## ${source}`, '');
    const bySection = new Map();
    for (const rule of rules) {
      if (!bySection.has(rule.section)) bySection.set(rule.section, []);
      bySection.get(rule.section).push(rule.text);
    }
    for (const [section, texts] of bySection) {
      lines.push(`${section}:`);
      for (const text of texts) lines.push(`  - ${text}`);
      lines.push('');
    }
    for (const command of commands) allCommands.add(command);
  }
  if (allCommands.size) {
    lines.push('Verification commands named in these files:');
    for (const command of allCommands) lines.push(`  ${command}`);
    lines.push('');
  }
  lines.push(
    'Check the staged/committed diff against each rule. If a rule applies and is unmet — ' +
      'extra SKILL.md frontmatter fields, a script with a pip dependency, a plugin.json with ' +
      '`author` as a string, a PR branch targeting `main`, an edit to marketplace.json/.codex/.gemini, ' +
      'a SKILL.md over 500 lines — fix it or say so explicitly before proceeding. ' +
      'If every applicable rule is satisfied, continue without comment.',
  );
  return lines.join('\n');
}

// --- entry point ------------------------------------------------------------

function readSource(name) {
  try {
    return readFileSync(join(repoRoot, name), 'utf8');
  } catch {
    return null; // file not present — nothing to enforce from it
  }
}

function extractAllSources() {
  return SOURCE_FILES
    .map((source) => ({ source, markdown: readSource(source) }))
    .filter(({ markdown }) => markdown !== null)
    .map(({ source, markdown }) => ({ source, ...extract(markdown) }));
}

function main(argv) {
  if (argv.includes('--preview')) {
    const bySource = extractAllSources();
    if (!bySource.length) {
      console.error(`None of ${SOURCE_FILES.join(', ')} found at ${repoRoot}`);
      return 1;
    }
    console.log(buildContext('commit', bySource));
    const totalRules = bySource.reduce((n, s) => n + s.rules.length, 0);
    const totalCommands = new Set(bySource.flatMap((s) => s.commands)).size;
    console.error(`\n[${totalRules} rules, ${totalCommands} commands, from ${bySource.map((s) => s.source).join(' + ')}]`);
    return 0;
  }

  let command = '';
  try {
    command = JSON.parse(readFileSync(0, 'utf8'))?.tool_input?.command ?? '';
  } catch {
    command = ''; // not hook input, or no stdin — nothing to check
  }

  const action = watchedSubcommand(command);
  if (!action) return 0;

  const bySource = extractAllSources();
  if (!bySource.length) return 0;

  process.stdout.write(
    JSON.stringify({
      suppressOutput: true,
      hookSpecificOutput: {
        hookEventName: 'PreToolUse',
        additionalContext: buildContext(action, bySource),
      },
    }),
  );
  return 0;
}

// Only run when executed directly, so the test can import the parts above.
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exit(main(process.argv.slice(2)));
}

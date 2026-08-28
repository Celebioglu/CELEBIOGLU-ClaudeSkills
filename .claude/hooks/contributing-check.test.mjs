import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { watchedSubcommand, extract, buildContext, EXCLUDED_SECTIONS } from './contributing-check.mjs';

const repoRoot = join(dirname(fileURLToPath(import.meta.url)), '..', '..');

// --- watchedSubcommand -------------------------------------------------------

test('watchedSubcommand finds a plain git commit', () => {
  assert.equal(watchedSubcommand('git commit -m "fix"'), 'commit');
});

test('watchedSubcommand finds git push behind -C and &&', () => {
  assert.equal(watchedSubcommand('cd repo && git -C . push origin dev'), 'push');
});

test('watchedSubcommand ignores unrelated git subcommands', () => {
  assert.equal(watchedSubcommand('git status'), null);
});

test('watchedSubcommand ignores non-git commands', () => {
  assert.equal(watchedSubcommand('npm run build'), null);
});

test('watchedSubcommand does not mistake a -C value for the subcommand', () => {
  assert.equal(watchedSubcommand('git -C commit status'), null);
});

// --- extract: bullets, paragraphs, tables -----------------------------------

test('extract pulls directive bullets from a section', () => {
  const md = `## Some Rule\n\n- Scripts must be stdlib-only\n- Do not commit secrets\n`;
  const { rules } = extract(md);
  assert.equal(rules.length, 2);
  assert.equal(rules[0].section, 'Some Rule');
  assert.match(rules[0].text, /stdlib-only/);
});

test('extract pulls directive-phrased paragraphs, not plain description', () => {
  const md = `## Overview\n\nThis skill covers routing.\n\nYou must never commit the encryption key.\n`;
  const { rules } = extract(md);
  assert.equal(rules.length, 1);
  assert.match(rules[0].text, /never commit the encryption key/);
});

test('extract pulls rows from a Rule/Requirement table', () => {
  const md = [
    '## Python Scripts',
    '',
    '| Rule | Requirement |',
    '|------|-------------|',
    '| Standard library only | No pip dependencies |',
    '| CLI-first | Must support `--help` |',
    '',
  ].join('\n');
  const { rules } = extract(md);
  assert.equal(rules.length, 2);
  assert.match(rules[0].text, /Standard library only → No pip dependencies/);
});

test('extract skips a table without a rule-like header', () => {
  const md = [
    '## Domains',
    '',
    '| Directory | Category | Current Count |',
    '|-----------|----------|----------------|',
    '| engineering/ | POWERFUL-tier | 35 |',
    '',
  ].join('\n');
  const { rules } = extract(md);
  assert.equal(rules.length, 0);
});

test('extract skips bullets and tables inside fenced code blocks', () => {
  const md = [
    '## Example',
    '',
    '```yaml',
    '- this is not a rule',
    '| fake | table |',
    '```',
    '',
    '- but this must be checked',
    '',
  ].join('\n');
  const { rules } = extract(md);
  assert.equal(rules.length, 1);
  assert.match(rules[0].text, /must be checked/);
});

test('a "#"-prefixed comment inside a fence is not mistaken for a heading', () => {
  const md = [
    '## Validate before submitting',
    '',
    '```bash',
    '# Structure validation',
    'python3 scripts/skill_validator.py <path>',
    '',
    '# Security audit',
    'python3 scripts/skill_security_auditor.py <path> --strict',
    '```',
    '',
    '- must pass before opening a PR',
    '',
  ].join('\n');
  const { rules, commands } = extract(md);
  // Both the rule and both commands must land under the one real section —
  // a false heading split would strand the bullet in an orphaned section
  // titled "Structure validation" or drop the second command's context.
  assert.equal(rules.length, 1);
  assert.equal(rules[0].section, 'Validate before submitting');
  assert.ok(commands.some((c) => c.includes('skill_validator.py')));
  assert.ok(commands.some((c) => c.includes('skill_security_auditor.py')));
});

test('extract collects `--json`/validator commands named in fences and inline text', () => {
  const md = [
    '## Validation',
    '',
    'Run `python3 script.py --help` before opening a PR.',
    '',
    '```bash',
    'python3 engineering/skill-tester/scripts/skill_validator.py <path> --json',
    'mkdir -p engineering/my-skill',
    '```',
    '',
  ].join('\n');
  const { commands } = extract(md);
  assert.ok(commands.some((c) => c.includes('skill_validator.py')));
  assert.ok(!commands.some((c) => c.includes('mkdir')));
});

test('extract recognizes underscored tool names like skill_validator.py', () => {
  const md = [
    '## Quality Validation',
    '',
    '```bash',
    'python3 engineering/skill-tester/scripts/skill_validator.py <path> --json',
    'python3 engineering/skill-security-auditor/scripts/skill_security_auditor.py <path> --strict',
    '```',
    '',
  ].join('\n');
  const { commands } = extract(md);
  assert.ok(commands.some((c) => c.includes('skill_validator.py')));
  assert.ok(commands.some((c) => c.includes('skill_security_auditor.py')));
});

test('a paragraph ending in ":" is a lead-in, not a rule', () => {
  const md = `## Checks\n\nBefore submitting, verify your skill passes these checks:\n\n- passes --help\n`;
  const { rules } = extract(md);
  assert.equal(rules.length, 1);
  assert.match(rules[0].text, /passes --help/);
});

test('excluded sections never contribute rules', () => {
  const md = `## Recognition\n\nContributors must be credited in commit messages.\n`;
  const { rules } = extract(md);
  assert.equal(rules.length, 0);
  assert.ok(EXCLUDED_SECTIONS.has('Recognition'));
});

// --- buildContext ------------------------------------------------------------

test('buildContext reports when nothing was extracted from any source', () => {
  const ctx = buildContext('commit', [{ source: 'CONTRIBUTING.md', rules: [], commands: [] }]);
  assert.match(ctx, /Could not extract any rules/);
  assert.match(ctx, /needs its parser updated/);
});

test('buildContext groups rules by source and section, and lists commands once', () => {
  const ctx = buildContext('push', [
    {
      source: 'CONTRIBUTING.md',
      rules: [{ section: 'Target Branch', text: 'All PRs must target dev' }],
      commands: ['npm test'],
    },
    {
      source: 'CONVENTIONS.md',
      rules: [{ section: 'SKILL.md Format', text: 'Only name and description allowed' }],
      commands: ['npm test'],
    },
  ]);
  assert.match(ctx, /## CONTRIBUTING\.md/);
  assert.match(ctx, /## CONVENTIONS\.md/);
  assert.match(ctx, /Target Branch:/);
  assert.match(ctx, /All PRs must target dev/);
  assert.equal(ctx.match(/npm test/g).length, 1);
});

// --- real repo files ----------------------------------------------------------

test('CONTRIBUTING.md and CONVENTIONS.md both still extract a non-empty rule set', () => {
  for (const name of ['CONTRIBUTING.md', 'CONVENTIONS.md']) {
    const markdown = readFileSync(join(repoRoot, name), 'utf8');
    const { rules } = extract(markdown);
    assert.ok(rules.length > 5, `expected several rules from ${name}, got ${rules.length}`);
  }
});

test('CONVENTIONS.md extraction surfaces the hard PR-target and plugin.json rules', () => {
  const markdown = readFileSync(join(repoRoot, 'CONVENTIONS.md'), 'utf8');
  const { rules } = extract(markdown);
  const texts = rules.map((r) => r.text).join('\n');
  assert.match(texts, /dev/i);
  assert.match(texts, /author.*object|object.*author/i);
});

import subprocess

def sh(*a):
    return subprocess.run(a, check=True, text=True, capture_output=True)

def checkout(branch):
    sh('git', 'fetch', 'origin', branch)
    sh('git', 'checkout', '-B', branch, 'origin/' + branch)

def rep(path, old, new):
    s = open(path, encoding='utf-8').read()
    if new in s:
        return False
    if s.count(old) != 1:
        raise SystemExit('anchor count ' + str(s.count(old)) + ' in ' + path + ': ' + old[:70])
    open(path, 'w', encoding='utf-8').write(s.replace(old, new, 1))
    return True

def commit(msg):
    sh('git', 'add', '-A')
    r = subprocess.run(['git', 'diff', '--cached', '--quiet'])
    if r.returncode == 0:
        print('nothing to commit: ' + msg)
        return
    sh('git', 'commit', '-m', msg)
    sh('git', 'push', 'origin', 'HEAD')
    print('committed ' + msg + ' ' + sh('git', 'rev-parse', 'HEAD').stdout.strip())

# PR 289 commands.mdx
checkout('docs/validate-portals-helper')
p = 'content/docs/reference/commands.mdx'
rep(p,
    'These run in a terminal from the career-ops folder, not in the chat, and use no AI tokens. Each one that lists results prints a readable table with `--summary`.',
    'These run in a terminal from the career-ops folder, not in the chat. The first five are read-only and use no AI tokens; each script that lists results prints a readable table with `--summary`. `npm run ui` is the exception: its drafting and evaluation actions call your AI CLI and use tokens.')
row = '| `npm run validate:portals` | Checks the shape of `portals.yml`, names each problem with the setting it is in, and exits 1 on an error. It catches an unknown or misspelled top-level key, a filter block with the wrong shape or an unknown field, a keyword that is not text or is empty, a bad URL, an unknown `provider`, a `parser` without `command`, and an `enabled` that is not `true` or `false`. A duplicate enabled company or board name is a warning. |'
lines = open(p, encoding='utf-8').read().split('\n')
idx = [i for i, l in enumerate(lines) if l.startswith('| `npm run validate:portals` |')]
if len(idx) != 1:
    raise SystemExit('validate:portals row count ' + str(len(idx)))
if lines[idx[0]] != row:
    lines[idx[0]] = row
    open(p, 'w', encoding='utf-8').write('\n'.join(lines))
commit('docs(commands): describe validate:portals as in v2.0.0 and scope the token claim')

# PR 286 scan-job-portals.mdx
checkout('docs/scan-history-options')
p = 'content/docs/introduction/guides/scan-job-portals.mdx'
rep(p,
    'By default a URL recorded in `data/scan-history.tsv` is never added again,',
    'By default a URL the scanner has already added is not added again,')
rep(p,
    'same address reaches you again. Statuses that can never fix themselves, such as a blocked host or a malformed URL, stay deduplicated forever.',
    'same address can reach you again. It releases the history entry only: a URL still in an open row of `data/pipeline.md` or in `data/applications.md` stays deduplicated. Statuses that can never fix themselves, such as a blocked host or a malformed URL, stay deduplicated forever.')
rep(p,
    'compared as the set of those cities.',
    'compared as the set of those cities. When `location_filter.workplace_policy` is set as an object and `dedup_include_location` is left out, the city is included anyway; set `dedup_include_location: false` to turn that off.')
commit('docs(scan): qualify recheck_after_days and note the workplace_policy fallback')

# PR 287 CLI list and FAQ
checkout('docs/supported-clis-new-clis')
rep('content/docs/supported-clis.mdx',
    'career-ops works first-class with **Claude Code, Cursor, Codex, OpenCode, Pi, Antigravity CLI, Grok Build CLI, Qwen, Kimi, Hermes Agent, GitHub Copilot CLI, Oh My Pi, DeepSeek Harness, MiniMax Code, and AtomCode** \u2014 fifteen AI coding CLIs.',
    'career-ops works first-class with **Claude Code, Cursor, Codex, OpenCode, Pi, Antigravity CLI, Grok Build CLI, Qwen, Kimi, Hermes Agent, GitHub Copilot CLI, Oh My Pi, and DeepSeek Harness** \u2014 thirteen AI coding CLIs.')
rep('content/docs/claude-code.mdx',
    'career-ops also runs in Cursor, Codex, OpenCode, Pi, Antigravity CLI, Grok Build CLI, Qwen, Kimi, Hermes Agent, GitHub Copilot CLI, Oh My Pi, DeepSeek Harness, MiniMax Code and AtomCode.',
    'career-ops also runs in Cursor, Codex, OpenCode, Pi, Antigravity CLI, Grok Build CLI, Qwen, Kimi, Hermes Agent, GitHub Copilot CLI, Oh My Pi and DeepSeek Harness.')
rep('content/docs/index.mdx',
    'career-ops works with [fifteen CLIs first-class](/docs/supported-clis)',
    'career-ops works with [thirteen CLIs first-class](/docs/supported-clis)')
rep('content/docs/faq.mdx',
    'career-ops works first-class with eleven AI coding CLIs: Claude Code, Cursor, Codex, OpenCode, Pi, Antigravity CLI, Grok Build CLI, Qwen, Kimi, Hermes Agent, and GitHub Copilot CLI (Gemini CLI remains only as a legacy wrapper).',
    'career-ops works first-class with thirteen AI coding CLIs: Claude Code, Cursor, Codex, OpenCode, Pi, Antigravity CLI, Grok Build CLI, Qwen, Kimi, Hermes Agent, GitHub Copilot CLI, Oh My Pi, and DeepSeek Harness (Gemini CLI remains only as a legacy wrapper).')
sh('node', 'scripts/faq-from-mdx.mjs')
sh('node', 'scripts/faq-from-mdx.mjs', '--check')
commit('docs(clis): list the thirteen CLIs in v2.0.0 and keep the FAQ in sync')

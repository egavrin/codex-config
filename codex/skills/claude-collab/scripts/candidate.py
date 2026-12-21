"""Isolated source projections and local acceptance checks for Claude Collab."""

import difflib
import json
import math
import os
import re
import tempfile
import time
import unicodedata
from contextlib import contextmanager
from pathlib import Path

import bridge as b

SANDBOX = '/usr/bin/sandbox-exec'


def require(condition, reason, stage='packet'):
    if not condition:
        b.fail(reason, stage, reason)


def fingerprint(value):
    return b.digest(json.dumps(value, sort_keys=True, ensure_ascii=False).encode())


def hashes(files):
    return {p: b.digest(v.encode()) if v is not None else None for p, v in files.items()}


def take(root, paths):
    files = {}
    for rel in paths:
        p = b.contained(root, rel)
        if p.exists():
            b.checked_text(p)
            files[rel] = p.read_bytes().decode('utf-8')
        else:
            files[rel] = None
    return files


def valid_scopes(packets, support):
    writes = set()
    reads = set(support)
    names = {}
    for pkt in packets:
        own = set(pkt['scope'])
        sources = set(pkt['sources']) | {entry['path'] for entry in pkt['project_instructions']}
        sources -= own
        require(not (writes & (own | sources) or own & reads), 'dependent_scopes')
        writes.update(own)
        reads.update(sources)
    for path in writes | reads:
        b.relative_path(path)
        key = unicodedata.normalize('NFD', path).casefold()
        require(key not in names and not set(Path(key).parts) & {'.git', '.ssh', '.aws'}, 'path_alias')
        names[key] = path
    require(not any(str(parent) in names for key in names for parent in Path(key).parents), 'path_alias')


@contextmanager
def projection(files):
    with tempfile.TemporaryDirectory(prefix='cascade-copy-') as name:
        root = Path(name).resolve()
        for rel, text in files.items():
            if text is not None:
                path = b.contained(root, rel)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(text.encode())
        yield root


def git_env():
    return dict(
        PATH='/usr/bin:/bin',
        GIT_CONFIG_GLOBAL='/dev/null',
        GIT_CONFIG_NOSYSTEM='1',
        GIT_TERMINAL_PROMPT='0',
        LC_ALL='C',
    )


def difference(base, now):
    """Emit one text patch, including additions, deletions and missing final newlines."""
    parts = []
    for path, old in base.items():
        new = now[path]
        if old == new:
            continue
        lines = difflib.unified_diff(
            (old or '').splitlines(True),
            (new or '').splitlines(True),
            'a/' + path if old is not None else '/dev/null',
            'b/' + path if new is not None else '/dev/null',
        )
        for line in lines:
            parts.append(line if line.endswith('\n') else line + '\n\\ No newline at end of file\n')
    return ''.join(parts)


def recount(raw, original):
    """Only numeric hunk headers can change. Every old span must be unique."""
    require(raw.endswith('\n') and '\r' not in raw and '\0' not in raw, 'invalid_patch', 'patch')
    lines = raw.split('\n')[:-1]
    result = []
    seen = set()
    i = 0
    while i < len(lines):
        path = lines[i].removeprefix('--- a/')
        require(
            path in original
            and original[path] is not None
            and path not in seen
            and lines[i : i + 2] == ['--- a/' + path, '+++ b/' + path],
            'unsafe_recount',
            'patch',
        )
        seen.add(path)
        result.extend(lines[i : i + 2])
        i += 2
        old = original[path].splitlines(True)
        end = offset = 0
        while i < len(lines) and lines[i].startswith('@@ '):
            require(
                re.fullmatch(r'@@ -\d+(?:,\d+)? \+\d+(?:,\d+)? @@.*', lines[i]), 'bad_header', 'patch'
            )
            i += 1
            start = i
            while i < len(lines) and not lines[i].startswith(('@@ ', '--- a/')):
                require(lines[i][:1] in (' ', '+', '-'), 'bad_hunk', 'patch')
                i += 1
            body = lines[start:i]
            before = [line[1:] + '\n' for line in body if line[0] != '+']
            after = [line[1:] + '\n' for line in body if line[0] != '-']
            require(bool(before) and before != after, 'no_preimage', 'patch')
            matches = [
                j
                for j, first in enumerate(old)
                if first == before[0] and old[j : j + len(before)] == before
            ]
            require(len(matches) == 1 and matches[0] >= end, 'ambiguous_preimage', 'patch')
            at = matches[0]
            result.append(f'@@ -{at + 1},{len(before)} +{at + offset + bool(after)},{len(after)} @@')
            result.extend(body)
            end = at + len(before)
            offset += len(after) - len(before)
        require(end, 'empty_hunk', 'patch')
    return '\n'.join(result) + '\n'


def apply(files, patch, recover=False):
    """Apply in a private projection only. Never invoke Git in the user's index."""
    b.inspect_content(patch)
    require(patch.strip(), 'empty_patch', 'patch')
    with projection(files) as work:
        env = git_env()
        env['GIT_CEILING_DIRECTORIES'] = str(work.parent)
        baseline = hashes(files)
        validated = patch
        try:
            changed = b.validate_patch(patch, work, baseline, env, strict_positions=True)
        except b.BridgeError:
            if not recover:
                raise
            validated = recount(patch, files)
            changed = b.validate_patch(validated, work, baseline, env, strict_positions=True)
        code, _, _ = b.execute(
            ['git', 'apply', '--whitespace=error', '-'], work, env, 20, validated.encode()
        )
        require(not code, 'application_failed', 'patch')
        require(
            all(
                not p.is_symlink() and (p.is_dir() or p.relative_to(work).as_posix() in files)
                for p in work.rglob('*')
            ),
            'scope_violation',
            'patch',
        )
        updated = take(work, files)
        require(
            set(changed) == {p for p in files if files[p] != updated[p]}, 'unexpected_change', 'patch'
        )
        return updated, validated


def manifest(path, count):
    require(path is not None and Path(SANDBOX).is_file(), 'missing_check_runner')
    obj = json.loads(b.checked_text(path))
    require(
        isinstance(obj, dict) and set(obj) == {'support', 'focused', 'integrated', 'timeout'},
        'invalid_checks',
    )
    b.string_list(obj['support'], 'support')
    budget = obj['timeout']
    require(
        type(budget) in (float, int) and math.isfinite(budget) and budget > 0, 'invalid_check_timeout'
    )
    groups = obj['focused']
    require(
        isinstance(groups, list) and len(groups) == count and isinstance(obj['integrated'], list),
        'missing_checks',
    )
    for group in groups + ([obj['integrated']] if count > 1 or obj['integrated'] else []):
        require(isinstance(group, list) and bool(group), 'missing_checks')
        for argv in group:
            b.string_list(argv, 'argv')
            require(
                argv
                and Path(argv[0]).is_absolute()
                and Path(argv[0]).is_file()
                and os.access(argv[0], os.X_OK)
                and all('\0' not in a for a in argv),
                'invalid_check_command',
            )
    return obj


def checks(commands, files, timeout, allow_timeout=False):
    """Only the host's local, explicit argument vectors can start a check."""
    rows = []
    with projection(files) as work, tempfile.TemporaryDirectory(prefix='cascade-scratch-') as temp:
        scratch = Path(temp).resolve()
        # The test copy is read-only. Hide users' homes and other temporary runs.
        profile = (
            '(version 1)(allow default)(deny network* file-write* appleevent-send)'
            '(deny file-read* (subpath "/Users") (subpath "/private/tmp")'
            ' (subpath "/private/var/folders") (subpath "/Volumes") (subpath "/private/var/root")'
            ' (subpath ' + json.dumps(str(Path.home().resolve())) + '))'
            '(deny mach-lookup (global-name "com.apple.securityd") (global-name "com.apple.securityd.xpc"))'
            '(allow file-read-metadata)(allow file-read* (subpath ' + json.dumps(str(work)) + '))'
            '(allow file-read* file-write* (subpath ' + json.dumps(str(scratch)) + '))'
            '(allow file-write* (literal "/dev/null"))'
        )
        env = dict(
            git_env(),
            HOME=str(scratch),
            TMPDIR=str(scratch),
            PYTHONDONTWRITEBYTECODE='1',
            PYTHON_DOTENV_DISABLED='1',
            LANG='en_US.UTF-8',
        )
        for index, argv in enumerate(commands):
            started = time.monotonic()
            try:
                code, out, _ = b.execute([SANDBOX, '-p', profile, *argv], work, env, timeout)
            except b.BridgeError as exc:
                if not allow_timeout or b.classify(exc, 'checks')[1] != 'inactivity_timeout':
                    raise
                seconds = round(time.monotonic() - started, 3)
                rows.append(
                    dict(index=index, passed=False, exit=None, example='timeout', seconds=seconds)
                )
                continue
            require(code in (0, 1), 'check_runner_failed', 'checks')
            row = dict(
                index=index,
                passed=code == 0,
                exit=code,
                stdout_sha256=b.digest(out.encode()),
                seconds=round(time.monotonic() - started, 3),
            )
            if code:
                # The author of the check opts in to a short, public failure example.
                details = [s[17:][:300] for s in out.splitlines() if s.startswith('CASCADE_FEEDBACK ')]
                if details:
                    row['example'] = ' | '.join(details[:3])
                    b.inspect_content(row['example'])
            rows.append(row)
    return rows

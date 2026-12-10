"""Read-only scope enforcement for the immutable reviewed PR89 inheritance."""


def validate_scope(git, change, original_base, inheritance_base, reviewed_core):
    # Both pins must be ancestors; never select a moving branch or current HEAD.
    assert git('merge-base', original_base, inheritance_base) == [original_base], 'inheritance ancestry'
    assert git('merge-base', inheritance_base, 'HEAD') == [inheritance_base], 'checkpoint ancestry'
    # Preserve the original committed-core guard and cover index/worktree drift too.
    assert not git('diff', '--name-only', reviewed_core, 'HEAD', '--', 'pkg/outbox'), 'committed core drift'
    assert not git('diff', '--name-only', reviewed_core, '--', 'pkg/outbox'), 'working core drift'
    paths = set(git('diff', '--name-only', inheritance_base))
    untracked = set(git('ls-files', '--others', '--exclude-standard'))
    assert not any(p.startswith('pkg/outbox/') for p in untracked), 'untracked core drift'
    paths.update(untracked)
    assert all(p.startswith(change + '/') or p.startswith('pkg/outbox/') for p in paths), paths

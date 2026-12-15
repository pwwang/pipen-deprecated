# pipen-deprecated property tests

Purpose: verify general invariants of the deprecation-warning plugin over
arbitrary process names, marker strings, inheritance depths and multiple
inheritance shapes (own/inherited marks, first deprecated base, unmarked
trees, idempotency, no metadata mutation, plugin-hook consistency).
The supplied `fixes.json` has `fix_commits: []`, so `mapping.json` has empty
`tests`/`commits`; this suite is unmapped current-behaviour coverage.

Run from the worktree root:

```bash
/home/pwwang/github/pipen-deprecated/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q
```

Hypothesis settings: `max_examples=50`, `deadline=None`, `database=None`
(`SETTINGS` in `test_deprecation_invariants.py`); offline, deterministic.

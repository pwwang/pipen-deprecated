# Mapping — pipen-deprecated

- Repo: `pipen-deprecated`
- Branch: `property-tests`
- Base: `origin/master`
- Command: `/home/pwwang/github/pipen-deprecated/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- Test count: 0 mapped tests (property suite contains 10 collected tests, all unmapped)

## Input summary

The supplied `/home/pwwang/github/.opt-run/property/pipen-deprecated/fixes.json`
contains `"total_commits": 15` and `"fix_commits": []`. It lists no historical
fix commits, so there are no fixes to map: `mapping.json` has empty `tests`
and `commits` arrays. No pre-fix verification is claimed.

## Per-test sections (mapped)

None — no fix commits were supplied, so no test has a `primary_fix` /
`pre_fix_commit`.

## Unmapped property test suite

These tests encode current invariants of `pipen_deprecated._deprecate_proc`
and `PipenDeprecatedPlugin` and are intentionally not mapped to any commit:

| Nodeid | Invariant |
|--------|-----------|
| `tests/property/test_deprecation_invariants.py::test_own_mark_warns_exactly_once_with_formatted_message` | A process with its own truthy marker logs exactly one warning formatted with that class and leaves its marker unmutated. |
| `tests/property/test_deprecation_invariants.py::test_deprecation_inherits_from_any_distance_ancestor` | An unmarked descendant of a deprecated ancestor warns once, formatting the marker with the class that carries it, without inheriting `__meta__`. |
| `tests/property/test_deprecation_invariants.py::test_first_deprecated_base_wins_in_multiple_inheritance` | With several bases, the first deprecated base in `__bases__` order supplies the warning and it is logged once. |
| `tests/property/test_deprecation_invariants.py::test_undeprecated_hierarchies_never_warn` | Unmarked hierarchies (including non-Proc mixins) never warn, and mixed ones warn exactly once for the first marked Proc base. |
| `tests/property/test_deprecation_invariants.py::test_warning_calls_are_idempotent_and_do_not_mutate_mark` | Repeated `_deprecate_proc` calls emit identical warnings without mutating class metadata. |
| `tests/property/test_deprecation_invariants.py::test_plugin_hook_matches_direct_call` | `PipenDeprecatedPlugin.on_proc_start` produces the same warning call as calling `_deprecate_proc` directly. |
| `tests/property/test_deprecation_invariants.py::test_falsy_mark_behaves_like_unmarked[False]` | Falsy markers behave as if unmarked. |
| `tests/property/test_deprecation_invariants.py::test_falsy_mark_behaves_like_unmarked[None]` | Falsy markers behave as if unmarked. |
| `tests/property/test_deprecation_invariants.py::test_falsy_mark_behaves_like_unmarked[]` | Falsy markers behave as if unmarked. |
| `tests/property/test_deprecation_invariants.py::test_module_exports_plugin_singleton` | The module exports the plugin singleton and a logging-compatible logger. |

## Per-commit table

No commits listed in `fixes.json` (`fix_commits` is empty); therefore zero
commit rows.

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|

Summary: 0 mapped tests; .

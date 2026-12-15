# Implicit invariants — `pipen-deprecated`

Scope: `pipen-deprecated` deprecation warning plugin.

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | `_deprecate_proc` warns at most once per `on_proc_start`, using the class's own `deprecated` mark or the first deprecated base in `__bases__` (the marker string is formatted with the class that carries the mark) | `pipen_deprecated.py:12-34` | proven | No | Argument: `get_marked(proc, 'deprecated')` checked first (14); if absent recurses over `proc.__bases__` skipping `Proc`/non-Proc (17-23), returning on first True; on warning logs `depr.format(proc=proc)` (32-33, where `proc` is the marked base in the recursive call) and returns True. Passing test `test_deprecated_subclass_warns_once`. |
| INV-2 | Deprecation marks are not inherited to subclasses | `pipen_deprecated.py:14-24; pipen/utils.py:748-768; pipen/proc.py:370` | argued-only | No | Argument: `get_marked` reads `cls.__meta__` directly; `Proc.__init_subclass__` resets `cls.__meta__` for each Proc subclass (proc.py:370), so a subclass without an own mark has no inherited `deprecated`; the recursive base scan in `_deprecate_proc` supplies the inheritance semantics explicitly. Argued-only cross-repo. |
| INV-3 | `deprecated=True` uses the built-in message; a string marker is `.format(proc=proc)`-rendered | `pipen_deprecated.py:26-33` | proven | No | Argument: lines 26-30 replace True with the default sentence; line 32 formats with `proc=proc`. Passing test `test_deprecated_marker_format`. |

## Details
### INV-1
- Invariant: `_deprecate_proc` warns at most once per `on_proc_start`, using the class's own `deprecated` mark or the first deprecated base in `__bases__` (the marker string is formatted with the class that carries the mark)
- Location: `pipen_deprecated.py:12-34`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: `get_marked(proc, 'deprecated')` checked first (14); if absent recurses over `proc.__bases__` skipping `Proc`/non-Proc (17-23), returning on first True; on warning logs `depr.format(proc=proc)` (32-33, where `proc` is the marked base in the recursive call) and returns True. Passing test `test_deprecated_subclass_warns_once`.

### INV-2
- Invariant: Deprecation marks are not inherited to subclasses
- Location: `pipen_deprecated.py:14-24; pipen/utils.py:748-768; pipen/proc.py:370`
- Status: **argued-only**
- Optimization relevance: No
- Evidence: Argument: `get_marked` reads `cls.__meta__` directly; `Proc.__init_subclass__` resets `cls.__meta__` for each Proc subclass (proc.py:370), so a subclass without an own mark has no inherited `deprecated`; the recursive base scan in `_deprecate_proc` supplies the inheritance semantics explicitly. Argued-only cross-repo.

### INV-3
- Invariant: `deprecated=True` uses the built-in message; a string marker is `.format(proc=proc)`-rendered
- Location: `pipen_deprecated.py:26-33`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: lines 26-30 replace True with the default sentence; line 32 formats with `proc=proc`. Passing test `test_deprecated_marker_format`.

"""General property tests for pipen-deprecated's deprecation warnings.

These encode invariants of the deprecation-warning behaviour that hold for any
process hierarchy and any deprecation marker (not just particular examples):

* exactly one warning per deprecated process (own mark or nearest deprecated
  ancestor / first deprecated base in MRO order),
* string markers are formatted with the process class that carries the mark,
* ``deprecated=True`` uses the built-in message,
* unmarked processes never warn, and non-Proc bases are ignored safely,
* markers/class metadata are never mutated, and repeated calls are idempotent,
* the plugin hook and ``_deprecate_proc`` agree.
"""

from __future__ import annotations

import asyncio

import pytest
from hypothesis import given, settings, strategies as st

from pipen import Proc
from pipen.utils import mark

import pipen_deprecated
from pipen_deprecated import (
    PipenDeprecatedPlugin,
    _deprecate_proc,
    logger,
)

SETTINGS = settings(max_examples=50, deadline=None, database=None)

SAFE_ALPHABET = list("abcXYZ 0123456789_-.é中😀")
_safe_text = st.text(alphabet=st.sampled_from(SAFE_ALPHABET), min_size=1, max_size=10)
_names = st.builds(
    lambda a, b: "P" + a + b,
    st.text(alphabet=st.sampled_from(list("abcXYZ_.")), max_size=6),
    st.text(alphabet=st.sampled_from(list("abcXYZ0123456789_.-")), max_size=6),
)


@st.composite
def _messages(draw):
    """Strings usable as format templates (literal text plus safe placeholders)."""
    text = draw(_safe_text)
    kind = draw(st.integers(min_value=0, max_value=4))
    if kind == 0:
        return "{proc} " + text
    if kind == 1:
        return "{proc.name} is deprecated: " + text
    if kind == 2:
        return "Process {proc.__name__} - " + text
    if kind == 3:
        return "{proc} / {proc.name} / " + text
    return text


@st.composite
def _markers(draw):
    """Either the boolean True marker or an arbitrary format string marker."""
    if draw(st.booleans()):
        return True
    return draw(_messages())


class RecordingProc:
    """Minimal duck-typed process object recording log calls."""

    def __init__(self):
        self.calls = []

    def log(self, level, msg, *args, **kwargs):
        self.calls.append((level, msg, args, kwargs))


def _root_base(name: str = "RootProc"):
    """Fresh, unmarked minimal Process class."""
    return type(
        name,
        (Proc,),
        {
            "input": "invar:var",
            "input_data": [1],
            "output": "outvar:var",
            "script": "echo ok",
        },
    )


def _with_mark(cls, marker):
    mark(deprecated=marker)(cls)
    return cls


def _expected_message(marker, proc_cls):
    if marker is True:
        return (
            "This is process is [bold][yellow]DEPRECATED[/yellow][/bold] and "
            "will be removed in a future release."
        )
    return marker.format(proc=proc_cls)


@SETTINGS
@given(name=_names, marker=_markers())
def test_own_mark_warns_exactly_once_with_formatted_message(name, marker):
    cls = _with_mark(type(name, (_root_base(),), {}), marker)
    obj = RecordingProc()

    result = _deprecate_proc(obj, cls)

    assert result is True
    assert len(obj.calls) == 1
    level, msg, args, kwargs = obj.calls[0]
    assert level == "warning"
    assert msg == _expected_message(marker, cls)
    assert kwargs == {"logger": logger}
    # The marker itself is never rewritten by warning formatting.
    assert cls.__meta__["deprecated"] == marker


@SETTINGS
@given(name=_names, marker=_markers(), depth=st.integers(min_value=1, max_value=4))
def test_deprecation_inherits_from_any_distance_ancestor(name, marker, depth):
    ancestor = _with_mark(type(name, (_root_base(),), {}), marker)
    current = ancestor
    for idx in range(depth):
        current = type(f"{name}_sub{idx}", (current,), {})

    obj = RecordingProc()
    assert _deprecate_proc(obj, current) is True
    assert len(obj.calls) == 1
    level, msg, args, kwargs = obj.calls[0]
    assert level == "warning"
    # Formatting uses the class that actually carries the mark.
    assert msg == _expected_message(marker, ancestor)
    assert kwargs == {"logger": logger}
    # Unmarked subclasses do not acquire the parent's mark themselves.
    assert "deprecated" not in current.__meta__


@SETTINGS
@given(name=_names, marker=_markers())
def test_first_deprecated_base_wins_in_multiple_inheritance(name, marker):
    root = _root_base()
    first = _with_mark(type(name + "First", (root,), {}), marker)
    second = _with_mark(
        type(name + "Second", (root,), {}),
        "{proc.name}-second",
    )
    plain = type(name + "Plain", (Proc,), {})
    mixed = type(name + "Mixed", (first, second, plain), {})

    obj = RecordingProc()
    assert _deprecate_proc(obj, mixed) is True
    assert len(obj.calls) == 1
    assert obj.calls[0][1] == _expected_message(marker, first)


@SETTINGS
@given(
    name=_names,
    first_marked=st.booleans(),
    second_marked=st.booleans(),
    non_proc_base=st.booleans(),
)
def test_undeprecated_hierarchies_never_warn(
    name, first_marked, second_marked, non_proc_base
):
    root = _root_base()
    bases = (root,)
    first = type(name + "A", bases, {})
    second = type(name + "B", bases, {})
    if first_marked:
        _with_mark(first, True)
    if second_marked:
        _with_mark(second, "B deprecated")

    mixin = type(name + "Mixin", (), {})
    bases = (mixin, first, second) if non_proc_base else (first, second)
    child = type(name + "Child", bases, {})
    # Only first/second are Proc bases; mixin is ignored. If either is marked,
    # the child warns exactly once; otherwise it never warns.
    expected = first_marked or second_marked
    obj = RecordingProc()
    result = _deprecate_proc(obj, child)

    assert result is expected
    assert len(obj.calls) == (1 if expected else 0)
    if expected:
        expected_cls = first if first_marked else second
        expected_marker = True if first_marked else "B deprecated"
        assert obj.calls[0][1] == _expected_message(expected_marker, expected_cls)


@SETTINGS
@given(name=_names, marker=_markers())
def test_warning_calls_are_idempotent_and_do_not_mutate_mark(name, marker):
    cls = _with_mark(type(name, (_root_base(),), {}), marker)
    obj = RecordingProc()
    before_meta = dict(cls.__meta__)

    assert _deprecate_proc(obj, cls) is True
    assert _deprecate_proc(obj, cls) is True

    assert len(obj.calls) == 2
    assert obj.calls[0] == obj.calls[1]
    assert cls.__meta__ == before_meta


@SETTINGS
@given(name=_names, marker=_markers())
def test_plugin_hook_matches_direct_call(name, marker):
    cls = _with_mark(type(name, (_root_base(),), {}), marker)
    obj = RecordingProc()
    direct = _deprecate_proc(obj, cls)

    record_logs = []

    def log(self, level, msg, *args, **kwargs):
        record_logs.append((level, msg, args, kwargs))

    recorder_cls = type(name + "Recorder", (cls,), {"log": log})
    inst = object.__new__(recorder_cls)
    plugin = PipenDeprecatedPlugin()
    asyncio.run(plugin.on_proc_start(inst))

    assert direct is True
    assert len(record_logs) == 1
    assert record_logs[0] == obj.calls[0]
    assert plugin.name == "deprecated"
    assert plugin.__version__ == pipen_deprecated.__version__


@pytest.mark.parametrize("falsy_marker", [False, None, ""])
def test_falsy_mark_behaves_like_unmarked(falsy_marker):
    cls = _with_mark(type("FalsyProc", (_root_base(),), {}), falsy_marker)
    obj = RecordingProc()
    assert _deprecate_proc(obj, cls) is False
    assert obj.calls == []


def test_module_exports_plugin_singleton():
    assert isinstance(pipen_deprecated.pipen_deprecated_plugin, PipenDeprecatedPlugin)
    assert pipen_deprecated.pipen_deprecated_plugin.name == "deprecated"
    # The module-level logger exposes the logging interface used by the plugin.
    assert callable(getattr(logger, "warning", None))

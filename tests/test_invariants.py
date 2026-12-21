from unittest.mock import MagicMock

from pipen import Proc
from pipen.utils import mark
from pipen_deprecated import _deprecate_proc


@mark(deprecated="Old {proc.__name__}, use another.")
class OldProc(Proc):
    pass


class SubProc(OldProc):
    pass


def test_deprecated_subclass_warns_once():
    obj = MagicMock()
    assert _deprecate_proc(obj, SubProc) is True
    assert obj.log.call_count == 1
    level, msg = obj.log.call_args[0][:2]
    assert level == "warning"
    # the warning is formatted with the base class that carries the mark
    assert "Old OldProc" in msg


def test_deprecated_marker_format():
    @mark(deprecated=True)
    class BoolProc(Proc):
        pass
    obj = MagicMock()
    assert _deprecate_proc(obj, BoolProc) is True
    assert "DEPRECATED" in obj.log.call_args[0][1]

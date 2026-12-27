"""앱 창(pywebview)에 넘기는 객체가 끝없이 따라가지는 속성을 갖지 않는지.

v1.0.2 까지는 창 객체를 공개 속성(window)으로 두어, 윈도우에서 pywebview 가
.NET 객체의 Empty.Empty.… 를 따라가다 maximum recursion depth exceeded 로 멈췄다.
"""
import base64
import inspect

import pytest

from app.__main__ import JsApi, keep_extension, save_file_types


class _Deep:
    """끝없이 새 객체를 내놓는 속성(.NET 의 Size.Empty 같은 것) 흉내"""

    @property
    def Empty(self):
        return _Deep()


def _exposed(obj, base="", seen=None, depth=0):
    """pywebview(webview/util.py get_functions)와 같은 규칙으로 화면에 내보낼 이름을 모은다."""
    seen = seen if seen is not None else set()
    assert depth < 50, "끝없이 따라갑니다: " + base
    if id(obj) in seen:
        return []
    seen.add(id(obj))
    out = []
    for name in dir(obj):
        if name.startswith("_"):
            continue
        attr = getattr(obj, name)
        full = f"{base}.{name}" if base else name
        if inspect.ismethod(attr) or inspect.isfunction(attr):
            out.append(full)
        elif inspect.isclass(attr) or (not callable(attr) and hasattr(attr, "__module__")):
            out += _exposed(attr, full, seen, depth + 1)
    return out


def test_only_functions_are_exposed_even_with_a_deep_window():
    api = JsApi()
    api._window = _Deep()  # 창 자리에 끝없는 객체를 넣어도
    assert sorted(_exposed(api)) == ["open_temp", "reveal", "save_file"]


def test_no_public_data_attributes():
    api = JsApi()
    public = [n for n in vars(api) if not n.startswith("_")]
    assert public == []


# ---------------------------------------------------------------- 저장 창에서 이름을 고쳤을 때 (v1.0.8)

class _Dialog:
    """저장 창 흉내: 고른 경로를 그대로 돌려주고, 받은 인자를 적어 둔다."""

    def __init__(self, chosen):
        self.chosen, self.kwargs = chosen, None

    def create_file_dialog(self, *args, **kwargs):
        self.kwargs = kwargs
        return self.chosen


def _save(tmp_path, typed, original="2026_제4차_회의록.hwpx", data=b"hwpx-bytes"):
    pytest.importorskip("webview")  # 앱 창 패키지가 없는 환경에서는 건너뛴다
    api = JsApi()
    api._window = _Dialog(str(tmp_path / typed))
    return api, api.save_file(original, base64.b64encode(data).decode())


def test_renamed_without_extension_gets_it_back(tmp_path):
    api, r = _save(tmp_path, "회의록수정")
    assert r["ok"] and r["path"].endswith("회의록수정.hwpx")
    assert (tmp_path / "회의록수정.hwpx").read_bytes() == b"hwpx-bytes"
    assert not (tmp_path / "회의록수정").exists()
    # 저장 창에 파일 형식을 준다(「모든 파일」만 있으면 확장자가 빠진다)
    assert api._window.kwargs["file_types"][0] == "HWPX (*.hwpx)"


def test_other_extension_is_kept_inside_the_name(tmp_path):
    _, r = _save(tmp_path, "회의록.최종")
    assert r["path"].endswith("회의록.최종.hwpx")


def test_same_extension_is_left_alone(tmp_path):
    _, r = _save(tmp_path, "회의록수정.HWPX")
    assert r["path"].endswith("회의록수정.HWPX")


def test_added_extension_never_overwrites_an_existing_file(tmp_path):
    (tmp_path / "회의록.hwpx").write_bytes(b"old")
    _, r = _save(tmp_path, "회의록")
    assert r["path"].endswith("회의록 (2).hwpx")
    assert (tmp_path / "회의록.hwpx").read_bytes() == b"old"


def test_keep_extension_without_window(tmp_path):
    assert keep_extension(str(tmp_path / "표"), "현황.xlsx").name == "표.xlsx"
    assert keep_extension(str(tmp_path / "표.xlsx"), "현황.xlsx").name == "표.xlsx"


def test_file_types_are_valid_for_pywebview():
    util = pytest.importorskip("webview.util")
    for name in ["a.hwpx", "b.xlsx", "c.pdf", "d.html", "e.zip", "이름만"]:
        for ft in save_file_types(name):
            util.parse_file_type(ft)  # 형식이 틀리면 ValueError

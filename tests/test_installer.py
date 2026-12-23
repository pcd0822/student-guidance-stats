"""설치·업데이트 스크립트 모양(v1.0.7).

install.bat 안에 「내려받아 실행하는」 파워셸 명령을 한 줄로 넣으면 보안 프로그램이 실행 자체를 막는다
("Access is denied"). 내려받기는 installer/get.ps1 에 두고 bat 은 -File 로만 부른다.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BAT = ROOT / "installer" / "install.bat"
GET = ROOT / "installer" / "get.ps1"


def test_install_bat_is_ascii_crlf_and_has_no_inline_download():
    raw = BAT.read_bytes()
    raw.decode("ascii")  # 한글이 들어가면 cmd 에서 깨진다
    assert b"\r\n" in raw and b"\n" not in raw.replace(b"\r\n", b"")
    text = raw.decode("ascii").lower()
    for word in ("invoke-webrequest", "invoke-restmethod", "expand-archive", "downloadfile", "downloadstring", " -command", "-encodedcommand"):
        assert word not in text, "install.bat 에 %s 를 넣지 않습니다(get.ps1 로)" % word
    assert '-file "%~dp0gs_get.ps1"' in text
    # 임시 폴더로 옮겨 실행할 때 get.ps1 도 함께 옮긴다
    assert 'copy /y "%~dp0get.ps1" "%temp%\\gs_get.ps1"' in text


def test_get_ps1_is_bom_crlf_and_hands_over_to_install_ps1():
    raw = GET.read_bytes()
    assert raw[:3] == b"\xef\xbb\xbf", "PowerShell 5.1 은 BOM 없는 한글 .ps1 을 깨뜨린다"
    assert b"\n" not in raw.replace(b"\r\n", b"")
    text = raw.decode("utf-8-sig")
    assert "scripts\\install.ps1" in text and "GS_SOURCE" in text and "GS_DEST" in text
    assert "archive/refs/" in text


def test_release_zip_includes_get_ps1():
    yml = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert "installer/get.ps1" in yml

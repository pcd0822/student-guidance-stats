"""대상자 명단의 정렬·「대상자 됨」 표시 기준과, 제외 등록이 없는 대상자 목록(v1.0.7). 지어낸 학생만 쓴다."""
import pytest
from fastapi.testclient import TestClient

from tests.test_batch import neis_xlsx


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DATA_DIR", str(tmp_path))
    from app import db
    db.reset_init_cache()
    from app.server import app
    with TestClient(app) as c:
        c.put("/api/settings", json={"current_year": 2026, "grades": [3], "setup_done": True})
        # 홍길동 30101: 10월 결석 3 (제외 등록 없음) / 박민수 30202: 9월 결석 3, 10월 결석 4
        files = [("9.xlsx", neis_xlsx("2026.09.01", "2026.09.30", {"박민수": (3, 0, 0, 0)})),
                 ("10.xlsx", neis_xlsx("2026.10.01", "2026.10.31", {"홍길동": (3, 0, 0, 0), "박민수": (4, 0, 0, 0)}))]
        pv = c.post("/api/upload/preview-many", files=[("files", f) for f in files]).json()
        assert c.post("/api/upload/commit-many", json={"grades": [3], "items": [{"token": p["token"]} for p in pv]}).status_code == 200
        # 박민수: 10월 결석 4회 중 서류 1회 → 서류에 없는 3회 알림
        r = c.put("/api/exclusions", json={"student_id": "30202", "months": {"10": [
            {"reason": "학원 수강", "mode": "documented", "counts": {"abs": 1}}]}})
        assert r.status_code == 200 and r.json()["new_alerts"] == 1
        yield c


def _targets(c, months):
    return c.get("/api/dashboard", params={"grade": 3, "lookup_months": "10", "target_months": months}).json()["targets"]


def test_targets_sorted_by_student_id_only(client):
    t = _targets(client, "10")
    # 「대상자 됨」 표시가 있는 학생(30202)을 위로 올리지 않는다
    assert [x["student_id"] for x in t] == ["30101", "30202"]
    assert [x["became_target"] for x in t] == [False, True]
    assert [x["has_exclusion"] for x in t] == [False, True]


def test_became_target_uses_the_same_months_as_the_list(client):
    # 10월만: 지금 3점, 서류에 없는 3회가 없었다면 0점 → 표시
    assert {x["student_id"]: x["became_target"] for x in _targets(client, "10")}["30202"] is True
    # 9~10월: 지금 6점, 서류에 없는 3회가 없었어도 9월 3점으로 대상자 → 표시 없음(알림 수는 그대로)
    row = {x["student_id"]: x for x in _targets(client, "9,10")}["30202"]
    assert row["became_target"] is False and row["alerts"] == 1


def test_acknowledged_alert_removes_the_mark(client):
    al = client.get("/api/alerts", params={"status": "open"}).json()
    client.post("/api/alerts/%d/ack" % al[0]["id"])
    row = {x["student_id"]: x for x in _targets(client, "10")}["30202"]
    assert row["became_target"] is False and row["alerts"] == 0


def test_unregistered_targets_lists_targets_without_exclusion(client):
    r = client.get("/api/exclusions/unregistered-targets")
    assert r.status_code == 200, r.text
    rows = r.json()
    # 박민수는 제외 등록이 있어 빠지고, 등록이 없는 대상자만 학번순으로 나온다
    assert [x["student_id"] for x in rows] == ["30101"]
    assert rows[0]["name"] == "홍길동" and rows[0]["score"] == 3
    assert rows[0]["records"]["10"]["abs"] == 3
    # 제외를 등록하면 목록에서 빠진다
    client.put("/api/exclusions", json={"student_id": "30101", "months": {"10": [{"reason": "숙려제", "mode": "all"}]}})
    assert client.get("/api/exclusions/unregistered-targets").json() == []

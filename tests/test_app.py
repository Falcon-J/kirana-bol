import os

os.environ["TOOL_TOKEN"] = "t"
from fastapi.testclient import TestClient

from app import app

c = TestClient(app)
AUTH = {"Authorization": "Bearer t"}


def post(path, auth=AUTH, **body):
    return c.post(f"/tools/{path}", json=body, headers=auth)


def add(sid, item, quantity):
    post("propose_item", session_id=sid, item=item, quantity=quantity)
    return post("confirm_item", session_id=sid)


def test_nothing_saved_until_confirmed_and_retry_is_safe():
    sid = "e" * 20
    post("propose_item", session_id=sid, item="maggi", quantity=2)
    assert c.get("/api/cart/" + sid).json()["items"] == []
    post("confirm_item", session_id=sid)
    assert post("confirm_item", session_id=sid).json()["items"][0]["quantity"] == 2


def test_bill_math_and_retry():
    sid = "a" * 20
    add(sid, "chini", 2)
    add(sid, "chai patti", 1)
    bill = post("make_bill", session_id=sid).json()
    assert (bill["subtotal"], bill["total_with_gst"]) == (250.0, 262.5)
    assert post("make_bill", session_id=sid).json() == bill


def test_rejects_bad_input():
    sid = "b" * 20
    assert post("propose_item", auth={}, session_id=sid, item="chini", quantity=1).status_code == 401
    assert post("propose_item", session_id=sid, item="ghee", quantity=1).status_code == 422
    assert post("propose_item", session_id=sid, item="chini", quantity=-1).status_code == 422


def test_sessions_are_separate_and_remove_works():
    add("c" * 20, "atta", 0.5)
    assert c.get("/api/cart/" + "d" * 20).json()["items"] == []
    assert post("remove_item", session_id="c" * 20, item="atta").json()["items"] == []

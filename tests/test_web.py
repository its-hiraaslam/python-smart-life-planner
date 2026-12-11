import shutil, os, pytest
from app import create_app, B


@pytest.fixture
def client(tmp_path):
    for d in ("data", "config"):
        shutil.copytree(os.path.join(B, d), tmp_path / d)
    (tmp_path / "data" / "trips.json").write_text("[]")
    (tmp_path / "data" / "budgets.json").write_text("[]")
    (tmp_path / "reports").mkdir()
    return create_app(str(tmp_path)).test_client()


J = {
    "budget": 100000,
    "travellers": 4,
    "days": 3,
    "nights": 2,
    "destination": "Murree",
    "category": "Standard",
    "departure": "Lahore",
    "transport": "Van",
    "accommodation": "Hotel",
}


def test_page_and_meta(client):
    assert (
        client.get("/").status_code == 200
        and len(client.get("/api/meta").get_json()["destinations"]) >= 9
    )


def test_plan_confirm_modify_cancel_flow(client):
    p = client.post("/api/plan", json=J).get_json()
    assert p["costs"]["total"] == 57200 and len(p["itinerary"]) == 3
    c = client.post("/api/confirm", json={}).get_json()
    assert c["id"].startswith("T")
    client.post("/api/plan", json={**J, "travellers": 8})
    assert client.post("/api/cancel", json={}).get_json()["confirmed_total"] == 57200
    assert client.get("/api/confirmed").get_json()["costs"]["total"] == 57200


def test_emergency_and_stress_use_same_costs(client):
    client.post("/api/plan", json=J)
    client.post("/api/confirm", json={})
    d = client.post("/api/disruption", json={"days": 2, "hotel": 3000, "food": 1000}).get_json()
    assert d["updated_cost"] == 57200 + 20000 and d["simulated"]
    s = client.post("/api/stress", json={"names": ["emergency"], "emergency": 1000}).get_json()
    assert s["updated"] == 58200


def test_requires_confirmed_trip(client):
    for u in ("/api/disruption", "/api/stress", "/api/pdf/trip"):
        assert client.post(u, json={}).status_code == 400


def test_over_budget_gets_verified_alternatives(client):
    p = client.post("/api/plan", json={**J, "budget": 30000, "destination": "Skardu"}).get_json()
    assert p["status"] == "Over Budget" and all(
        o["total"] <= 30000 for o in p["alternatives"]["options"]
    )


def test_bad_input_400(client):
    assert client.post("/api/plan", json={**J, "budget": -1}).status_code == 400


def test_monthly_crud_save_load_pdf(client):
    assert (
        client.post(
            "/api/month/create", json={"month": "2026-11", "type": "Home & Kitchen", "total": 50000}
        ).status_code
        == 200
    )
    client.post("/api/month/category", json={"action": "add", "name": "Pets", "planned": 500})
    client.post("/api/month/expense", json={"action": "add", "category": "Pets", "amount": 100})
    s = client.post(
        "/api/month/expense", json={"action": "edit", "id": 1, "amount": 700}
    ).get_json()
    assert s["actual"] == 700 and s["overspent"] == ["Pets"]
    assert client.post("/api/month/expense", json={"action": "delete", "id": 9}).status_code == 400
    assert (
        client.post("/api/month/save", json={}).status_code == 200
        and client.get("/api/month/list").get_json()[0]["month"] == "2026-11"
    )
    assert (
        client.post(
            "/api/month/load", json={"month": "2026-11", "type": "Home & Kitchen"}
        ).get_json()["savings"]
        == 49300
    )
    f = client.post("/api/pdf/budget", json={}).get_json()["file"]
    assert client.get("/reports/" + f).status_code == 200


def test_dashboard_real_data(client):
    assert client.get("/api/dashboard").get_json()["trip"] is None
    client.post("/api/plan", json=J)
    client.post("/api/confirm", json={})
    d = client.get("/api/dashboard").get_json()
    assert (
        d["trip"]["total"] == 57200 and d["planned_trips"] == 1 and d["trip"]["reserve_days"] >= 0
    )

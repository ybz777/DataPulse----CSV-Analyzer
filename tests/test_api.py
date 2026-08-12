"""Tests for API endpoints."""

from pathlib import Path

SAMPLE_CSV = Path(__file__).resolve().parent.parent / "sample_data" / "ecommerce.csv"


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_home_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "DataPulse" in response.text or "DATA PULSE" in response.text


def test_csv_upload(client):
    if not SAMPLE_CSV.exists():
        content = b"customer_id,order_id,quantity\nC1,O1,5\nC2,O2,3\n"
        filename = "test.csv"
    else:
        content = SAMPLE_CSV.read_bytes()
        filename = "ecommerce.csv"

    response = client.post(
        "/upload",
        files={"file": (filename, content, "text/csv")},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert "/datasets/" in response.headers["location"]


def test_invalid_upload(client):
    response = client.post(
        "/upload",
        files={"file": ("bad.txt", b"not a csv really", "text/plain")},
    )
    assert response.status_code == 400
    assert "Unsupported" in response.text or "error" in response.text.lower()


def test_dataset_dashboard_after_upload(client):
    content = b"name,age,score\nAlice,30,95\nBob,25,88\nCarol,35,92\n"
    upload_resp = client.post(
        "/upload",
        files={"file": ("people.csv", content, "text/csv")},
        follow_redirects=False,
    )
    location = upload_resp.headers["location"]
    dataset_id = location.split("/")[-1]

    response = client.get(f"/datasets/{dataset_id}")
    assert response.status_code == 200
    assert "people.csv" in response.text
    assert "Quality Score" in response.text or "quality" in response.text.lower()


def test_report_page(client):
    content = b"x,y\n1,2\n3,4\n5,6\n"
    upload_resp = client.post(
        "/upload",
        files={"file": ("tiny.csv", content, "text/csv")},
        follow_redirects=False,
    )
    dataset_id = upload_resp.headers["location"].split("/")[-1]

    response = client.get(f"/datasets/{dataset_id}/report")
    assert response.status_code == 200
    assert "Analysis Report" in response.text

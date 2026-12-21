from fastapi.testclient import TestClient

from src.api.app import app


def _make_window(times: list[str]) -> dict:
    """Build a valid Open-Meteo style hourly window payload."""
    rows = []
    for i, ts in enumerate(times):
        rows.append(
            {
                "time": ts,
                "temperature_2m": 28.0 - i * 0.5,
                "relative_humidity_2m": 70.0 + i * 3.0,
                "dew_point_2m": 22.0 + i * 0.2,
                "surface_pressure": 1010.0 - i * 0.4,
                "cloud_cover": 60.0 + i * 5.0,
                "cloud_cover_low": 30.0 + i * 4.0,
                "cloud_cover_mid": 40.0 + i * 3.0,
                "cloud_cover_high": 20.0,
                "wind_speed_10m": 10.0 + i,
                "wind_direction_10m": 200.0,
                "wind_gusts_10m": 18.0 + i,
                "precipitation": 0.0 if i < 3 else 0.4,
            }
        )
    return {"hourly_window": rows}


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["model_version"] == "v1"
    assert body["selected_model"] == "calibrated_sigmoid"
    assert body["feature_count"] == 25


def test_predict_valid_window():
    payload = _make_window(
        [
            "2026-11-30T17:00:00",
            "2026-11-30T18:00:00",
            "2026-11-30T19:00:00",
            "2026-11-30T20:00:00",
        ]
    )
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert 0.0 <= body["rain_probability_next_3h"] <= 1.0
    assert body["rain_threshold_mm"] == 0.2
    assert body["model_version"] == "v1"
    assert body["selected_model"] == "calibrated_sigmoid"


def test_predict_rejects_short_window():
    payload = _make_window(
        [
            "2026-11-30T18:00:00",
            "2026-11-30T19:00:00",
            "2026-11-30T20:00:00",
        ]
    )
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
    assert response.status_code == 422


def test_predict_rejects_duplicate_timestamps():
    payload = _make_window(
        [
            "2026-11-30T18:00:00",
            "2026-11-30T18:00:00",
            "2026-11-30T19:00:00",
            "2026-11-30T20:00:00",
        ]
    )
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
    assert response.status_code == 422
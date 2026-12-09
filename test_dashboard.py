from app import app
from mqtt_store import TelemetryStore, TOPICS
def test_valid():
    s = TelemetryStore(TOPICS)
    assert s.process_message("arduino/thermo", b'{"t":22}')
    assert s.get_snapshot()["sensors"]["arduino/thermo"]["value"] == {"t": 22}
def test_invalid_and_topic():
    s = TelemetryStore(TOPICS)
    assert not s.process_message("arduino/knob", b"")
    assert not s.process_message("arduino/unknown", b"1")
def test_routes():
    c = app.test_client()
    assert c.get("/").status_code == 200
    r = c.get("/api/telemetry")
    assert r.status_code == 200
    assert "sensors" in r.get_json()

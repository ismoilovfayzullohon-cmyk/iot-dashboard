import json, threading
from datetime import datetime, timezone
TOPICS = ["arduino/thermo", "arduino/distance", "arduino/knob", "arduino/movement", "arduino/buttons"]
class TelemetryStore:
    def __init__(self, topics=None):
        self.topics = list(topics) if topics is not None else list(TOPICS)
        self._lock = threading.Lock()
        self.connected = False
        self.broker_host = "192.168.232.253"
        self.broker_port = 1883
        self.sensors = {t: None for t in self.topics}
    def set_connected(self, status):
        with self._lock:
            self.connected = bool(status)
    def process_message(self, topic, raw_payload):
        with self._lock:
            if topic not in self.sensors:
                return False
            text = raw_payload.decode("utf-8", errors="replace").strip() if isinstance(raw_payload, bytes) else str(raw_payload).strip()
            if not text:
                return False
            try:
                parsed = json.loads(text)
            except Exception:
                try:
                    parsed = float(text) if "." in text else int(text)
                except Exception:
                    parsed = text
            self.sensors[topic] = {"value": parsed, "updated_at": datetime.now(timezone.utc).isoformat()}
            return True
    def get_snapshot(self):
        with self._lock:
            return {"connected": self.connected, "broker": {"host": self.broker_host, "port": self.broker_port}, "sensors": {k: (dict(v) if v is not None else None) for k, v in self.sensors.items()}}

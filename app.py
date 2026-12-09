import os
from flask import Flask, jsonify
from mqtt_store import TelemetryStore, TOPICS
app = Flask(__name__)
store = TelemetryStore(TOPICS)
@app.route("/")
def index(): return "IoT Dashboard OK"
@app.route("/api/telemetry")
def telemetry(): return jsonify(store.get_snapshot())
def start_mqtt():
    try:
        import paho.mqtt.client as mqtt
    except ImportError:
        return None
    host = os.environ.get("MQTT_BROKER_HOST", store.broker_host)
    port = int(os.environ.get("MQTT_BROKER_PORT", store.broker_port))
    def on_connect(c, u, f, rc, p=None):
        ok = (rc == 0) or (getattr(rc, "value", rc) == 0)
        store.set_connected(ok)
        if ok:
            for t in store.topics: c.subscribe(t)
    def on_disconnect(c, u, f_or_rc, rc=None, p=None):
        store.set_connected(False)
    def on_message(c, u, msg):
        store.process_message(msg.topic, msg.payload)
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    c.on_connect = on_connect
    c.on_disconnect = on_disconnect
    c.on_message = on_message
    c.reconnect_delay_set(min_delay=1, max_delay=15)
    try:
        c.connect_async(host, port, keepalive=60)
        c.loop_start()
    except Exception:
        store.set_connected(False)
    return c
if os.environ.get("DISABLE_MQTT") != "1":
    start_mqtt()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
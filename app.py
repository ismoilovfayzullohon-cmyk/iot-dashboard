import os
import logging
from flask import Flask, jsonify, render_template
from mqtt_store import TelemetryStore, TOPICS
app = Flask(__name__)
store = TelemetryStore(TOPICS)
logging.basicConfig(level=logging.INFO)

@app.route("/")
def index(): return render_template('dashboard.html')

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
            logging.info(f"Connected to broker at {host}:{port}")
        else:
            logging.error(f"Failed to connect to broker at {host}:{port}. Reason: {mqtt.connack_string(rc)}")
    def on_disconnect(c, u, f_or_rc, rc=None, p=None):
        store.set_connected(False)
        logging.info(f"Disconnected from broker at {host}:{port}")
    def on_message(c, u, msg):
        store.process_message(msg.topic, msg.payload)
        logging.info(f"Received message on topic {msg.topic}: {msg.payload.decode('utf-8', errors='replace')}")
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    c.on_connect = on_connect
    c.on_disconnect = on_disconnect
    c.on_message = on_message
    c.reconnect_delay_set(min_delay=1, max_delay=15)
    try:
        c.connect_async(host, port, keepalive=60)
        c.loop_start()
    except Exception as e:
        store.set_connected(False)
        logging.error(f"Failed to start MQTT client: {e}")
    return c

if os.environ.get("DISABLE_MQTT") != "1":
    start_mqtt()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

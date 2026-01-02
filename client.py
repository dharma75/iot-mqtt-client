#!/usr/bin/env python3
"""
Simple MQTT client CLI using paho-mqtt.
Features: connect, subscribe, publish, simple reconnection.
"""
import argparse
import logging
import time
import sys
import signal
import json
from typing import Optional

import paho.mqtt.client as mqtt

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("iot-mqtt-client")


class MqttClient:
    def __init__(self, host: str, port: int = 1883, client_id: Optional[str] = None,
                 username: Optional[str] = None, password: Optional[str] = None,
                 tls: bool = False, keepalive: int = 60):
        self.host = host
        self.port = port
        self.client = mqtt.Client(client_id=client_id)
        if username:
            self.client.username_pw_set(username, password)
        if tls:
            self.client.tls_set()  # Use default certs; expand if you need custom CA
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect
        self.keepalive = keepalive
        self._should_stop = False

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logger.info("Connected to broker %s:%s", self.host, self.port)
        else:
            logger.warning("Connection failed with rc=%s", rc)

    def on_disconnect(self, client, userdata, rc):
        logger.info("Disconnected (rc=%s). Will attempt reconnect.", rc)

    def on_message(self, client, userdata, msg):
        try:
            payload = msg.payload.decode("utf-8")
        except Exception:
            payload = msg.payload
        logger.info("Received topic=%s payload=%s", msg.topic, payload)

    def connect(self):
        logger.info("Connecting to %s:%s ...", self.host, self.port)
        self.client.connect(self.host, self.port, keepalive=self.keepalive)
        self.client.loop_start()

    def disconnect(self):
        logger.info("Stopping client...")
        self._should_stop = True
        try:
            self.client.loop_stop()
            self.client.disconnect()
        except Exception as e:
            logger.debug("Disconnect error: %s", e)

    def subscribe(self, topic: str, qos: int = 0):
        logger.info("Subscribing to %s (qos=%s)", topic, qos)
        self.client.subscribe(topic, qos=qos)

    def publish(self, topic: str, payload, qos: int = 0, retain: bool = False):
        if isinstance(payload, (dict, list)):
            payload = json.dumps(payload)
        logger.info("Publishing to %s payload=%s", topic, payload)
        self.client.publish(topic, payload=payload, qos=qos, retain=retain)


def main():
    parser = argparse.ArgumentParser(description="IoT MQTT Client")
    parser.add_argument("--host", required=True, help="MQTT broker host")
    parser.add_argument("--port", type=int, default=1883, help="MQTT broker port")
    parser.add_argument("--client-id", default=None, help="MQTT client id")
    parser.add_argument("--username", default=None)
    parser.add_argument("--password", default=None)
    parser.add_argument("--tls", action="store_true", help="Use TLS")
    parser.add_argument("--subscribe", help="Topic to subscribe to")
    parser.add_argument("--publish", help="Topic to publish to")
    parser.add_argument("--message", help="Message payload to publish")
    parser.add_argument("--qos", type=int, default=0)
    args = parser.parse_args()

    client = MqttClient(host=args.host, port=args.port, client_id=args.client_id,
                        username=args.username, password=args.password, tls=args.tls)

    def _sigint(signum, frame):
        logger.info("Signal %s received, shutting down...", signum)
        client.disconnect()
        sys.exit(0)

    signal.signal(signal.SIGINT, _sigint)
    signal.signal(signal.SIGTERM, _sigint)

    client.connect()
    # short delay to ensure connection established
    time.sleep(1)

    if args.subscribe:
        client.subscribe(args.subscribe, qos=args.qos)

    if args.publish and args.message is not None:
        client.publish(args.publish, args.message, qos=args.qos)
        # keep a short time to ensure publish is sent
        time.sleep(1)

    # keep running until interrupted
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        client.disconnect()


if __name__ == "__main__":
    main()
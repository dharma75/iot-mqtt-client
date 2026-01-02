import argparse
import json
import paho.mqtt.client as mqtt


def on_connect(client, userdata, flags, rc):
    print("Connected with result code", rc)
    client.subscribe(userdata["topic"])


def on_message(client, userdata, msg):
    payload = msg.payload.decode(errors="replace")
    try:
        obj = json.loads(payload)
        print("Received JSON:")
        print(json.dumps(obj, indent=2))
    except Exception:
        print("Received (non-JSON):", payload)


def main():
    parser = argparse.ArgumentParser(description="Receive sensor JSON messages from MQTT")
    parser.add_argument("--host", default="test.mosquitto.org")
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--topic", default="voltas")
    parser.add_argument("--tls", action="store_true")
    parser.add_argument("--username", help="Username for broker")
    parser.add_argument("--password", help="Password for broker")
    args = parser.parse_args()

    if args.tls and args.port == 1883:
        args.port = 8883

    userdata = {"topic": args.topic}
    client = mqtt.Client(userdata=userdata)
    if args.username:
        client.username_pw_set(args.username, args.password)
    if args.tls:
        client.tls_set()

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(args.host, args.port, keepalive=60)
    client.loop_forever()


if __name__ == "__main__":
    main()

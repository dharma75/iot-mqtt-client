import argparse
import json
import random
import time
from datetime import datetime
import paho.mqtt.client as mqtt


def make_client(username=None, password=None, tls=False):
    client = mqtt.Client()
    if username:
        client.username_pw_set(username, password)
    if tls:
        client.tls_set()
    return client


def build_payload(did, send_all=False):
    now = datetime.now()
    timestamp = now.strftime("%H:%M:%S")
    date_str = now.strftime("%Y-%m-%d %H:%M:%S")

    if send_all:
        print("Sending all sensors")
        sensor = [0,0,0,0,0,0]
        sensor[random.randint(0,5)] = 1
        data = []        
        for i in range(1, 7):
            #data.append({f"s{i}": str(random.randint(0, 1)), "st": timestamp})
            data.append({f"s{i}": str(sensor[i-1]), "st": timestamp})
    else:
        print("Sending one sensor")
        data =[]
        i = random.randint(1, 6)
        #data = [{f"s{i}": str(random.randint(0, 1)), "st": timestamp}]
        data.append({f"s{i}": str(1), "st": timestamp})

    payload = {"did": did, "date": date_str, "data": data}
    return json.dumps(payload)


def main():
    parser = argparse.ArgumentParser(description="Simulate sensor messages (S1-S6) and publish over MQTT")
    parser.add_argument("--host", default="test.mosquitto.org")
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--topic", default="voltas")
    parser.add_argument("--did", default="00002", help="Device ID")
    parser.add_argument("--interval", type=float, default=2.0, help="Seconds between messages")
    parser.add_argument("--all", action="store_true", help="Send all sensors in each message")
    parser.add_argument("--count", type=int, default=0, help="Number of messages to send (0 = infinite)")
    parser.add_argument("--tls", action="store_true", help="Enable TLS")
    parser.add_argument("--username", help="Username for broker")
    parser.add_argument("--password", help="Password for broker")
    args = parser.parse_args()

    if args.tls and args.port == 1883:
        args.port = 8883

    client = make_client(args.username, args.password, args.tls)
    client.connect(args.host, args.port, keepalive=60)
    client.loop_start()

    sent = 0
    try:
        while True:
            payload = build_payload(args.did, send_all=args.all)
            client.publish(args.topic, payload)
            print("Published:", payload)
            sent += 1
            if args.count and sent >= args.count:
                break
            time.sleep(args.interval*10)
    except KeyboardInterrupt:
        print("Stopped by user")

    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()

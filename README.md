# IoT MQTT Client

Lightweight MQTT client for IoT devices and services.

Features
- Connect to MQTT brokers (plain or TLS)
- Subscribe to topics and handle incoming messages
- Publish messages to topics
- Simple reconnection/backoff and logging
- Easily scriptable CLI for quick testing

Quick start (Python)
1. Create a virtual environment and install dependencies:
   ```
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Run the client:
   ```
   python -m src.client --host test.mosquitto.org --port 1883 --client-id my-client --subscribe test/topic
   ```

Usage
- See `python -m src.client --help` for full CLI options (host, port, client id, TLS, username/password, subscribe/publish topics).
- Use the examples folder for sample run scripts.

Development
- Tests and linting are run by GitHub Actions in `.github/workflows/ci.yml`.
- Contributions are welcome — open an issue or PR.

License
- MIT License. See `LICENSE` file.
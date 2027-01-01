import os
import threading

from flask import Flask, jsonify, send_from_directory

from simulation import InventorySimulation

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")

simulation = InventorySimulation()
lock = threading.Lock()


@app.route("/")
def serve_index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/simulate", methods=["GET", "POST"])
def simulate():
    """Advance the simulation by one day."""
    with lock:
        return jsonify(simulation.step())


@app.route("/state")
def state():
    with lock:
        return jsonify(simulation.state())


@app.route("/reset", methods=["POST"])
def reset():
    with lock:
        return jsonify(simulation.reset())


if __name__ == "__main__":
    if not os.path.exists(os.path.join(FRONTEND_DIR, "index.html")):
        raise FileNotFoundError("index.html not found in 'frontend' folder.")
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    port = int(os.environ.get("PORT", 8000))
    app.run(debug=debug, port=port)

from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/", methods=["GET"])
def root():
    return jsonify({"status": "ok"})


@app.route("/orders", methods=["GET"])
def list_orders():
    return jsonify({"orders": []})


@app.route("/products", methods=["GET"])
def list_products():
    return jsonify({"products": []})


@app.route("/customers", methods=["GET"])
def list_customers():
    return jsonify({"customers": []})

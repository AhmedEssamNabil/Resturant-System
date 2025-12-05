from flask import Flask, request, jsonify, send_from_directory
import json
import os
from uuid import uuid4
from datetime import datetime
from flask import render_template_string

app = Flask(__name__)
data_file = "orders.json"

if not os.path.exists(data_file):
    with open(data_file, "w") as f:
        json.dump([], f)

def load_orders():
    with open(data_file, "r") as f:
        return json.load(f)

def save_orders(orders):
    with open(data_file, "w") as f:
        json.dump(orders, f)

html = """
<!DOCTYPE html>
<html>
<head>
    <title>Restaurant System</title>
    <style>
        body { font-family: Arial; padding: 20px; }
        .box { padding: 15px; margin: 10px; border-radius: 10px; background: #f3f3f3; width: 300px; }
        .img { width: 100%; height: 180px; object-fit: cover; border-radius: 10px; }
        input { padding: 8px; margin: 5px; width: 250px; }
        button { padding: 10px 20px; margin-top: 10px; cursor: pointer; }
        .grid { display: flex; flex-wrap: wrap; gap: 20px; }
    </style>
</head>
<body>
<h1>Restaurant Ordering System</h1>

<input id="name" placeholder="Customer Name">
<input id="items" placeholder="Items (comma separated)">
<input id="total" placeholder="Total Price">
<button onclick="submitOrder()">Submit</button>

<h2>Orders</h2>
<div id="orders"></div>

<script>
async function submitOrder() {
    const data = {
        customer_name: document.getElementById("name").value,
        items: document.getElementById("items").value,
        total: document.getElementById("total").value
    };
    await fetch("/order", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(data)
    });
    loadOrders();
}

async function loadOrders() {
    const res = await fetch("/orders");
    const data = await res.json();
    document.getElementById("orders").innerHTML =
        '<div class="grid">' +
        data.map(o => `
            <div class="box">
                <img class="img" src="https://images.unsplash.com/photo-1600891964599-f61ba0e24092?auto=format&w=800">
                <h3>${o.customer_name}</h3>
                <p>Items: ${o.items}</p>
                <p>Total: ${o.total}</p>
                <p style="font-size:12px;color:#555">${o.time}</p>
            </div>
        `).join("") +
        '</div>';
}
loadOrders();
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(html)

@app.route("/order", methods=["POST"])
def order():
    data = request.json
    orders = load_orders()
    order = {
        "id": str(uuid4()),
        "customer_name": data["customer_name"],
        "items": data["items"],
        "total": data["total"],
        "time": str(datetime.utcnow())
    }
    orders.append(order)
    save_orders(orders)
    return jsonify({"status": "ok"})

@app.route("/orders", methods=["GET"])
def get_orders():
    return jsonify(load_orders())

app.run(host="0.0.0.0", port=8080)

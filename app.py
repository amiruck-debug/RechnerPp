from flask import Flask, render_template, request, send_file
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/create_invoice", methods=["POST"])
def create_invoice():
    sender = request.form["sender"]
    customer = request.form["customer"]

    products = []
    total = 0

    product_names = request.form.getlist("product_name[]")
    product_qtys = request.form.getlist("product_qty[]")
    product_prices = request.form.getlist("product_price[]")

    for name, qty, price in zip(product_names, product_qtys, product_prices):
        if name.strip() == "" or qty.strip() == "" or price.strip() == "":
            continue
        qty = int(qty)
        price = float(price)
        subtotal = qty * price
        total += subtotal
        products.append((name, qty, price, subtotal))

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    c.drawString(100, 800, f"Absender: {sender}")
    c.drawString(100, 780, f"Kunde: {customer}")

    y = 740
    for p in products:
        c.drawString(100, y, f"{p[0]} - {p[1]} x {p[2]:.2f}€ = {p[3]:.2f}€")
        y -= 20

    c.drawString(100, y-20, f"Gesamt: {total:.2f} €")
    c.save()

    buffer.seek(0)
    return send_file(buffer, as_attachment=True,
                     download_name="Rechnung.pdf",
                     mimetype="application/pdf")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

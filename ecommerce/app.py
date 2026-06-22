from flask import Flask, render_template

app = Flask(__name__)

# Dummy product data
products = [
    {"name": "Laptop", "price": 50000, "image": "https://via.placeholder.com/200"},
    {"name": "Phone", "price": 20000, "image": "https://via.placeholder.com/200"},
    {"name": "Headphones", "price": 2000, "image": "https://via.placeholder.com/200"}
]

@app.route('/')
def index():
    return render_template('index.html', products=products)

if __name__ == '__main__':
    app.run(debug=True)
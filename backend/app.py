from flask import Flask, render_template, request, redirect, session, url_for
from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_socketio import SocketIO, emit, join_room, leave_room
from pymongo import MongoClient
from werkzeug.utils import secure_filename
from backend.decorators import login_required, admin_required
import os
import math
from datetime import datetime, timedelta
import re

app = Flask(__name__)
app.secret_key = 'your_secret_key_chat_secure'

# SocketIO setup
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client['ecommerce']
products_collection = db['products']
users_collection = db['users']
chats_collection = db['chats']  # Chat history

# Bot responses - Flipkart/Amazon style
BOT_RESPONSES = {
    'order': "📦 **Order Status** - View all orders at `/orders`\n*Track real-time status there! 🚚",
    'track': "🔍 **Track Order** - Go to `/orders` page\n*Delivery updates available instantly!*",
    'payment': "💳 **Payments** - Cash/UPI/Card/EMI accepted\n`Pay later` option available at checkout 🎉",
    'delivery': "🚚 **Delivery** - 2-5 days standard\n*Enter pincode during checkout for exact ETA* 📍",
    'return': "🔄 **Returns** - 30-day easy returns\n*Contact us within 7 days for pickup 📞*",
    'refund': "💰 **Refunds** - Processed in 5-7 business days\n*Check `/orders` for status*",
    'cancel': "❌ **Cancel Order** - Cancel within 2 hours free\n*See `/orders` → Cancel button*",
    'login': "🔐 **Login Issues** - Use Register/Login at top\n*Password reset? Contact support@shopverse.com*",
    'product': "🛍️ **Products** - Browse all categories on home\n*Filters available above products* 📱",
    'default': "🤖 Hi! Ask about **orders, payments, delivery, returns**\nQuick buttons below 👇 or type naturally!"
}

GREETING_PATTERNS = ['hi', 'hello', 'hey', 'good morning', 'good evening']

def get_bot_response(message, username):
    msg = message.lower().strip()
    
    # Greeting
    if any(gre in msg for gre in GREETING_PATTERNS):
        return f"👋 Hello {username or 'Shopper'}! How can I help with your shopping today?"
    
    # Match keywords
    for key, response in BOT_RESPONSES.items():
        if key in msg:
            return response
    
    # Fallback
    return BOT_RESPONSES['default']

@socketio.on('user_message')
def handle_message(data):
    username = data.get('user', 'Guest')
    message = data['message']
    sid = request.sid
    
    # Save chat
    chat_doc = {
        'session_id': sid,
        'user': username,
        'message': message,
        'role': 'user',
        'timestamp': datetime.now()
    }
    chats_collection.insert_one(chat_doc)
    
    # Bot response
    bot_response = get_bot_response(message, username)
    
    emit('bot_response', {
        'message': bot_response,
        'user': username
    })
    
    # Save bot message
    chats_collection.insert_one({
        'session_id': sid,
        'user': username,
        'message': bot_response,
        'role': 'bot',
        'timestamp': datetime.now()
    })

# Routes (existing + help)
@app.route('/search')
def search_products():
    q = request.args.get('q', '')
    category = request.args.get('category')

    query = {}
    if category:
        query["category"] = category

    if q:
        query["$or"] = [
            {"name": {"$regex": q, "$options": "i"}},
            {"description": {"$regex": q, "$options": "i"}}
        ]

    products = list(products_collection.find(query))
    for p in products:
        p.setdefault("image", "default.jpg")
        p.setdefault("name", "No Name")
        p.setdefault("price", 0)
        p.setdefault("description", "No description")
        p.setdefault("category", "Uncategorized")

    categories = products_collection.distinct("category")

    cart_items = session.get('cart', [])
    favorites = session.get('favorites', [])
    cart_count = len(cart_items)
    favorite_count = len(favorites)

    return render_template(
        'search_results.html',
        products=products,
        categories=categories,
        q=q,
        results_count=len(products),
        cart_count=cart_count,
        favorite_count=favorite_count
    )


@app.route('/')
def index():
    category = request.args.get('category')
    search = request.args.get('search', '')
    query = {}
    
    if category:
        query["category"] = category
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}}
        ]
    
    products = list(products_collection.find(query))
    for p in products:
        p.setdefault("image", "default.jpg")
        p.setdefault("name", "No Name")
        p.setdefault("price", 0)
        p.setdefault("description", "No description")
        p.setdefault("category", "Uncategorized")
    categories = products_collection.distinct("category")
    
    # Cart dropdown data
    cart_items = session.get('cart', [])
    favorites = session.get('favorites', [])
    enriched_cart = []
    cart_count = len(cart_items)
    favorite_count = len(favorites)
    for item in cart_items:
        product = products_collection.find_one({'_id': item['product_id']})
        if product:
            product['qty'] = item['quantity']
            product['subtotal'] = product['price'] * item['quantity']
            enriched_cart.append(product)
    
    return render_template('index_fixed.html', products=products, categories=categories, cart_count=cart_count, cart_items=enriched_cart, search=search, favorite_count=favorite_count)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Users only - no admin registration
        users_collection.insert_one({
            'username': request.form['username'],
            'password': request.form['password'],
            'role': 'user'
        })
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Unique Admin login
        if username == 'admin@gmail.com' and password == 'admin123':
            session['username'] = 'admin@gmail.com'
            session['role'] = 'admin'
            return redirect(url_for('index'))
        
        # Regular user login
        user = users_collection.find_one({
            'username': username,
            'password': password
        })
        if user:
            session['username'] = user['username']
            session['role'] = user.get('role', 'user')
            return redirect(url_for('index'))
        return "Invalid credentials"
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))

@app.route('/cart')
def cart():
    cart_items = session.get('cart', [])
    enriched_items = []
    total = 0.0
    for item in cart_items:
        product = products_collection.find_one({'_id': item['product_id']})
        if product:
            product['quantity'] = item['quantity']
            product['subtotal'] = product['price'] * item['quantity']
            total += product['subtotal']
            enriched_items.append(product)
    return render_template('cart.html', cart_items=enriched_items, total=total)

@app.route('/add_to_cart/<product_id>')
def add_to_cart(product_id):
    product = products_collection.find_one({'_id': product_id})
    if not product or product.get('status') == 'out_of_stock':
        flash('Product not available!')
        return redirect(url_for('index'))
    
    if 'cart' not in session:
        session['cart'] = []
    cart = session['cart']
    existing = next((i for i in cart if i['product_id'] == product_id), None)
    if existing:
        existing['quantity'] += 1
    else:
        cart.append({'product_id': product_id, 'quantity': 1})
    session['cart'] = cart
    flash('Added to cart!')
    return redirect(url_for('index'))

@app.route('/orders')
def orders():
    orders_collection = db['orders']
    user_orders = list(orders_collection.find({'user': session.get('username', 'guest')}).sort([('date', -1)]))
    
    # Calculate expected delivery (3 days from order)
    for order in user_orders:
        order_date = datetime.fromisoformat(order['date'].replace('Z', '+00:00'))
        expected_date = order_date + timedelta(days=3)
        order['expected_delivery'] = expected_date.strftime('%Y-%m-%d')
    
    return render_template('orders.html', orders=user_orders)

@app.route('/admin/orders')
@admin_required
def admin_orders():
    orders_collection = db['orders']
    all_orders = list(orders_collection.find().sort([('date', -1)]))
    return render_template('admin_orders.html', orders=all_orders)

@app.route('/help')
def help_desk():
    return render_template('help.html')

@app.route('/buy/<product_id>', methods=['GET', 'POST'])
def buy(product_id):
    product = products_collection.find_one({'_id': product_id})
    if not product or product.get('status') == 'out_of_stock':
        flash('Product out of stock!')
        return redirect(url_for('index'))
    if request.method == 'POST':
        qty = int(request.form['qty'])
        total = product['price'] * qty
        orders_collection = db['orders']
        payment_details = {
            'card_number': request.form.get('card_number', '') or request.form.get('emi_card_number', ''),
            'card_holder': request.form.get('card_holder', '') or request.form.get('emi_card_holder', ''),
            'expiry': request.form.get('expiry', '') or request.form.get('emi_expiry', ''),
            'cvv': request.form.get('cvv', '') or request.form.get('emi_cvv', ''),
            'upi_id': request.form.get('upi_id', '')
        }
        payment_method = request.form.get('payment_method', 'cash_on_delivery')
        if payment_method == 'pay_later':
            emi_months = request.form.get('emi_months', '3')
            monthly_amount = math.ceil(total / int(emi_months))
            payment_details['emi_plan'] = {
                'months': emi_months,
                'monthly_amount': monthly_amount,
                'total_amounts': total,
                'first_payment': monthly_amount
            }
            payment_details['card_debited'] = monthly_amount
            payment_details['remaining_payments'] = int(emi_months) - 1
        orders_collection.insert_one({
            'user': session.get('username', 'guest'),
            'product_id': product_id,
            'product': product,
            'qty': qty,
            'total': total,
            'pin': request.form.get('pin', ''),
            'village': request.form.get('village', ''),
            'town': request.form.get('town', ''),
            'address': request.form.get('address', ''),
            'name': request.form.get('name', ''),
            'phone': request.form.get('phone', ''),
            'status': 'ordered',
            'payment_method': payment_method,
            'payment_details': payment_details,
            'date': datetime.now().isoformat()
        })
        return redirect(url_for('order_success', product_id=product_id))
    return render_template('checkout.html', product=product)

@app.route('/order_success/<product_id>')
def order_success(product_id):
    product = products_collection.find_one({'_id': product_id})
    return render_template('order_success.html', product=product)

@app.route('/admin')
@admin_required
def admin_dashboard():
    search = request.args.get('search', '')
    query = {}
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}}
        ]
    products = list(products_collection.find(query).sort('_id', -1))
    return render_template('admin.html', products=products, search=search)

@app.route('/admin/update_order_status/<order_id>', methods=['POST'])
@admin_required
def admin_update_order_status(order_id):
    new_status = request.form['status']
    orders_collection = db['orders']
    result = orders_collection.update_one(
        {'_id': order_id},
        {'$set': {'status': new_status}}
    )
    if result.modified_count:
        flash(f'Order {order_id} status updated to {new_status}')
    return redirect('/admin/orders')

@app.route('/admin/add_product', methods=['POST'])
@admin_required
def admin_add_product():
    name = request.form['name']
    price = float(request.form['price'])
    description = request.form['description']
    category = request.form['category']
    
    filename = None
    image_url = request.form.get('image_url', '').strip()
    if image_url:
        filename = image_url
    else:
        image = request.files.get('image')
        if image and image.filename:
            filename = secure_filename(image.filename)
            if not filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                flash("Invalid image type!")
                return redirect(url_for('admin_dashboard'))
            os.makedirs('static/images', exist_ok=True)
            image.save(os.path.join('static/images', filename))
            filename = 'images/' + filename
    
    products_collection.insert_one({
        'name': name,
        'price': price,
        'description': description,
        'category': category,
        'image': filename or 'default.jpg',
        'status': 'available',
        '_id': products_collection.count_documents({}) + 1
    })
    flash('Product added successfully!')
    return redirect(url_for('admin_dashboard'))

@app.route('/toggle_favorite/<product_id>')
def toggle_favorite(product_id):
    if 'favorites' not in session:
        session['favorites'] = []
    favorites = session['favorites']
    
    if product_id in favorites:
        favorites.remove(product_id)
    else:
        favorites.append(product_id)
    
    session['favorites'] = favorites
    return {'status': 'success', 'action': 'added' if product_id in favorites else 'removed', 'count': len(favorites)}

@app.route('/favorites')
def favorites():
    favorite_ids = session.get('favorites', [])
    favorites = []
    cart_items = session.get('cart', [])
    cart_count = len(cart_items)
    
    for pid in favorite_ids:
        product = products_collection.find_one({'_id': pid})
        if product:
            product.setdefault("image", "default.jpg")
            product.setdefault("name", "No Name")
            product.setdefault("price", 0)
            product.setdefault("description", "No description")
            product.setdefault("category", "Uncategorized")
            favorites.append(product)
    
    favorite_count = len(favorites)
    return render_template('favorites.html', favorites=favorites, favorite_count=favorite_count, cart_count=cart_count)

@app.route('/admin/toggle_status/<int:product_id>', methods=['POST'])
@admin_required
def admin_toggle_status(product_id):
    product = products_collection.find_one({'_id': product_id})
    if product:
        new_status = 'out_of_stock' if product.get('status') == 'available' else 'available'
        products_collection.update_one(
            {'_id': product_id},
            {'$set': {'status': new_status}}
        )
        flash(f'Product {product["name"]} set to {new_status.replace("_", " ")}!')
    else:
        flash('Product not found!')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    socketio.run(app, debug=True)

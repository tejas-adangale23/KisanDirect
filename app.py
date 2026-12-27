import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "kisandirect_super_secret")
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///kisandirect.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    mobile = db.Column(db.String(15), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    city = db.Column(db.String(50), nullable=False)
    address = db.Column(db.Text, nullable=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    mrp_1kg = db.Column(db.Float, nullable=False)
    discount_1kg = db.Column(db.Float, default=0)
    unit_1kg = db.Column(db.String(20), default='Kg')
    mrp_bulk = db.Column(db.Float, nullable=False)
    discount_bulk = db.Column(db.Float, default=0)
    unit_bulk = db.Column(db.String(20), default='Quintal')
    stock_unit = db.Column(db.String(20), default='Kg')
    stock = db.Column(db.Float, nullable=False)
    image_url = db.Column(db.String(255))
    farmer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    @property
    def selling_price_1kg(self):
        return round(self.mrp_1kg - (self.mrp_1kg * (self.discount_1kg / 100)), 2)

    @property
    def selling_price_bulk(self):
        return round(self.mrp_bulk - (self.mrp_bulk * (self.discount_bulk / 100)), 2)

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(20), default='COD')
    status = db.Column(db.String(50), default='Order Placed')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/')
def home():
    products = Product.query.all()
    if 'cart' not in session:
        session['cart'] = []
    return render_template('index.html', products=products)

@app.route('/search')
def search():
    query_text = request.args.get('query', '').strip()
    category = request.args.get('category', 'All')
    search_query = Product.query
    
    if category == 'Deals':
        search_query = search_query.filter((Product.discount_1kg > 0) | (Product.discount_bulk > 0))
    elif category == 'Bulk':
        search_query = search_query.filter(Product.unit_bulk.in_(['Quintal', 'Ton', 'Box']))
    elif category != 'All':
        search_query = search_query.filter(Product.category == category)
        
    if query_text:
        search_query = search_query.filter(Product.name.ilike(f'%{query_text}%'))
        
    results = search_query.all()
    if not results:
        flash("No products found for this category.", "error")
    return render_template('index.html', products=results)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and (check_password_hash(user.password, password) or user.password == password):
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['role'] = user.role
            flash(f"Welcome back, {user.name}!", "success")
            
            if user.role == 'Admin':
                return redirect(url_for('admin_dashboard'))
            elif user.role == 'Farmer':
                return redirect(url_for('dashboard'))
            else:
                return redirect(url_for('home'))
        else:
            flash("Invalid email or password. Please try again.", "error")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        mobile = request.form.get('mobile')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        role = request.form.get('role')
        pincode = request.form.get('pincode')
        state = request.form.get('state')
        city = request.form.get('city')
        address = request.form.get('address')
        
        if password != confirm_password:
            flash("Passwords do not match! Please try again.", "error")
            return redirect(url_for('register'))
            
        if User.query.filter_by(email=email).first():
            flash("Email already registered! Please login.", "error")
            return redirect(url_for('register'))
            
        hashed_pw = generate_password_hash(password)
        new_user = User(
            name=name, email=email, mobile=mobile, password=hashed_pw, role=role,
            pincode=pincode, state=state, city=city, address=address
        )
        db.session.add(new_user)
        db.session.commit()
        flash("Registration successful! You can now login.", "success")
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/my_profile')
def my_profile():
    if not session.get('user_id'):
        flash("Please login to view your profile.", "error")
        return redirect(url_for('login'))
        
    # Get user details from database
    user = User.query.get(session['user_id'])
    return render_template('profile.html', user=user)

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for('home'))

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        flash("Password reset link has been sent to your email!", "success")
        return redirect(url_for('login'))
    return render_template('forgot_password.html')

@app.route('/secret_boss_register', methods=['GET', 'POST'])
def secret_boss_register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        mobile = request.form.get('mobile')
        admin_role = request.form.get('admin_role')
        secret_key = request.form.get('secret_key')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if secret_key != os.getenv("ADMIN_SECRET_KEY", "KISAN-BOSS-2026"):
            flash("Access Denied! Invalid Master Secret Key.", "error")
            return redirect(url_for('secret_boss_register'))
            
        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect(url_for('secret_boss_register'))
            
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("This email is already registered!", "error")
            return redirect(url_for('login'))
            
        hashed_pw = generate_password_hash(password)
        new_admin = User(
            name=name, email=email, mobile=mobile, password=hashed_pw, role=admin_role,
            pincode='000000', state='System', city='HQ', address='Admin Headquarters'
        )
        db.session.add(new_admin)
        db.session.commit()
        flash(f"{admin_role} Account Created Successfully! Welcome to the Command Center.", "success")
        return redirect(url_for('login'))
    return render_template('admin_register.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    if session.get('role') != 'Admin':
        flash("Access Denied! Only authorized Admins can view this page.", "error")
        return redirect(url_for('home'))
    total_users = User.query.all()
    total_products = Product.query.all()
    total_orders = Order.query.all()
    return render_template('admin_dashboard.html', users=total_users, products=total_products, orders=total_orders)

@app.route('/admin/delete_user/<int:user_id>')
def admin_delete_user(user_id):
    if session.get('role') != 'Admin':
        return redirect(url_for('home'))
    user_to_delete = User.query.get_or_404(user_id)
    if user_to_delete.role == 'Admin':
        flash("Cannot delete a Super Admin!", "error")
    else:
        db.session.delete(user_to_delete)
        db.session.commit()
        flash(f"User {user_to_delete.name} has been permanently removed.", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if not session.get('user_id') or session.get('role') != 'Farmer':
        flash("Access Denied! Only Farmers can access the dashboard.", "error")
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        category = request.form.get('category')
        mrp_1kg = float(request.form.get('mrp_1kg'))
        unit_1kg = request.form.get('unit_1kg')
        discount_1kg = float(request.form.get('discount_1kg', 0))
        mrp_bulk = float(request.form.get('mrp_bulk'))
        unit_bulk = request.form.get('unit_bulk')
        discount_bulk = float(request.form.get('discount_bulk', 0))
        stock = float(request.form.get('stock'))
        stock_unit = request.form.get('stock_unit')
        image_url = request.form.get('image_url')
        
        new_product = Product(
            name=name, category=category, 
            mrp_1kg=mrp_1kg, discount_1kg=discount_1kg, unit_1kg=unit_1kg,
            mrp_bulk=mrp_bulk, discount_bulk=discount_bulk, unit_bulk=unit_bulk,
            stock=stock, stock_unit=stock_unit, image_url=image_url,
            farmer_id=session['user_id']
        )
        db.session.add(new_product)
        db.session.commit()
        flash("Product added successfully!", "success")
        return redirect(url_for('dashboard'))
        
    my_products = Product.query.filter_by(farmer_id=session['user_id']).all()
    return render_template('farmer_dashboard.html', products=my_products)

@app.route('/edit_product/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    if not session.get('user_id') or session.get('role') != 'Farmer':
        return redirect(url_for('login'))
    product = Product.query.get_or_404(id)
    if product.farmer_id != session['user_id']:
        flash("You can only edit your own products!", "error")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        product.name = request.form.get('name')
        product.category = request.form.get('category')
        product.mrp_1kg = float(request.form.get('mrp_1kg'))
        product.discount_1kg = float(request.form.get('discount_1kg', 0))
        product.mrp_bulk = float(request.form.get('mrp_bulk'))
        product.discount_bulk = float(request.form.get('discount_bulk', 0))
        product.stock = float(request.form.get('stock'))
        product.image_url = request.form.get('image_url')
        db.session.commit()
        flash("Product updated successfully!", "success")
        return redirect(url_for('dashboard'))
    return render_template('edit_product.html', product=product)

@app.route('/delete_product/<int:product_id>', methods=['POST'])
def delete_product(product_id):
    if not session.get('user_id') or session.get('role') != 'Farmer':
        flash("Access Denied! Only Farmers can remove products.", "error")
        return redirect(url_for('home'))
    product = Product.query.get_or_404(product_id)
    if product.farmer_id != session.get('user_id'):
        flash("You can only delete your own products!", "error")
        return redirect(url_for('dashboard'))
    db.session.delete(product)
    db.session.commit()
    flash("Product removed successfully!", "success")
    return redirect(url_for('dashboard'))

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template('product_detail.html', product=product)

@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    if not session.get('user_id'):
        flash("Please login to add items to your cart and place orders.", "error")
        return redirect(url_for('login'))
        
    product = Product.query.get_or_404(product_id)
    cart = session.get('cart', [])
    
    purchase_type = request.form.get('purchase_type')
    quantity = float(request.form.get('quantity', 1))
    
    display_qty = int(quantity) if quantity.is_integer() else quantity
    
    if purchase_type == 'bulk':
        unit_price = product.selling_price_bulk
        unit_name = product.unit_bulk
    else:
        unit_price = product.selling_price_1kg
        unit_name = product.unit_1kg
        
    total_price = round(unit_price * quantity, 2)
    
    cart.append({
        'id': product.id, 
        'name': product.name, 
        'price': total_price,
        'unit': f"{display_qty} {unit_name}",
        'unit_price': unit_price
    })
    
    session['cart'] = cart
    flash(f"{product.name} ({display_qty} {unit_name}) added to cart successfully!", "success")
  
    return redirect(request.referrer or url_for('home'))

@app.route('/cart')
def view_cart():
    if not session.get('user_id'):
        flash("Please login to view your cart.", "error")
        return redirect(url_for('login'))
    cart = session.get('cart', [])
    total = sum(item['price'] for item in cart)
    return render_template('cart.html', cart=cart, total=total)

@app.route('/clear_cart')
def clear_cart():
    session['cart'] = []
    return redirect(url_for('view_cart'))

@app.route('/payment', methods=['GET', 'POST'])
def payment():
    if not session.get('user_id'):
        return redirect(url_for('login'))
    cart = session.get('cart', [])
    if not cart:
        flash("Your cart is empty!", "error")
        return redirect(url_for('home'))
        
    total = sum(item['price'] for item in cart)
    
    if request.method == 'POST':
        pay_method = request.form.get('pay_method', 'cod')
        new_order = Order(
            buyer_id=session['user_id'], 
            total_amount=total,
            payment_method=pay_method.upper(),
            status='Order Placed (Processing)'
        )
        db.session.add(new_order)
        db.session.commit()
        session['cart'] = []
        flash("Order Placed Successfully via " + pay_method.upper(), "success")
        return render_template('invoice.html', order=new_order, total=total)
    return render_template('payment.html', total=total)

@app.route('/track-order/<int:order_id>')
def track_order(order_id):
    if not session.get('user_id'):
        return redirect(url_for('login'))
    order = Order.query.get_or_404(order_id)
    return render_template('track_order.html', order=order)

@app.route('/api/chat', methods=['POST'])
def api_chat():
    user_message = request.json.get('message', '').lower()
    
    if 'hello' in user_message or 'hi' in user_message or 'namaste' in user_message:
        bot_reply = "Hello! I am 'Krishi-Mitra' (AI Demo). How can I assist you today?"
    elif 'price' in user_message or 'bhav' in user_message or 'rate' in user_message:
        bot_reply = "To check the latest market prices, please click on 'Today's Deals' or 'Vegetables' from the top menu."
    elif 'farmer' in user_message or 'shetkari' in user_message:
        bot_reply = "Farmers can directly 'Register' to sell their products on our platform. No middlemen required!"
    elif 'order' in user_message or 'track' in user_message:
        bot_reply = "You can place your order by visiting your cart and completing the payment."
    elif 'kisan' in user_message or 'direct' in user_message:
        bot_reply = "KisanDirect is a dedicated platform connecting farmers and customers directly!"
    else:
        bot_reply = "I apologize, I am currently in Demo Mode! You can ask me about prices, farmers, or orders."
        
    return jsonify({'reply': bot_reply})

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)

from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import re
app = Flask(__name__)
app.config['SECRET_KEY'] = 'tractor_booking_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tractors.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, default='')
    phone_number = db.Column(db.String(20), nullable=False, default='')
    state = db.Column(db.String(50), nullable=False, default='')
    pincode = db.Column(db.String(10), nullable=False, default='')
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

class Tractor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    price_per_hour = db.Column(db.Float, nullable=False)
    full_price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    features = db.Column(db.Text, nullable=False)
    available = db.Column(db.Boolean, default=True)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tractor_id = db.Column(db.Integer, db.ForeignKey('tractor.id'), nullable=False)
    start_date = db.Column(db.String(50), nullable=False)
    duration = db.Column(db.Integer, nullable=False) # In hours
    total_price = db.Column(db.Float, nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('bookings', lazy=True))
    tractor = db.relationship('Tractor', backref=db.backref('bookings', lazy=True))

# Create Database and Seed Data
with app.app_context():
    db.create_all()
    if not Tractor.query.first():
        sample_tractors = [
            Tractor(
                name="AgriMaster 2000", type="Mini", price_per_hour=500.0, full_price=4000.0,
                image="mini_tractor.png", description="Perfect for small scale farming and narrow rows.",
                features="Compact size, Fuel efficient, Easy to maneuver", available=True
            ),
            Tractor(
                name="FieldKing Pro", type="Standard", price_per_hour=800.0, full_price=6000.0,
                image="standard_tractor.png", description="Versatile standard tractor suitable for general farm work.",
                features="Medium power, GPS ready, Comfortable cabin", available=True
            ),
            Tractor(
                name="Titan X5", type="Heavy Duty", price_per_hour=1500.0, full_price=12000.0,
                image="heavy_duty_tractor.png", description="High power heavy duty tractor for large agricultural operations.",
                features="High torque, Advanced hydraulics, AC cabin, Dual tires", available=True
            ),
            Tractor(
                name="Classic Vintage 1950", type="Vintage", price_per_hour=300.0, full_price=2500.0,
                image="vintage_tractor.png", description="A beautifully restored classic vintage tractor for specialized retro farm work or display.",
                features="Retro look, Manual transmission, Very durable", available=True
            ),
            Tractor(
                name="EcoTract V1 (Electric)", type="Electric", price_per_hour=900.0, full_price=7000.0,
                image="electric_tractor.png", description="A modern, zero-emission electric tractor. Silent, efficient, and perfect for eco-friendly farming.",
                features="Zero emissions, Silent operation, Fast charging, Smart AI assist", available=True
            )
        ]
        db.session.bulk_save_objects(sample_tractors)
        db.session.commit()

# Context processor to inject user session globally
@app.context_processor
def inject_user():
    user = None
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
    return dict(current_user=user)

# Routes
@app.route('/')
def home():
    featured_tractors = Tractor.query.filter_by(available=True).limit(3).all()
    return render_template('index.html', tractors=featured_tractors)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        name = request.form.get('name', '')
        phone_number = request.form.get('phone_number', '')
        state = request.form.get('state', '')
        pincode = request.form.get('pincode', '')

        # Validations
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        if not re.match(email_regex, email):
            flash('Invalid email address format!', 'error')
            return redirect(url_for('signup'))

        if len(password) < 8:
            flash('Password must be at least 8 characters long.', 'error')
            return redirect(url_for('signup'))
        if not re.search(r"[a-z]", password):
            flash('Password must contain at least one lowercase letter.', 'error')
            return redirect(url_for('signup'))
        if not re.search(r"[A-Z]", password):
            flash('Password must contain at least one uppercase letter.', 'error')
            return redirect(url_for('signup'))
        if not re.search(r"[0-9]", password):
            flash('Password must contain at least one number.', 'error')
            return redirect(url_for('signup'))
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            flash('Password must contain at least one special character.', 'error')
            return redirect(url_for('signup'))

        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('signup'))

        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            flash('Username or Email already exists!', 'error')
            return redirect(url_for('signup'))

        hashed_pwd = generate_password_hash(password)
        new_user = User(
            name=name,
            phone_number=phone_number,
            state=state,
            pincode=pincode,
            username=username, 
            email=email, 
            password_hash=hashed_pwd
        )
        db.session.add(new_user)
        db.session.commit()

        flash('Signup successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password!', 'error')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))

@app.route('/tractors')
def tractors():
    available_tractors = Tractor.query.filter_by(available=True).all()
    return render_template('tractors.html', tractors=available_tractors)

@app.route('/tractor/<int:id>')
def tractor_detail(id):
    tractor = Tractor.query.get_or_404(id)
    return render_template('tractor_detail.html', tractor=tractor)



@app.route('/buy/<int:tractor_id>', methods=['GET', 'POST'])
def buy_tractor(tractor_id):
    if 'user_id' not in session:
        flash('Please login to purchase a tractor.', 'warning')
        return redirect(url_for('login'))

    tractor = Tractor.query.get_or_404(tractor_id)
    purchase_price = tractor.full_price * 100  # Simulating a purchase price

    if request.method == 'POST':
        payment_method = request.form.get('payment_method')
        upi_id = request.form.get('upi_id', '')
        delivery_address = request.form.get('delivery_address', '')
        landmark = request.form.get('landmark', '')
        mobile_number = request.form.get('mobile_number', '')

        if payment_method == 'upi' and not upi_id:
            flash('Please provide a valid UPI ID.', 'error')
            return redirect(url_for('buy_tractor', tractor_id=tractor_id))

        if payment_method == 'cod':
            flash(f'Order Confirmed! You will pay ₹{purchase_price:,.2f} on delivery for your {tractor.name}. Delivery to: {delivery_address}, Landmark: {landmark}. Agent will call: {mobile_number}', 'success')
        elif payment_method == 'upi':
            flash(f'Payment of ₹{purchase_price:,.2f} initiated for UPI ID {upi_id}. Your {tractor.name} order is processing. Delivery to: {delivery_address}', 'success')
        else:
            flash(f'Online payment of ₹{purchase_price:,.2f} successful! Congratulations on purchasing {tractor.name}. Delivery to: {delivery_address}', 'success')

        return redirect(url_for('home'))

    return render_template('buy.html', tractor=tractor, purchase_price=purchase_price)

if __name__ == '__main__':
    app.run(debug=True)

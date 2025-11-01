from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(15), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)  # 'customer' or 'maid'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    maid_profile = db.relationship('Maid', backref='user', uselist=False, cascade='all, delete-orphan')
    customer_bookings = db.relationship('Booking', foreign_keys='Booking.customer_id', backref='customer', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'user_type': self.user_type,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }


class Maid(db.Model):
    __tablename__ = 'maids'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    experience_years = db.Column(db.Integer, default=0)
    hourly_rate = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text)
    skills = db.Column(db.String(500))  # Comma-separated skills
    availability_status = db.Column(db.String(20), default='available')  # available, busy, offline
    rating = db.Column(db.Float, default=0.0)
    total_reviews = db.Column(db.Integer, default=0)
    address = db.Column(db.String(500))
    city = db.Column(db.String(100))
    profile_image = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    bookings = db.relationship('Booking', foreign_keys='Booking.maid_id', backref='maid', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.user.name,
            'phone': self.user.phone,
            'experience_years': self.experience_years,
            'hourly_rate': self.hourly_rate,
            'description': self.description,
            'skills': self.skills.split(',') if self.skills else [],
            'availability_status': self.availability_status,
            'rating': round(self.rating, 1),
            'total_reviews': self.total_reviews,
            'address': self.address,
            'city': self.city,
            'profile_image': self.profile_image
        }


class Booking(db.Model):
    __tablename__ = 'bookings'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    maid_id = db.Column(db.Integer, db.ForeignKey('maids.id'), nullable=False)
    booking_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    hours = db.Column(db.Integer, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, accepted, rejected, completed, cancelled
    address = db.Column(db.String(500), nullable=False)
    special_instructions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    payment = db.relationship('Payment', backref='booking', uselist=False, cascade='all, delete-orphan')
    review = db.relationship('Review', backref='booking', uselist=False, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'customer_id': self.customer_id,
            'customer_name': self.customer.name,
            'customer_phone': self.customer.phone,
            'maid_id': self.maid_id,
            'maid_name': self.maid.user.name,
            'booking_date': self.booking_date.isoformat(),
            'start_time': self.start_time.isoformat(),
            'hours': self.hours,
            'total_amount': self.total_amount,
            'status': self.status,
            'address': self.address,
            'special_instructions': self.special_instructions,
            'created_at': self.created_at.isoformat(),
            'payment_status': self.payment.status if self.payment else 'pending'
        }


class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False, unique=True)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50), nullable=False)  # gpay, upi, card, etc.
    razorpay_order_id = db.Column(db.String(100))
    razorpay_payment_id = db.Column(db.String(100))
    razorpay_signature = db.Column(db.String(255))
    transaction_id = db.Column(db.String(100))
    status = db.Column(db.String(20), default='pending')  # pending, success, failed, refunded
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'booking_id': self.booking_id,
            'amount': self.amount,
            'payment_method': self.payment_method,
            'transaction_id': self.transaction_id,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }


class Review(db.Model):
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False, unique=True)
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'booking_id': self.booking_id,
            'customer_name': self.booking.customer.name,
            'rating': self.rating,
            'comment': self.comment,
            'created_at': self.created_at.isoformat()
        }

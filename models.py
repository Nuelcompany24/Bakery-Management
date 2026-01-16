from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'bakery', 'worker', 'supply'
    skills = db.Column(db.String(500))
    availability = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    shifts = db.relationship('Shift', backref='posted_by', lazy=True)
    bookings = db.relationship('Booking', backref='worker', lazy=True)
    supply_requests = db.relationship('SupplyRequest', backref='requester', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Shift(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    workers_needed = db.Column(db.Integer, nullable=False)
    workers_booked = db.Column(db.Integer, default=0)
    wage = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='open')  # 'open', 'filled', 'cancelled'
    posted_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    bookings = db.relationship('Booking', backref='shift', lazy=True, cascade='all, delete-orphan')
    
    def is_bookable(self):
        # Check if shift is at least 24 hours away
        shift_datetime = datetime.combine(self.date, self.start_time)
        return shift_datetime > datetime.now() + timedelta(hours=24)
    
    def spots_available(self):
        return self.workers_needed - self.workers_booked

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    shift_id = db.Column(db.Integer, db.ForeignKey('shift.id'), nullable=False)
    worker_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='confirmed')  # 'confirmed', 'cancelled', 'completed'
    booked_at = db.Column(db.DateTime, default=datetime.utcnow)
    cancelled_at = db.Column(db.DateTime, nullable=True)
    
    __table_args__ = (db.UniqueConstraint('shift_id', 'worker_id', name='unique_shift_worker'),)

class SupplyRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    request_number = db.Column(db.String(20), unique=True, nullable=False)
    requested_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date_needed = db.Column(db.Date, nullable=False)
    priority = db.Column(db.String(20), default='normal')  # 'low', 'normal', 'high', 'urgent'
    status = db.Column(db.String(20), default='pending')  # 'pending', 'ordered', 'fulfilled', 'cancelled'
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    fulfilled_at = db.Column(db.DateTime, nullable=True)
    
    items = db.relationship('SupplyItem', backref='request', lazy=True, cascade='all, delete-orphan')

class SupplyItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('supply_request.id'), nullable=False)
    item_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False)  # 'kg', 'g', 'pieces', 'liters', 'boxes'
    
    __table_args__ = (db.UniqueConstraint('request_id', 'item_name', name='unique_request_item'),)
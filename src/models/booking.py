from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Booking(db.Model):
    __tablename__ = 'bookings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    talent_id = db.Column(db.Integer, db.ForeignKey('talents.id'), nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id'), nullable=False)
    
    # Booking details
    booking_date = db.Column(db.Date, nullable=False)
    booking_time = db.Column(db.Time, nullable=False)
    duration = db.Column(db.String(50), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    platform_fee = db.Column(db.Float, default=10.0)
    vat_amount = db.Column(db.Float, default=0.0)
    
    # Customer details
    customer_name = db.Column(db.String(100), nullable=False)
    customer_email = db.Column(db.String(100), nullable=False)
    customer_phone = db.Column(db.String(20), nullable=False)
    notes = db.Column(db.Text)
    
    # Payment details
    payment_method = db.Column(db.String(50), nullable=False)
    payment_status = db.Column(db.String(20), default='pending')  # pending, paid, failed, refunded
    payment_id = db.Column(db.String(100))
    
    # Booking status
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, completed, cancelled
    cancellation_reason = db.Column(db.Text)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    confirmed_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    cancelled_at = db.Column(db.DateTime)
    
    # Relationships
    user = db.relationship('User', backref='bookings')
    service = db.relationship('Service', backref='bookings')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'talent_id': self.talent_id,
            'service_id': self.service_id,
            'booking_date': self.booking_date.isoformat() if self.booking_date else None,
            'booking_time': self.booking_time.strftime('%H:%M') if self.booking_time else None,
            'duration': self.duration,
            'total_amount': self.total_amount,
            'platform_fee': self.platform_fee,
            'vat_amount': self.vat_amount,
            'customer_name': self.customer_name,
            'customer_email': self.customer_email,
            'customer_phone': self.customer_phone,
            'notes': self.notes,
            'payment_method': self.payment_method,
            'payment_status': self.payment_status,
            'status': self.status,
            'cancellation_reason': self.cancellation_reason,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50), nullable=False)
    payment_gateway = db.Column(db.String(50))  # mada, visa, mastercard, applepay
    transaction_id = db.Column(db.String(100))
    gateway_response = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, success, failed, refunded
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime)
    
    # Relationships
    booking = db.relationship('Booking', backref='payments')
    
    def to_dict(self):
        return {
            'id': self.id,
            'booking_id': self.booking_id,
            'amount': self.amount,
            'payment_method': self.payment_method,
            'payment_gateway': self.payment_gateway,
            'transaction_id': self.transaction_id,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'processed_at': self.processed_at.isoformat() if self.processed_at else None
        }


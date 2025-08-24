from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Talent(db.Model):
    __tablename__ = 'talents'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    specialty = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    experience_years = db.Column(db.Integer, nullable=False)
    rating = db.Column(db.Float, default=0.0)
    total_reviews = db.Column(db.Integer, default=0)
    completed_projects = db.Column(db.Integer, default=0)
    response_time = db.Column(db.String(50), default='خلال ساعة')
    languages = db.Column(db.String(200), default='العربية')
    profile_image = db.Column(db.String(200))
    cover_image = db.Column(db.String(200))
    is_verified = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='talent_profile')
    services = db.relationship('Service', backref='talent', lazy=True, cascade='all, delete-orphan')
    bookings = db.relationship('Booking', backref='talent', lazy=True)
    reviews = db.relationship('Review', backref='talent', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'specialty': self.specialty,
            'category': self.category,
            'location': self.location,
            'description': self.description,
            'experience_years': self.experience_years,
            'rating': self.rating,
            'total_reviews': self.total_reviews,
            'completed_projects': self.completed_projects,
            'response_time': self.response_time,
            'languages': self.languages.split(',') if self.languages else [],
            'profile_image': self.profile_image,
            'cover_image': self.cover_image,
            'is_verified': self.is_verified,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Service(db.Model):
    __tablename__ = 'services'
    
    id = db.Column(db.Integer, primary_key=True)
    talent_id = db.Column(db.Integer, db.ForeignKey('talents.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    duration = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'talent_id': self.talent_id,
            'title': self.title,
            'description': self.description,
            'duration': self.duration,
            'price': self.price,
            'is_active': self.is_active
        }

class Review(db.Model):
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    talent_id = db.Column(db.Integer, db.ForeignKey('talents.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='reviews')
    booking = db.relationship('Booking', backref='review', uselist=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'talent_id': self.talent_id,
            'user_name': self.user.name if self.user else 'مستخدم',
            'rating': self.rating,
            'comment': self.comment,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


#!/usr/bin/env python3
"""
Seed data script for Mohabat Aseer platform
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.models.user import db, User
from src.models.talent import Talent, Service, Review
from src.models.booking import Booking
from src.main import app
from datetime import datetime, date, time

def seed_data():
    """Seed the database with sample data"""
    
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        print("Creating sample users...")
        
        # Create sample users
        users = [
            User(name='سارة أحمد', email='sara@example.com', phone='0501234567', user_type='client'),
            User(name='محمد العلي', email='mohammed@example.com', phone='0501234568', user_type='client'),
            User(name='نوال الزهراني', email='nowal@example.com', phone='0501234569', user_type='client'),
            User(name='فاطمة الشهري', email='fatima@example.com', phone='0501234570', user_type='talent'),
            User(name='أحمد القحطاني', email='ahmed@example.com', phone='0501234571', user_type='talent'),
            User(name='نورا العسيري', email='nora@example.com', phone='0501234572', user_type='talent'),
            User(name='مريم الغامدي', email='mariam@example.com', phone='0501234573', user_type='talent'),
            User(name='سعد الشهراني', email='saad@example.com', phone='0501234574', user_type='talent'),
            User(name='خالد العمري', email='khalid@example.com', phone='0501234575', user_type='talent'),
        ]
        
        for user in users:
            db.session.add(user)
        
        db.session.commit()
        
        print("Creating sample talents...")
        
        # Create sample talents
        talents = [
            Talent(
                user_id=4,  # فاطمة الشهري
                name='فاطمة الشهري',
                specialty='فن القط العسيري',
                category='فنون تراثية',
                location='أبها',
                description='خبيرة في فن القط العسيري التقليدي مع أكثر من 15 سنة خبرة في تعليم هذا الفن الأصيل',
                experience_years=15,
                rating=4.9,
                total_reviews=127,
                completed_projects=89,
                response_time='خلال ساعة',
                languages='العربية,الإنجليزية',
                is_verified=True
            ),
            Talent(
                user_id=5,  # أحمد القحطاني
                name='أحمد القحطاني',
                specialty='التصوير الفوتوغرافي',
                category='تصوير',
                location='خميس مشيط',
                description='مصور محترف متخصص في تصوير المناظر الطبيعية والفعاليات مع خبرة 8 سنوات',
                experience_years=8,
                rating=4.8,
                total_reviews=89,
                completed_projects=156,
                response_time='خلال ساعتين',
                languages='العربية,الإنجليزية',
                is_verified=True
            ),
            Talent(
                user_id=6,  # نورا العسيري
                name='نورا العسيري',
                specialty='الطبخ التراثي',
                category='طبخ',
                location='النماص',
                description='طباخة ماهرة في الأكلات الشعبية العسيرية الأصيلة مع خبرة 12 سنة',
                experience_years=12,
                rating=4.9,
                total_reviews=156,
                completed_projects=203,
                response_time='خلال 30 دقيقة',
                languages='العربية',
                is_verified=True
            ),
            Talent(
                user_id=7,  # مريم الغامدي
                name='مريم الغامدي',
                specialty='الحرف اليدوية',
                category='حرف يدوية',
                location='أبها',
                description='حرفية ماهرة في صناعة المنتجات التراثية اليدوية والسدو',
                experience_years=10,
                rating=4.8,
                total_reviews=94,
                completed_projects=67,
                response_time='خلال ساعة',
                languages='العربية',
                is_verified=True
            ),
            Talent(
                user_id=8,  # سعد الشهراني
                name='سعد الشهراني',
                specialty='الموسيقى الشعبية',
                category='موسيقى',
                location='بيشة',
                description='عازف ومغني متخصص في التراث الموسيقي العسيري',
                experience_years=20,
                rating=4.7,
                total_reviews=73,
                completed_projects=45,
                response_time='خلال 3 ساعات',
                languages='العربية',
                is_verified=True
            ),
            Talent(
                user_id=9,  # خالد العمري
                name='خالد العمري',
                specialty='الرسم والخط',
                category='رسم',
                location='محايل عسير',
                description='فنان تشكيلي وخطاط متخصص في الفن العربي الأصيل',
                experience_years=7,
                rating=4.6,
                total_reviews=67,
                completed_projects=34,
                response_time='خلال يوم',
                languages='العربية,الإنجليزية',
                is_verified=False
            )
        ]
        
        for talent in talents:
            db.session.add(talent)
        
        db.session.commit()
        
        print("Creating sample services...")
        
        # Create sample services
        services = [
            # فاطمة الشهري - فن القط العسيري
            Service(talent_id=1, title='ورشة فن القط العسيري للمبتدئين', description='تعلم أساسيات فن القط العسيري التقليدي', duration='3 ساعات', price=200),
            Service(talent_id=1, title='ورشة متقدمة في فن القط', description='ورشة متقدمة لتطوير مهارات فن القط العسيري', duration='5 ساعات', price=350),
            Service(talent_id=1, title='جلسة فردية مخصصة', description='جلسة تدريب فردية مخصصة حسب احتياجاتك', duration='2 ساعة', price=300),
            
            # أحمد القحطاني - التصوير
            Service(talent_id=2, title='جلسة تصوير شخصي', description='جلسة تصوير احترافية للأفراد', duration='2 ساعة', price=300),
            Service(talent_id=2, title='تصوير فعالية', description='تصوير الفعاليات والمناسبات', duration='4 ساعات', price=800),
            Service(talent_id=2, title='ورشة تعليم التصوير', description='تعلم أساسيات التصوير الفوتوغرافي', duration='3 ساعات', price=250),
            
            # نورا العسيري - الطبخ
            Service(talent_id=3, title='ورشة الطبخ التراثي', description='تعلم طبخ الأكلات العسيرية الأصيلة', duration='4 ساعات', price=150),
            Service(talent_id=3, title='طبخ وجبة تراثية كاملة', description='إعداد وجبة تراثية كاملة للمناسبات', duration='6 ساعات', price=400),
            
            # مريم الغامدي - الحرف اليدوية
            Service(talent_id=4, title='ورشة السدو التقليدي', description='تعلم فن السدو العسيري التقليدي', duration='4 ساعات', price=180),
            Service(talent_id=4, title='صناعة المنتجات اليدوية', description='تعلم صناعة المنتجات التراثية اليدوية', duration='3 ساعات', price=220),
            
            # سعد الشهراني - الموسيقى
            Service(talent_id=5, title='أمسية موسيقية تراثية', description='أمسية موسيقية بالتراث العسيري', duration='2 ساعة', price=400),
            Service(talent_id=5, title='تعليم الآلات الشعبية', description='تعلم العزف على الآلات الموسيقية الشعبية', duration='1 ساعة', price=200),
            
            # خالد العمري - الرسم
            Service(talent_id=6, title='ورشة الرسم التشكيلي', description='تعلم أساسيات الرسم والفن التشكيلي', duration='3 ساعات', price=250),
            Service(talent_id=6, title='تعليم الخط العربي', description='تعلم فن الخط العربي الأصيل', duration='2 ساعة', price=200),
        ]
        
        for service in services:
            db.session.add(service)
        
        db.session.commit()
        
        print("Creating sample reviews...")
        
        # Create sample reviews
        reviews = [
            Review(talent_id=1, user_id=1, booking_id=1, rating=5, comment='تجربة رائعة! تعلمت الكثير عن فن القط العسيري'),
            Review(talent_id=1, user_id=2, booking_id=2, rating=5, comment='معلمة ممتازة وصبورة، أنصح بشدة'),
            Review(talent_id=2, user_id=1, booking_id=3, rating=5, comment='مصور محترف جداً والصور كانت رائعة'),
            Review(talent_id=3, user_id=2, booking_id=4, rating=5, comment='أفضل ورشة طبخ حضرتها، الأكل كان لذيذ جداً'),
            Review(talent_id=4, user_id=3, booking_id=5, rating=4, comment='تعلمت مهارات جديدة في الحرف اليدوية'),
            Review(talent_id=5, user_id=1, booking_id=6, rating=5, comment='أمسية موسيقية مميزة جداً'),
        ]
        
        for review in reviews:
            db.session.add(review)
        
        db.session.commit()
        
        print("Sample data created successfully!")
        print(f"Created {len(users)} users")
        print(f"Created {len(talents)} talents")
        print(f"Created {len(services)} services")
        print(f"Created {len(reviews)} reviews")

if __name__ == '__main__':
    seed_data()


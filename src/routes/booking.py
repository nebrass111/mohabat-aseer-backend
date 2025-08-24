from flask import Blueprint, request, jsonify
from datetime import datetime, date, time
from src.models.user import db, User
from src.models.talent import Talent, Service
from src.models.booking import Booking, Payment
import uuid

booking_bp = Blueprint('booking', __name__)

@booking_bp.route('/bookings', methods=['POST'])
def create_booking():
    """Create a new booking"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = [
            'talent_id', 'service_id', 'booking_date', 'booking_time',
            'customer_name', 'customer_email', 'customer_phone', 'payment_method'
        ]
        
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate talent and service exist
        talent = Talent.query.get(data['talent_id'])
        if not talent or not talent.is_active:
            return jsonify({'error': 'Talent not found'}), 404
        
        service = Service.query.get(data['service_id'])
        if not service or not service.is_active or service.talent_id != talent.id:
            return jsonify({'error': 'Service not found'}), 404
        
        # Parse date and time
        try:
            booking_date = datetime.strptime(data['booking_date'], '%Y-%m-%d').date()
            booking_time = datetime.strptime(data['booking_time'], '%H:%M').time()
        except ValueError:
            return jsonify({'error': 'Invalid date or time format'}), 400
        
        # Check if the time slot is available
        existing_booking = Booking.query.filter(
            Booking.talent_id == data['talent_id'],
            Booking.booking_date == booking_date,
            Booking.booking_time == booking_time,
            Booking.status.in_(['pending', 'confirmed'])
        ).first()
        
        if existing_booking:
            return jsonify({'error': 'Time slot is not available'}), 409
        
        # Calculate amounts
        base_amount = service.price
        platform_fee = base_amount * 0.05  # 5% platform fee
        vat_amount = (base_amount + platform_fee) * 0.15  # 15% VAT
        total_amount = base_amount + platform_fee + vat_amount
        
        # Create booking
        booking = Booking(
            user_id=data.get('user_id'),  # Optional for guest bookings
            talent_id=data['talent_id'],
            service_id=data['service_id'],
            booking_date=booking_date,
            booking_time=booking_time,
            duration=service.duration,
            total_amount=total_amount,
            platform_fee=platform_fee,
            vat_amount=vat_amount,
            customer_name=data['customer_name'],
            customer_email=data['customer_email'],
            customer_phone=data['customer_phone'],
            notes=data.get('notes', ''),
            payment_method=data['payment_method'],
            status='pending'
        )
        
        db.session.add(booking)
        db.session.commit()
        
        # Create payment record
        payment = Payment(
            booking_id=booking.id,
            amount=total_amount,
            payment_method=data['payment_method'],
            transaction_id=str(uuid.uuid4()),
            status='pending'
        )
        
        db.session.add(payment)
        db.session.commit()
        
        result = booking.to_dict()
        result['service'] = service.to_dict()
        result['talent'] = talent.to_dict()
        
        return jsonify(result), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/bookings/<int:booking_id>', methods=['GET'])
def get_booking(booking_id):
    """Get booking details"""
    try:
        booking = Booking.query.get_or_404(booking_id)
        
        result = booking.to_dict()
        result['service'] = booking.service.to_dict()
        result['talent'] = booking.talent.to_dict()
        
        if booking.user:
            result['user'] = {
                'id': booking.user.id,
                'name': booking.user.name,
                'email': booking.user.email
            }
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/bookings/<int:booking_id>/confirm', methods=['POST'])
def confirm_booking(booking_id):
    """Confirm a booking (talent action)"""
    try:
        booking = Booking.query.get_or_404(booking_id)
        
        if booking.status != 'pending':
            return jsonify({'error': 'Booking cannot be confirmed'}), 400
        
        booking.status = 'confirmed'
        booking.confirmed_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify(booking.to_dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/bookings/<int:booking_id>/complete', methods=['POST'])
def complete_booking(booking_id):
    """Mark booking as completed"""
    try:
        booking = Booking.query.get_or_404(booking_id)
        
        if booking.status != 'confirmed':
            return jsonify({'error': 'Booking cannot be completed'}), 400
        
        booking.status = 'completed'
        booking.completed_at = datetime.utcnow()
        
        # Update talent stats
        talent = booking.talent
        talent.completed_projects += 1
        
        db.session.commit()
        
        return jsonify(booking.to_dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/bookings/<int:booking_id>/cancel', methods=['POST'])
def cancel_booking(booking_id):
    """Cancel a booking"""
    try:
        data = request.get_json()
        booking = Booking.query.get_or_404(booking_id)
        
        if booking.status in ['completed', 'cancelled']:
            return jsonify({'error': 'Booking cannot be cancelled'}), 400
        
        booking.status = 'cancelled'
        booking.cancelled_at = datetime.utcnow()
        booking.cancellation_reason = data.get('reason', '')
        
        db.session.commit()
        
        return jsonify(booking.to_dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/talents/<int:talent_id>/bookings', methods=['GET'])
def get_talent_bookings(talent_id):
    """Get all bookings for a talent"""
    try:
        talent = Talent.query.get_or_404(talent_id)
        
        status_filter = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        query = Booking.query.filter_by(talent_id=talent_id)
        
        if status_filter:
            query = query.filter_by(status=status_filter)
        
        bookings = query.order_by(Booking.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        result = {
            'bookings': [booking.to_dict() for booking in bookings.items],
            'total': bookings.total,
            'pages': bookings.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': bookings.has_next,
            'has_prev': bookings.has_prev
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/users/<int:user_id>/bookings', methods=['GET'])
def get_user_bookings(user_id):
    """Get all bookings for a user"""
    try:
        user = User.query.get_or_404(user_id)
        
        status_filter = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        query = Booking.query.filter_by(user_id=user_id)
        
        if status_filter:
            query = query.filter_by(status=status_filter)
        
        bookings = query.order_by(Booking.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        result = {
            'bookings': [booking.to_dict() for booking in bookings.items],
            'total': bookings.total,
            'pages': bookings.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': bookings.has_next,
            'has_prev': bookings.has_prev
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/talents/<int:talent_id>/availability', methods=['GET'])
def check_availability(talent_id):
    """Check talent availability for a specific date"""
    try:
        talent = Talent.query.get_or_404(talent_id)
        
        date_str = request.args.get('date')
        if not date_str:
            return jsonify({'error': 'Date parameter is required'}), 400
        
        try:
            check_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid date format'}), 400
        
        # Get all bookings for the date
        booked_times = db.session.query(Booking.booking_time)\
            .filter(
                Booking.talent_id == talent_id,
                Booking.booking_date == check_date,
                Booking.status.in_(['pending', 'confirmed'])
            ).all()
        
        booked_times_list = [time.strftime('%H:%M') for time, in booked_times]
        
        # Generate available time slots (9 AM to 9 PM)
        available_times = []
        for hour in range(9, 21):  # 9 AM to 9 PM
            for minute in [0, 30]:  # Every 30 minutes
                time_slot = f"{hour:02d}:{minute:02d}"
                if time_slot not in booked_times_list:
                    available_times.append(time_slot)
        
        return jsonify({
            'date': date_str,
            'available_times': available_times,
            'booked_times': booked_times_list
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


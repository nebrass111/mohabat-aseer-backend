from flask import Blueprint, request, jsonify
from src.models.user import db
from src.models.talent import Talent, Service, Review
from sqlalchemy import or_, and_

talent_bp = Blueprint('talent', __name__)

@talent_bp.route('/talents', methods=['GET'])
def get_talents():
    """Get all talents with optional filtering"""
    try:
        # Get query parameters
        category = request.args.get('category')
        location = request.args.get('location')
        search = request.args.get('search')
        min_rating = request.args.get('min_rating', type=float)
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 12, type=int)
        
        # Build query
        query = Talent.query.filter(Talent.is_active == True)
        
        # Apply filters
        if category and category != 'all':
            query = query.filter(Talent.category == category)
        
        if location and location != 'all':
            query = query.filter(Talent.location == location)
        
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Talent.name.ilike(search_term),
                    Talent.specialty.ilike(search_term),
                    Talent.description.ilike(search_term)
                )
            )
        
        if min_rating:
            query = query.filter(Talent.rating >= min_rating)
        
        # Order by rating and created date
        query = query.order_by(Talent.rating.desc(), Talent.created_at.desc())
        
        # Paginate
        talents = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        # Format response
        result = {
            'talents': [talent.to_dict() for talent in talents.items],
            'total': talents.total,
            'pages': talents.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': talents.has_next,
            'has_prev': talents.has_prev
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@talent_bp.route('/talents/<int:talent_id>', methods=['GET'])
def get_talent(talent_id):
    """Get specific talent details"""
    try:
        talent = Talent.query.get_or_404(talent_id)
        
        if not talent.is_active:
            return jsonify({'error': 'Talent not found'}), 404
        
        # Get talent services
        services = Service.query.filter_by(
            talent_id=talent_id, 
            is_active=True
        ).all()
        
        # Get recent reviews
        reviews = Review.query.filter_by(talent_id=talent_id)\
            .order_by(Review.created_at.desc())\
            .limit(10).all()
        
        result = talent.to_dict()
        result['services'] = [service.to_dict() for service in services]
        result['recent_reviews'] = [review.to_dict() for review in reviews]
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@talent_bp.route('/talents/<int:talent_id>/services', methods=['GET'])
def get_talent_services(talent_id):
    """Get all services for a specific talent"""
    try:
        talent = Talent.query.get_or_404(talent_id)
        
        services = Service.query.filter_by(
            talent_id=talent_id,
            is_active=True
        ).all()
        
        return jsonify([service.to_dict() for service in services]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@talent_bp.route('/talents/<int:talent_id>/reviews', methods=['GET'])
def get_talent_reviews(talent_id):
    """Get all reviews for a specific talent"""
    try:
        talent = Talent.query.get_or_404(talent_id)
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        reviews = Review.query.filter_by(talent_id=talent_id)\
            .order_by(Review.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        result = {
            'reviews': [review.to_dict() for review in reviews.items],
            'total': reviews.total,
            'pages': reviews.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': reviews.has_next,
            'has_prev': reviews.has_prev
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@talent_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all talent categories"""
    try:
        categories = db.session.query(Talent.category)\
            .filter(Talent.is_active == True)\
            .distinct().all()
        
        category_list = [cat[0] for cat in categories]
        return jsonify(category_list), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@talent_bp.route('/locations', methods=['GET'])
def get_locations():
    """Get all talent locations"""
    try:
        locations = db.session.query(Talent.location)\
            .filter(Talent.is_active == True)\
            .distinct().all()
        
        location_list = [loc[0] for loc in locations]
        return jsonify(location_list), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@talent_bp.route('/search', methods=['GET'])
def search_talents():
    """Advanced search for talents"""
    try:
        query_text = request.args.get('q', '')
        category = request.args.get('category')
        location = request.args.get('location')
        min_rating = request.args.get('min_rating', type=float)
        max_price = request.args.get('max_price', type=float)
        
        # Build search query
        query = Talent.query.filter(Talent.is_active == True)
        
        if query_text:
            search_term = f"%{query_text}%"
            query = query.filter(
                or_(
                    Talent.name.ilike(search_term),
                    Talent.specialty.ilike(search_term),
                    Talent.description.ilike(search_term)
                )
            )
        
        if category:
            query = query.filter(Talent.category == category)
        
        if location:
            query = query.filter(Talent.location == location)
        
        if min_rating:
            query = query.filter(Talent.rating >= min_rating)
        
        # Join with services for price filtering
        if max_price:
            query = query.join(Service).filter(Service.price <= max_price)
        
        talents = query.order_by(Talent.rating.desc()).all()
        
        return jsonify([talent.to_dict() for talent in talents]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


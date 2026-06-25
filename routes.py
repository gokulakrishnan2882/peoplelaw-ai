"""
PeopleLaw AI — Flask Routes
All REST API endpoints for auth, legal analysis, feedback, and admin.
"""
import json
import logging
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify, render_template, send_from_directory
from flask_jwt_extended import (
    create_access_token, jwt_required, get_jwt_identity,
    get_jwt
)

from extensions import db, bcrypt
from models import User, Category, Law, LegalQuery, Feedback
from ai_service import analyse_with_gemini

logger = logging.getLogger(__name__)

# ── Blueprints ────────────────────────────────────────────────
main_bp  = Blueprint('main',  __name__)
auth_bp  = Blueprint('auth',  __name__, url_prefix='/api/auth')
legal_bp = Blueprint('legal', __name__, url_prefix='/api/legal')
feed_bp  = Blueprint('feed',  __name__, url_prefix='/api/feedback')
admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

# ── Page Routes ───────────────────────────────────────────────
@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/login')
def login_page():
    return render_template('login.html')

@main_bp.route('/register')
def register_page():
    return render_template('register.html')

@main_bp.route('/dashboard')
def dashboard_page():
    return render_template('dashboard.html')

@main_bp.route('/admin')
def admin_page():
    return render_template('admin.html')

# ═══════════════════════════════════════════════════════════════
# AUTH ROUTES
# ═══════════════════════════════════════════════════════════════

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    full_name = data.get('full_name', '').strip()
    email     = data.get('email', '').strip().lower()
    password  = data.get('password', '')
    role      = data.get('role', 'citizen')

    # Validation
    if not all([full_name, email, password]):
        return jsonify({'error': 'Full name, email and password are required'}), 400
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    if role not in ('citizen', 'admin'):
        role = 'citizen'

    # Check duplicate
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 409

    hashed = bcrypt.generate_password_hash(password).decode('utf-8')
    user   = User(full_name=full_name, email=email, password=hashed, role=role)
    db.session.add(user)
    db.session.commit()

    token = create_access_token(
        identity=str(user.user_id),
        additional_claims={'role': user.role, 'name': user.full_name}
    )
    return jsonify({
        'message': 'Registration successful',
        'token':   token,
        'user':    user.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    email    = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not all([email, password]):
        return jsonify({'error': 'Email and password are required'}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.check_password_hash(user.password, password):
        return jsonify({'error': 'Invalid email or password'}), 401

    token = create_access_token(
        identity=str(user.user_id),
        additional_claims={'role': user.role, 'name': user.full_name}
    )
    return jsonify({
        'message': 'Login successful',
        'token':   token,
        'user':    user.to_dict()
    }), 200


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    return jsonify({'message': 'Logged out successfully'}), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user    = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify({'user': user.to_dict()}), 200


# ═══════════════════════════════════════════════════════════════
# LEGAL ROUTES
# ═══════════════════════════════════════════════════════════════

@legal_bp.route('/analyse', methods=['POST'])
def analyse():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    problem  = data.get('problem', '').strip()
    language = data.get('language', 'English')
    user_id  = data.get('userId')

    if not problem or len(problem) < 10:
        return jsonify({'error': 'Please describe your problem in at least 10 characters'}), 400

    # Call AI
    ai_result = analyse_with_gemini(problem, language)

    # Save query to DB
    query = LegalQuery(
        user_id     = int(user_id) if user_id else None,
        problem     = problem,
        category    = ai_result.get('category'),
        ai_response = ai_result,
        language    = language
    )
    db.session.add(query)
    db.session.commit()

    return jsonify({
        'query_id': query.query_id,
        'result':   ai_result
    }), 200


@legal_bp.route('/history', methods=['GET'])
@jwt_required()
def history():
    user_id = int(get_jwt_identity())
    page    = request.args.get('page', 1, type=int)
    per_page = 10

    queries = (LegalQuery.query
               .filter_by(user_id=user_id)
               .order_by(LegalQuery.created_at.desc())
               .paginate(page=page, per_page=per_page, error_out=False))

    return jsonify({
        'queries': [q.to_dict() for q in queries.items],
        'total':   queries.total,
        'pages':   queries.pages,
        'page':    page
    }), 200


@legal_bp.route('/categories', methods=['GET'])
def categories():
    cats = Category.query.all()
    return jsonify({'categories': [c.to_dict() for c in cats]}), 200


@legal_bp.route('/laws', methods=['GET'])
def get_laws():
    page  = request.args.get('page', 1, type=int)
    cat   = request.args.get('category', '')
    query = Law.query
    if cat:
        query = query.filter(Law.category.ilike(f'%{cat}%'))
    laws  = query.order_by(Law.act_name).paginate(page=page, per_page=20, error_out=False)
    return jsonify({
        'laws':  [l.to_dict() for l in laws.items],
        'total': laws.total,
        'pages': laws.pages
    }), 200


@legal_bp.route('/laws', methods=['POST'])
@jwt_required()
def add_law():
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json()
    law  = Law(
        act_name            = data.get('act_name'),
        year                = data.get('year'),
        category            = data.get('category'),
        section_number      = data.get('section_number'),
        section_title       = data.get('section_title'),
        description         = data.get('description'),
        plain_english       = data.get('plain_english'),
        keywords            = data.get('keywords'),
        complaint_authority = data.get('complaint_authority'),
        helpline            = data.get('helpline'),
        time_limit          = data.get('time_limit')
    )
    db.session.add(law)
    db.session.commit()
    return jsonify({'message': 'Law added successfully', 'law': law.to_dict()}), 201


@legal_bp.route('/laws/<int:law_id>', methods=['PUT'])
@jwt_required()
def update_law(law_id):
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    law  = Law.query.get_or_404(law_id)
    data = request.get_json()
    for field in ['act_name','year','category','section_number','section_title',
                  'description','plain_english','keywords','complaint_authority','helpline','time_limit']:
        if field in data:
            setattr(law, field, data[field])
    db.session.commit()
    return jsonify({'message': 'Law updated', 'law': law.to_dict()}), 200


@legal_bp.route('/laws/<int:law_id>', methods=['DELETE'])
@jwt_required()
def delete_law(law_id):
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    law = Law.query.get_or_404(law_id)
    db.session.delete(law)
    db.session.commit()
    return jsonify({'message': 'Law deleted'}), 200


# ═══════════════════════════════════════════════════════════════
# FEEDBACK ROUTES
# ═══════════════════════════════════════════════════════════════

@feed_bp.route('', methods=['POST'])
def submit_feedback():
    data     = request.get_json()
    query_id = data.get('queryId') or data.get('query_id')
    if not query_id:
        return jsonify({'error': 'query_id is required'}), 400

    fb = Feedback(
        query_id = query_id,
        helpful  = data.get('helpful'),
        rating   = data.get('rating'),
        comments = data.get('comment') or data.get('comments', '')
    )
    db.session.add(fb)
    db.session.commit()
    return jsonify({'message': 'Feedback submitted. Thank you!'}), 201


@feed_bp.route('', methods=['GET'])
@jwt_required()
def get_feedback():
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    feedbacks = (Feedback.query
                 .order_by(Feedback.created_at.desc())
                 .limit(100).all())
    return jsonify({'feedback': [f.to_dict() for f in feedbacks]}), 200


# ═══════════════════════════════════════════════════════════════
# ADMIN ROUTES
# ═══════════════════════════════════════════════════════════════

@admin_bp.route('/stats', methods=['GET'])
@jwt_required()
def stats():
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    total_users   = User.query.count()
    total_queries = LegalQuery.query.count()
    total_feedback = Feedback.query.count()

    # Category breakdown
    from sqlalchemy import func
    cat_data = (db.session.query(LegalQuery.category, func.count(LegalQuery.query_id))
                .group_by(LegalQuery.category)
                .order_by(func.count(LegalQuery.query_id).desc())
                .all())
    categories = [{'name': c[0] or 'Unknown', 'count': c[1]} for c in cat_data]

    # Recent queries
    recent = (LegalQuery.query
              .order_by(LegalQuery.created_at.desc())
              .limit(10).all())

    return jsonify({
        'total_users':    total_users,
        'total_queries':  total_queries,
        'total_feedback': total_feedback,
        'categories':     categories,
        'recent_queries': [q.to_dict() for q in recent]
    }), 200


@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify({'users': [u.to_dict() for u in users]}), 200


@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'User deleted'}), 200

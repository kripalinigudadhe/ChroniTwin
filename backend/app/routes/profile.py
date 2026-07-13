from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, Profile

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404
        
    return jsonify({
        'success': True,
        'username': user.username,
        'email': user.email,
        'avatar': user.profile.avatar if user.profile else '🧠',
        'bio': user.profile.bio if user.profile else '',
        'emotionalScore': user.profile.emotional_score if user.profile else 75,
        'memberSince': user.profile.member_since.isoformat() if (user.profile and user.profile.member_since) else user.created_at.isoformat()
    }), 200


@profile_bp.route('', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404
        
    data = request.get_json() or {}
    
    # Extract values
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    avatar = data.get('avatar', '').strip() # Can be emoji, url, or base64 string
    bio = data.get('bio', '').strip()

    if username:
        user.username = username
    if email:
        # Check if email is being updated and if it belongs to someone else
        if email != user.email:
            existing = User.query.filter_by(email=email).first()
            if existing:
                return jsonify({'success': False, 'message': 'Email already in use by another user.'}), 400
            user.email = email

    if not user.profile:
        user.profile = Profile(user_id=user.id)
        db.session.add(user.profile)
        
    if avatar:
        user.profile.avatar = avatar
    if bio is not None:
        user.profile.bio = bio

    try:
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully.',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'createdAt': user.created_at.isoformat(),
                'profile': user.profile.to_json()
            }
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500


@profile_bp.route('/upload-avatar', methods=['POST'])
@jwt_required()
def upload_avatar():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404

    data = request.get_json() or {}
    file_base64 = data.get('avatar_base64', '')
    
    if not file_base64:
        # Fallback to check if a file was uploaded via multipart/form-data
        if 'file' in request.files:
            file = request.files['file']
            import base64
            file_base64 = f"data:{file.content_type};base64,{base64.b64encode(file.read()).decode('utf-8')}"

    if not file_base64:
        return jsonify({'success': False, 'message': 'No avatar data provided.'}), 400

    if not user.profile:
        user.profile = Profile(user_id=user.id)
        db.session.add(user.profile)

    user.profile.avatar = file_base64
    try:
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Avatar uploaded successfully.',
            'avatar': file_base64
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, Setting

settings_bp = Blueprint('settings', __name__)

@settings_bp.route('', methods=['GET'])
@jwt_required()
def get_settings():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404
        
    if not user.settings:
        # Create default settings if not exists
        user.settings = Setting(user_id=user.id)
        db.session.add(user.settings)
        db.session.commit()
        
    return jsonify({
        'success': True,
        'settings': user.settings.to_json()
    }), 200


@settings_bp.route('', methods=['PUT'])
@jwt_required()
def update_settings():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404
        
    data = request.get_json() or {}
    
    if not user.settings:
        user.settings = Setting(user_id=user.id)
        db.session.add(user.settings)

    # Update toggles if provided in JSON
    if 'aiInsights' in data:
        user.settings.ai_insights = bool(data['aiInsights'])
    if 'memoryReminders' in data:
        user.settings.memory_reminders = bool(data['memoryReminders'])
    if 'systemUpdates' in data:
        user.settings.system_updates = bool(data['systemUpdates'])
    if 'theme' in data:
        user.settings.theme = data['theme']

    try:
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Settings updated successfully.',
            'settings': user.settings.to_json()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, Memory

memories_bp = Blueprint('memories', __name__)

@memories_bp.route('', methods=['GET'])
@jwt_required()
def get_memories():
    user_id = get_jwt_identity()
    memories = Memory.query.filter_by(user_id=int(user_id)).order_by(Memory.date.desc(), Memory.created_at.desc()).all()
    return jsonify([m.to_json() for m in memories]), 200


@memories_bp.route('', methods=['POST'])
@jwt_required()
def add_memory():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    
    title = data.get('title', '').strip()
    date = data.get('date', '').strip()
    m_type = data.get('type', 'Image').strip()
    description = data.get('description', '').strip()
    tags = data.get('tags', '').strip()
    file_base64 = data.get('fileBase64', '').strip()

    if not title or not date or not file_base64:
        return jsonify({'success': False, 'message': 'Title, date, and file data are required.'}), 400

    try:
        new_memory = Memory(
            user_id=int(user_id),
            title=title,
            date=date,
            type=m_type,
            description=description,
            tags=tags,
            file_base64=file_base64
        )
        db.session.add(new_memory)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Memory saved to vault successfully.',
            'memory': new_memory.to_json()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500


@memories_bp.route('/<int:memory_id>', methods=['DELETE'])
@jwt_required()
def delete_memory(memory_id):
    user_id = get_jwt_identity()
    memory = Memory.query.filter_by(id=memory_id, user_id=int(user_id)).first()
    
    if not memory:
        return jsonify({'success': False, 'message': 'Memory not found.'}), 404
        
    try:
        db.session.delete(memory)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Memory deleted successfully.'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, JournalEntry, Profile

journal_bp = Blueprint('journal', __name__)

MOOD_VALUES = {
    '🧘': 80,  # Calm
    '😊': 95,  # Happy
    '😔': 60,  # Reflective
    '⚡': 85,  # Energetic
    '😰': 40   # Anxious
}

def update_user_emotional_score(user_id):
    # Fetch recent journals (up to last 10) to calculate running average
    recent_journals = JournalEntry.query.filter_by(user_id=user_id).order_by(JournalEntry.created_at.desc()).limit(10).all()
    if not recent_journals:
        return
    
    total_val = 0
    count = 0
    for entry in recent_journals:
        # Match mood emoji or string
        val = MOOD_VALUES.get(entry.mood, 75) # Default 75 if emoji is not in map
        total_val += val
        count += 1
        
    avg_score = int(total_val / count)
    
    profile = Profile.query.filter_by(user_id=user_id).first()
    if profile:
        profile.emotional_score = avg_score
        db.session.commit()

@journal_bp.route('', methods=['GET'])
@jwt_required()
def get_journals():
    user_id = get_jwt_identity()
    entries = JournalEntry.query.filter_by(user_id=int(user_id)).order_by(JournalEntry.date.desc(), JournalEntry.created_at.desc()).all()
    return jsonify([e.to_json() for e in entries]), 200


@journal_bp.route('', methods=['POST'])
@jwt_required()
def add_journal():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    
    date = data.get('date', '').strip()
    mood = data.get('mood', '').strip()
    text = data.get('text', '').strip()
    
    if not date or not mood or not text:
        return jsonify({'success': False, 'message': 'Date, mood, and text are required.'}), 400

    # Auto-generate title if not present: first 4 words
    title = data.get('title', '').strip()
    if not title:
        words = text.split()
        title = " ".join(words[:4]) + "..." if len(words) > 4 else " ".join(words)

    try:
        new_entry = JournalEntry(
            user_id=int(user_id),
            date=date,
            mood=mood,
            text=text,
            title=title
        )
        db.session.add(new_entry)
        db.session.commit()
        
        # Recalculate emotional score dynamically
        update_user_emotional_score(int(user_id))
        
        return jsonify({
            'success': True,
            'message': 'Journal entry saved successfully.',
            'entry': new_entry.to_json()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500

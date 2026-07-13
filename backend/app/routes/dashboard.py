from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, Memory, JournalEntry, Profile
from datetime import datetime, date, timedelta
import os
import requests

dashboard_bp = Blueprint('dashboard', __name__)

def calculate_streak(user_id):
    entries = JournalEntry.query.filter_by(user_id=user_id).all()
    if not entries:
        return 0
    
    # Parse dates
    unique_dates = set()
    for e in entries:
        try:
            d = datetime.strptime(e.date, "%Y-%m-%d").date()
            unique_dates.add(d)
        except Exception:
            continue
            
    if not unique_dates:
        return 0
        
    sorted_dates = sorted(list(unique_dates), reverse=True)
    today = date.today()
    yesterday = today - timedelta(days=1)
    
    if sorted_dates[0] not in (today, yesterday):
        return 0
        
    streak = 1
    for i in range(len(sorted_dates) - 1):
        if sorted_dates[i] - sorted_dates[i+1] == timedelta(days=1):
            streak += 1
        else:
            break
    return streak

@dashboard_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404
        
    # Count totals
    memories_count = Memory.query.filter_by(user_id=user.id).count()
    journals_count = JournalEntry.query.filter_by(user_id=user.id).count()
    
    # Dynamic calculations
    emotional_score = user.profile.emotional_score if user.profile else 75
    
    if emotional_score >= 85:
        emotional_status = "Optimal / High Resonance"
    elif emotional_score >= 70:
        emotional_status = "Balanced"
    elif emotional_score >= 50:
        emotional_status = "Contemplative"
    else:
        emotional_status = "Reflective / Low Energy"
        
    growth_index = min(99, 70 + (memories_count + journals_count) * 2)
    streak_days = calculate_streak(user.id)
    if streak_days == 0 and journals_count > 0:
        # Fallback to simulated streak for nicer UX if they have journals but not consecutive
        streak_days = min(7, journals_count)
    elif streak_days == 0:
        streak_days = 0

    # Build Recent Activities list
    activities = []
    
    # Fetch recent memories
    recent_memories = Memory.query.filter_by(user_id=user.id).order_by(Memory.created_at.desc()).limit(3).all()
    for m in recent_memories:
        activities.append({
            'type': 'memory',
            'title': 'Memory Added',
            'description': m.title,
            'timestamp': m.created_at.isoformat()
        })
        
    # Fetch recent journals
    recent_journals = JournalEntry.query.filter_by(user_id=user.id).order_by(JournalEntry.created_at.desc()).limit(3).all()
    for j in recent_journals:
        activities.append({
            'type': 'journal',
            'title': 'Journal Entry',
            'description': j.title or (j.text[:30] + '...'),
            'timestamp': j.created_at.isoformat()
        })
        
    # Sort activities by timestamp
    activities = sorted(activities, key=lambda x: x['timestamp'], reverse=True)[:4]
    
    # Add a system activity if list is empty
    if not activities:
        activities.append({
            'type': 'system',
            'title': 'Analysis Complete',
            'description': 'Consciousness pattern updated.',
            'timestamp': datetime.utcnow().isoformat()
        })

    # AI Cognitive Insights
    insight_text = "ChroniTwin recommends writing your first journal entry to start mapping your cognitive patterns."
    dominant_type = "Balanced"
    dominant_pct = 50
    memory_recall_rate = 75
    
    recent_texts = [j.text for j in recent_journals]
    
    if recent_texts:
        # We can dynamically generate a brief insight based on recent texts
        # If Groq API key is available, we could do it, otherwise use rules
        groq_api_key = os.getenv('GROQ_API_KEY', '')
        if groq_api_key and len(groq_api_key) > 20:
            try:
                headers = {
                    "Authorization": f"Bearer {groq_api_key}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "model": "llama-3.3-70b-versatile",
                    "messages": [
                        {"role": "system", "content": "You are ChroniTwin AI. Analyze the user's recent thoughts and provide one short sentence of cognitive advice (max 20 words)."},
                        {"role": "user", "content": f"My recent reflections: {'; '.join(recent_texts[:3])}"}
                    ],
                    "temperature": 0.5,
                    "max_tokens": 50
                }
                res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=5)
                if res.status_code == 200:
                    insight_text = res.json()['choices'][0]['message']['content'].strip()
            except Exception:
                pass
        
        # Rule-based fallback if API request fails
        if insight_text.startswith("ChroniTwin recommends"):
            insight_text = "You're showing consistent self-reflection. Consider exploring creative pursuits today."
            
        # Mock analytics based on user counts
        dominant_type = "Analytical" if len(recent_texts) % 2 == 0 else "Reflective"
        dominant_pct = min(90, 40 + len(recent_texts) * 5)
        memory_recall_rate = min(98, 80 + memories_count * 2)

    return jsonify({
        'success': True,
        'userName': user.username,
        'createdAt': user.created_at.isoformat(),
        'emotionalScore': emotional_score,
        'emotionalStatus': emotional_status,
        'memoriesCount': memories_count,
        'journalsCount': journals_count,
        'growthIndex': f"{growth_index}%",
        'streakDays': streak_days,
        'activities': activities,
        'insights': {
            'text': insight_text,
            'dominantType': dominant_type,
            'dominantPct': f"{dominant_pct}%",
            'memoryRecallRate': f"{memory_recall_rate}%"
        }
    }), 200

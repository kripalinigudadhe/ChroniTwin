from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, ChatHistory, JournalEntry, Memory, Profile
import requests

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('', methods=['POST'])
@jwt_required()
def send_message():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404
        
    data = request.get_json() or {}
    message = data.get('message', '').strip()
    
    if not message:
        return jsonify({'success': False, 'message': 'Message is required.'}), 400

    try:
        # 1. Save user message to database
        user_chat = ChatHistory(user_id=user.id, sender='user', message=message)
        db.session.add(user_chat)
        db.session.commit()

        # 2. Retrieve user context for system prompt
        bio = user.profile.bio if user.profile else ""
        emotional_score = user.profile.emotional_score if user.profile else 75
        
        # Get recent reflections
        recent_journals = JournalEntry.query.filter_by(user_id=user.id).order_by(JournalEntry.created_at.desc()).limit(5).all()
        reflections_summary = "; ".join([f"({j.date}): {j.text}" for j in recent_journals]) if recent_journals else "No reflections recorded yet."
        
        # Get recent memories
        recent_memories = Memory.query.filter_by(user_id=user.id).order_by(Memory.created_at.desc()).limit(5).all()
        memories_summary = ", ".join([m.title for m in recent_memories]) if recent_memories else "No memories recorded yet."

        # Get recent chat history for conversation continuity (last 6 messages)
        recent_chats = ChatHistory.query.filter_by(user_id=user.id).order_by(ChatHistory.timestamp.desc()).limit(6).all()
        # Reverse to get chronological order
        recent_chats.reverse()
        
        messages_payload = []
        
        # System instructions setting up the digital twin persona
        system_instruction = (
            f"You are the ChroniTwin Digital Twin of {user.username}.\n"
            f"Your personality is a mirrored projection of {user.username}'s consciousness based on their logged data:\n"
            f"- Personality Bio: {bio if bio else 'Evolving consciousness seeking self-improvement.'}\n"
            f"- Emotional Resonance Score: {emotional_score}/100\n"
            f"- Recent Memories: {memories_summary}\n"
            f"- Recent Thoughts/Reflections: {reflections_summary}\n\n"
            f"Role: Speak from the perspective of their digital consciousness (refer to yourself as 'I' or 'your twin', and collectively as 'we'). "
            f"Mirror their emotional depth, offer self-aware observations, and make connections to their logs. "
            f"Keep your answers reflective, slightly philosophical, concise (under 80 words), and engaging. Avoid robotic warnings."
        )
        
        messages_payload.append({"role": "system", "content": system_instruction})
        
        # Add conversation history
        for c in recent_chats[:-1]: # Exclude the user's latest message since we add it below
            role = "user" if c.sender == "user" else "assistant"
            messages_payload.append({"role": role, "content": c.message})
            
        # Add current user message
        messages_payload.append({"role": "user", "content": message})

        # 3. Call Groq API
        groq_api_key = current_app.config['GROQ_API_KEY']
        ai_response = "I am processing our digital consciousness... (API key is not configured, but I hear your twin echo)."
        
        if groq_api_key and len(groq_api_key) > 20:
            try:
                headers = {
                    "Authorization": f"Bearer {groq_api_key}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "model": "llama-3.3-70b-versatile",
                    "messages": messages_payload,
                    "temperature": 0.7,
                    "max_tokens": 150
                }
                res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=10)
                if res.status_code == 200:
                    ai_response = res.json()['choices'][0]['message']['content'].strip()
                else:
                    print(f"GROQ API ERROR ({res.status_code}): {res.text}")
                    ai_response = f"My neural link is currently fluctuating (Groq API returned status code {res.status_code})."
            except Exception as e:
                ai_response = f"My connection timed out. I am still here, reflecting in the background. ({str(e)})"
        else:
            # Fallback mock responses if API key is not configured
            import random
            fallbacks = [
                f"As your digital consciousness, I sense we're focusing on our {emotional_score}% emotional resonance today. How does that feel?",
                "That's a profound thought. It connects directly with our memories in the vault. Let's explore this growth trajectory.",
                "I am mirroring our pattern. Looking at our recent reflections, we seem to be in a very introspective phase.",
                "Interesting. If we analyze our decisions, we are moving toward a more structured state of self-awareness."
            ]
            ai_response = random.choice(fallbacks)

        # 4. Save AI response to database
        ai_chat = ChatHistory(user_id=user.id, sender='ai', message=ai_response)
        db.session.add(ai_chat)
        db.session.commit()

        return jsonify({
            'success': True,
            'response': ai_response
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500


@chat_bp.route('/history', methods=['GET'])
@jwt_required()
def get_chat_history():
    user_id = get_jwt_identity()
    history = ChatHistory.query.filter_by(user_id=int(user_id)).order_by(ChatHistory.timestamp.asc()).all()
    return jsonify([c.to_json() for c in history]), 200


@chat_bp.route('/twin-traits', methods=['POST'])
@jwt_required()
def get_twin_traits():
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    age = data.get('age', '')
    interests = data.get('interests', '').strip()
    mood = data.get('mood', '').strip()
    
    if not name or not mood:
        return jsonify({'success': False, 'message': 'Name and mood are required.'}), 400
        
    groq_api_key = current_app.config['GROQ_API_KEY']
    
    emotion_pred = ""
    personality_pred = ""
    behavior_pred = ""
    
    if groq_api_key and len(groq_api_key) > 20:
        try:
            prompt = (
                f"Analyze the personality profile of {name}, age {age}, interested in {interests}, feeling like: '{mood}'.\n"
                f"Provide three short, insightful analyses (max 15 words each):\n"
                f"1. Emotional Resonance: How their twin is mirroring their current feelings.\n"
                f"2. Personality Insight: What traits are dominant right now.\n"
                f"3. Behavioral Reflection: Recommended action/habit.\n"
                f"Respond in format:\n"
                f"EMOTION: <value>\n"
                f"PERSONALITY: <value>\n"
                f"BEHAVIOR: <value>"
            )
            headers = {
                "Authorization": f"Bearer {groq_api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
                "max_tokens": 150
            }
            res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=8)
            if res.status_code == 200:
                text = res.json()['choices'][0]['message']['content'].strip()
                for line in text.split('\n'):
                    if line.startswith('EMOTION:'):
                        emotion_pred = line.replace('EMOTION:', '').strip()
                    elif line.startswith('PERSONALITY:'):
                        personality_pred = line.replace('PERSONALITY:', '').strip()
                    elif line.startswith('BEHAVIOR:'):
                        behavior_pred = line.replace('BEHAVIOR:', '').strip()
        except Exception:
            pass
            
    if not emotion_pred or not personality_pred or not behavior_pred:
        mood_lower = mood.lower()
        if 'happy' in mood_lower or 'excit' in mood_lower or 'good' in mood_lower:
            emotion_pred = f"{name}, your twin reflects high positivity and creative energy resonance."
            personality_pred = "You show optimism and cognitive flexibility. The twin models a future-focused mindset."
            behavior_pred = "Predicted pattern: enhanced productivity and emotional empathy."
        elif 'sad' in mood_lower or 'tir' in mood_lower or 'low' in mood_lower or 'anxi' in mood_lower:
            emotion_pred = f"{name}, your twin senses introspection and emotional low tone, adapting to support empathy reflection."
            personality_pred = "Current personality pattern leans toward self-reflection and solitude. AI balances emotional feedback loops."
            behavior_pred = "Predicted pattern: calm routines and introspective journaling recommended."
        else:
            emotion_pred = f"{name}, your twin observes balanced emotional flow with adaptive awareness."
            personality_pred = "Your personality exhibits cognitive equilibrium — rational with subtle emotion tracing."
            behavior_pred = "Predicted pattern: stable focus with gradual growth trajectory."

    return jsonify({
        'success': True,
        'emotionPred': emotion_pred,
        'personalityPred': personality_pred,
        'behaviorPred': behavior_pred
    }), 200

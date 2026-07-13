from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from app.models import db, User, Profile, Setting, PasswordReset
from datetime import datetime, timedelta
import random

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')

    if not username or not email or not password:
        return jsonify({'success': False, 'message': 'Username, email, and password are required.'}), 400

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({'success': False, 'message': 'Email already registered.'}), 400

    try:
        # Create User
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.flush() # gets user.id

        # Create default Profile
        profile = Profile(user_id=user.id, bio='', avatar='🧠', emotional_score=75)
        db.session.add(profile)

        # Create default Settings
        setting = Setting(user_id=user.id, ai_insights=True, memory_reminders=True, system_updates=True)
        db.session.add(setting)

        db.session.commit()

        # Generate JWT token
        token = create_access_token(identity=str(user.id))
        
        return jsonify({
            'success': True,
            'message': 'Registration successful.',
            'access_token': token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'createdAt': user.created_at.isoformat(),
                'profile': profile.to_json()
            }
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Server error during registration: {str(e)}'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email', '').strip()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'success': False, 'message': 'Email and password are required.'}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({'success': False, 'message': 'Invalid email or password.'}), 401

    token = create_access_token(identity=str(user.id))
    
    # Ensure user has a profile and settings
    if not user.profile:
        user.profile = Profile(user_id=user.id, bio='', avatar='🧠', emotional_score=75)
        db.session.add(user.profile)
    if not user.settings:
        user.settings = Setting(user_id=user.id, ai_insights=True, memory_reminders=True, system_updates=True)
        db.session.add(user.settings)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Login successful.',
        'access_token': token,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'createdAt': user.created_at.isoformat(),
            'profile': user.profile.to_json()
        }
    }), 200


@auth_bp.route('/logout', methods=['POST'])
def logout():
    # Since JWT is stateless, logout is handled client-side by deleting the token.
    return jsonify({'success': True, 'message': 'Logged out successfully.'}), 200


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json() or {}
    email = data.get('email', '').strip()

    if not email:
        return jsonify({'success': False, 'message': 'Email is required.'}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'success': False, 'message': 'User with this email does not exist.'}), 404

    # Generate 6-digit OTP
    otp = f"{random.randint(100000, 999999)}"
    expires_at = datetime.utcnow() + timedelta(minutes=15)

    # Save to database
    reset_entry = PasswordReset(email=email, otp=otp, expires_at=expires_at)
    db.session.add(reset_entry)
    db.session.commit()

    # Log to server console so the developer can see the OTP without actual email server
    print(f"\n======================================")
    print(f"PASSWORD RESET OTP FOR {email}: {otp}")
    print(f"======================================\n")

    return jsonify({
        'success': True,
        'message': 'OTP sent successfully to your email (simulated). Check server console output.',
        'otp': otp  # Send back in JSON in development so client can prefill or read easily
    }), 200


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json() or {}
    email = data.get('email', '').strip()
    otp = data.get('otp', '').strip()
    new_password = data.get('password', '')

    if not email or not otp or not new_password:
        return jsonify({'success': False, 'message': 'Email, OTP, and new password are required.'}), 400

    # Retrieve valid OTP record
    reset_record = PasswordReset.query.filter_by(email=email, otp=otp).order_by(PasswordReset.created_at.desc()).first()
    
    if not reset_record:
        return jsonify({'success': False, 'message': 'Invalid OTP.'}), 400

    if reset_record.expires_at < datetime.utcnow():
        db.session.delete(reset_record)
        db.session.commit()
        return jsonify({'success': False, 'message': 'OTP has expired.'}), 400

    # Reset password
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404

    user.set_password(new_password)
    
    # Delete all OTP records for this email
    PasswordReset.query.filter_by(email=email).delete()
    db.session.commit()

    return jsonify({'success': True, 'message': 'Password reset successful.'}), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return jsonify({'success': False, 'message': 'User not found.'}), 404
        
    return jsonify({
        'success': True,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'createdAt': user.created_at.isoformat(),
            'profile': user.profile.to_json() if user.profile else None
        }
    }), 200

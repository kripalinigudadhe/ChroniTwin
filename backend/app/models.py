from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import bcrypt

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    profile = db.relationship('Profile', backref='user', uselist=False, cascade="all, delete-orphan")
    memories = db.relationship('Memory', backref='user', lazy='dynamic', cascade="all, delete-orphan")
    journals = db.relationship('JournalEntry', backref='user', lazy='dynamic', cascade="all, delete-orphan")
    chats = db.relationship('ChatHistory', backref='user', lazy='dynamic', cascade="all, delete-orphan")
    goals = db.relationship('Goal', backref='user', lazy='dynamic', cascade="all, delete-orphan")
    settings = db.relationship('Setting', backref='user', uselist=False, cascade="all, delete-orphan")

    def set_password(self, password):
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        self.password_hash = hashed.decode('utf-8')

    def check_password(self, password):
        try:
            return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
        except Exception:
            return False

    def to_json(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'profile': self.profile.to_json() if self.profile else None
        }


class Profile(db.Model):
    __tablename__ = 'profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    bio = db.Column(db.Text, nullable=True, default='')
    avatar = db.Column(db.Text, nullable=True, default='🧠') # can store emoji or URL or base64
    emotional_score = db.Column(db.Integer, default=75)
    member_since = db.Column(db.DateTime, default=datetime.utcnow)

    def to_json(self):
        return {
            'bio': self.bio,
            'avatar': self.avatar,
            'emotionalScore': self.emotional_score,
            'memberSince': self.member_since.isoformat() if self.member_since else None
        }


class Memory(db.Model):
    __tablename__ = 'memories'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    date = db.Column(db.String(50), nullable=False) # Store date as string to match input format (e.g. YYYY-MM-DD)
    type = db.Column(db.String(50), nullable=True) # e.g. Image, Video, Text
    description = db.Column(db.Text, nullable=True)
    tags = db.Column(db.String(255), nullable=True) # e.g. "family, celebration"
    file_base64 = db.Column(db.Text(4294967295), nullable=True) # stores base64 uploaded files
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_json(self):
        return {
            'id': self.id,
            'title': self.title,
            'date': self.date,
            'type': self.type,
            'description': self.description,
            'tags': self.tags,
            'fileBase64': self.file_base64
        }


class JournalEntry(db.Model):
    __tablename__ = 'journal_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    date = db.Column(db.String(50), nullable=False) # e.g. YYYY-MM-DD
    mood = db.Column(db.String(50), nullable=False) # e.g. 🧠, 😊, 😢, 😡, etc.
    text = db.Column(db.Text, nullable=False)
    title = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_json(self):
        return {
            'id': self.id,
            'date': self.date,
            'mood': self.mood,
            'text': self.text,
            'title': self.title or (self.text[:20] + '...' if len(self.text) > 20 else self.text)
        }


class ChatHistory(db.Model):
    __tablename__ = 'chat_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    sender = db.Column(db.String(20), nullable=False) # 'user' or 'ai'
    message = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_json(self):
        return {
            'id': self.id,
            'sender': self.sender,
            'message': self.message,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }


class Goal(db.Model):
    __tablename__ = 'goals'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    target_date = db.Column(db.String(50), nullable=True)
    status = db.Column(db.String(50), default='Pending') # Pending, Completed
    progress = db.Column(db.Integer, default=0) # 0-100%
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_json(self):
        return {
            'id': self.id,
            'title': self.title,
            'targetDate': self.target_date,
            'status': self.status,
            'progress': self.progress
        }


class Setting(db.Model):
    __tablename__ = 'settings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    ai_insights = db.Column(db.Boolean, default=True)
    memory_reminders = db.Column(db.Boolean, default=True)
    system_updates = db.Column(db.Boolean, default=True)
    theme = db.Column(db.String(50), default='dark')

    def to_json(self):
        return {
            'aiInsights': self.ai_insights,
            'memoryReminders': self.memory_reminders,
            'systemUpdates': self.system_updates,
            'theme': self.theme
        }


class PasswordReset(db.Model):
    __tablename__ = 'password_resets'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), nullable=False, index=True)
    otp = db.Column(db.String(6), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

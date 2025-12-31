from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    companies = db.relationship('CompanyUser', backref='user', lazy=True)

class Company(db.Model):
    __tablename__ = 'companies'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    type = db.Column(db.String(50))
    industry = db.Column(db.String(50))
    address = db.Column(db.String(200))
    website = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    users = db.relationship('CompanyUser', backref='company', lazy=True)
    onboarding_entries = db.relationship('OnboardingEntry', backref='company', lazy=True)
    social_accounts = db.relationship('SocialAccount', backref='company', lazy=True)
    contents = db.relationship('Content', backref='company', lazy=True)

class Content(db.Model):
    __tablename__ = 'contents'
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text)
    media_url = db.Column(db.String(500))
    status = db.Column(db.String(20), default='draft') # draft, scheduled, published
    scheduled_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class SocialAccount(db.Model):
    __tablename__ = 'social_accounts'
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    platform = db.Column(db.String(50), nullable=False) # linkedin, twitter, facebook, instagram, youtube
    platform_account_id = db.Column(db.String(100))
    platform_account_name = db.Column(db.String(100))
    access_token = db.Column(db.Text, nullable=False)
    refresh_token = db.Column(db.Text)
    token_expires_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class CompanyUser(db.Model):
    __tablename__ = 'company_users'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    role = db.Column(db.String(20), default='member') # admin, member
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

class OnboardingEntry(db.Model):
    __tablename__ = 'onboarding_entries'
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    
    # Questions
    goal = db.Column(db.Text)
    audience_language = db.Column(db.Text)
    demography = db.Column(db.Text)
    trust_factor = db.Column(db.Text)
    problem_solved = db.Column(db.Text)
    target_audience = db.Column(db.Text)
    content_goal = db.Column(db.Text)
    value_proposition = db.Column(db.Text)
    success_metrics = db.Column(db.Text)
    content_topics = db.Column(db.Text)
    publish_channels = db.Column(db.Text)
    frequency = db.Column(db.Text)
    
    summary = db.Column(db.Text) # AI Generated summary
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# --- Advanced Content Creation Models for Agentic AI Orchestration ---
from sqlalchemy.dialects.postgresql import JSONB

class ContentVersion(db.Model):
    __tablename__ = 'content_versions'
    id = db.Column(db.Integer, primary_key=True)
    content_id = db.Column(db.Integer, db.ForeignKey('contents.id'), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    version_label = db.Column(db.String(64))
    script_text = db.Column(db.Text)
    meta_data = db.Column(JSONB)
    ai_generated = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # Relationships
    locale_variants = db.relationship('LocaleVariant', backref='content_version', lazy=True)

class LocaleVariant(db.Model):
    __tablename__ = 'locale_variants'
    id = db.Column(db.Integer, primary_key=True)
    version_id = db.Column(db.Integer, db.ForeignKey('content_versions.id'), nullable=False)
    locale = db.Column(db.String(16), nullable=False) # e.g. en-US, es-ES
    translated_script = db.Column(db.Text)
    translation_source = db.Column(db.String(16)) # ai/manual
    status = db.Column(db.String(20), default='draft')
    # Relationships
    audio_tracks = db.relationship('AudioTrack', backref='locale_variant', lazy=True)
    captions = db.relationship('Caption', backref='locale_variant', lazy=True)

class Asset(db.Model):
    __tablename__ = 'assets'
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    content_id = db.Column(db.Integer, db.ForeignKey('contents.id'))
    version_id = db.Column(db.Integer, db.ForeignKey('content_versions.id'))
    type = db.Column(db.String(32)) # video, image
    url = db.Column(db.String(500))
    thumbnail_url = db.Column(db.String(500))
    meta_data = db.Column(JSONB)
    uploaded_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AudioTrack(db.Model):
    __tablename__ = 'audio_tracks'
    id = db.Column(db.Integer, primary_key=True)
    variant_id = db.Column(db.Integer, db.ForeignKey('locale_variants.id'), nullable=False)
    provider = db.Column(db.String(32)) # elevenlabs
    voice = db.Column(db.String(64))
    url = db.Column(db.String(500))
    length_seconds = db.Column(db.Float)
    generate_params = db.Column(JSONB)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Caption(db.Model):
    __tablename__ = 'captions'
    id = db.Column(db.Integer, primary_key=True)
    variant_id = db.Column(db.Integer, db.ForeignKey('locale_variants.id'), nullable=False)
    format = db.Column(db.String(8)) # srt, vtt
    url = db.Column(db.String(500))
    generated_by = db.Column(db.String(16)) # ai/manual
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Schedule(db.Model):
    __tablename__ = 'schedules'
    id = db.Column(db.Integer, primary_key=True)
    content_id = db.Column(db.Integer, db.ForeignKey('contents.id'), nullable=False)
    variant_id = db.Column(db.Integer, db.ForeignKey('locale_variants.id'))
    publish_at = db.Column(db.DateTime, nullable=False)
    channels = db.Column(JSONB)
    recurrence = db.Column(db.String(32))
    status = db.Column(db.String(20), default='scheduled')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AgentSession(db.Model):
    __tablename__ = 'agent_sessions'
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    session_state = db.Column(db.String(32), default='questionnaire')
    questions = db.Column(JSONB)
    answers = db.Column(JSONB)
    logs = db.Column(JSONB)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Insight(db.Model):
    __tablename__ = 'insights'
    id = db.Column(db.Integer, primary_key=True)
    content_id = db.Column(db.Integer, db.ForeignKey('contents.id'), nullable=False)
    variant_id = db.Column(db.Integer, db.ForeignKey('locale_variants.id'))
    metrics = db.Column(JSONB)
    collected_at = db.Column(db.DateTime, default=datetime.utcnow)

"""
PeopleLaw AI — Models
SQLAlchemy database models for all tables
"""
from datetime import datetime
from extensions import db


class User(db.Model):
    __tablename__ = 'users'

    user_id    = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name  = db.Column(db.String(100), nullable=False)
    email      = db.Column(db.String(100), nullable=False, unique=True)
    password   = db.Column(db.String(255), nullable=False)
    role       = db.Column(db.Enum('citizen', 'admin'), nullable=False, default='citizen')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    queries    = db.relationship('LegalQuery', back_populates='user', lazy=True)

    def to_dict(self):
        return {
            'user_id':    self.user_id,
            'full_name':  self.full_name,
            'email':      self.email,
            'role':       self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Category(db.Model):
    __tablename__ = 'categories'

    category_id      = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name             = db.Column(db.String(100), nullable=False)
    icon             = db.Column(db.String(10))
    description      = db.Column(db.Text)
    example_problems = db.Column(db.JSON)
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'category_id':      self.category_id,
            'name':             self.name,
            'icon':             self.icon,
            'description':      self.description,
            'example_problems': self.example_problems or []
        }


class Law(db.Model):
    __tablename__ = 'laws'

    law_id              = db.Column(db.Integer, primary_key=True, autoincrement=True)
    act_name            = db.Column(db.String(200), nullable=False)
    year                = db.Column(db.Integer)
    category            = db.Column(db.String(100))
    section_number      = db.Column(db.String(50))
    section_title       = db.Column(db.String(200))
    description         = db.Column(db.Text)
    plain_english       = db.Column(db.Text)
    keywords            = db.Column(db.Text)
    complaint_authority = db.Column(db.String(200))
    helpline            = db.Column(db.String(50))
    time_limit          = db.Column(db.String(100))
    created_at          = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'law_id':              self.law_id,
            'act_name':            self.act_name,
            'year':                self.year,
            'category':            self.category,
            'section_number':      self.section_number,
            'section_title':       self.section_title,
            'description':         self.description,
            'plain_english':       self.plain_english,
            'keywords':            self.keywords,
            'complaint_authority': self.complaint_authority,
            'helpline':            self.helpline,
            'time_limit':          self.time_limit
        }


class LegalQuery(db.Model):
    __tablename__ = 'legal_queries'

    query_id    = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='SET NULL'), nullable=True)
    problem     = db.Column(db.Text, nullable=False)
    category    = db.Column(db.String(100))
    ai_response = db.Column(db.JSON)
    language    = db.Column(db.String(20), default='English')
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    user        = db.relationship('User', back_populates='queries')
    feedbacks   = db.relationship('Feedback', back_populates='query', lazy=True)

    def to_dict(self):
        return {
            'query_id':    self.query_id,
            'user_id':     self.user_id,
            'problem':     self.problem,
            'category':    self.category,
            'ai_response': self.ai_response,
            'language':    self.language,
            'created_at':  self.created_at.isoformat() if self.created_at else None
        }


class Feedback(db.Model):
    __tablename__ = 'feedback'

    feedback_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    query_id    = db.Column(db.Integer, db.ForeignKey('legal_queries.query_id', ondelete='CASCADE'), nullable=False)
    helpful     = db.Column(db.Boolean)
    rating      = db.Column(db.Integer)
    comments    = db.Column(db.Text)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    query       = db.relationship('LegalQuery', back_populates='feedbacks')

    def to_dict(self):
        return {
            'feedback_id': self.feedback_id,
            'query_id':    self.query_id,
            'helpful':     self.helpful,
            'rating':      self.rating,
            'comments':    self.comments,
            'created_at':  self.created_at.isoformat() if self.created_at else None
        }

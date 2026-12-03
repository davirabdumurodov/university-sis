from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Group(db.Model):
    __tablename__ = 'guruhlar'
    id = db.Column(db.Integer, primary_key=True)
    guruh_nomi = db.Column(db.String(50), unique=True, nullable=False)
    fakultet = db.Column(db.String(120), nullable=False)
    kurs_bosqichi = db.Column(db.Integer, nullable=False, default=1)
    students = db.relationship('Student', backref='group', lazy=True, cascade="all, delete-orphan")

class Student(db.Model):
    __tablename__ = 'talabalar'
    id = db.Column(db.Integer, primary_key=True)
    fish = db.Column(db.String(150), nullable=False)
    talaba_kodi = db.Column(db.String(30), unique=True, nullable=False)
    elektron_pochta = db.Column(db.String(120), nullable=False)
    guruh_id = db.Column(db.Integer, db.ForeignKey('guruhlar.id'), nullable=False)
    yaratilgan_sana = db.Column(db.DateTime, default=datetime.utcnow)
    grades = db.relationship('Grade', backref='student', lazy=True, cascade="all, delete-orphan")

class Grade(db.Model):
    __tablename__ = 'baholar'
    id = db.Column(db.Integer, primary_key=True)
    talaba_id = db.Column(db.Integer, db.ForeignKey('talabalar.id'), nullable=False)
    fan_nomi = db.Column(db.String(120), nullable=False)
    ball = db.Column(db.Float, nullable=False)
    kredit = db.Column(db.Integer, nullable=False, default=4)
    semestr = db.Column(db.Integer, nullable=False, default=1)

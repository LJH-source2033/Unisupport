from typing import Optional
import sqlalchemy as sa
import sqlalchemy.orm as so
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login
from datetime import datetime

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    __mapper_args__ = {
        'polymorphic_identity': 'user',
        'polymorphic_on': 'role'
    }
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    username: so.Mapped[str] = so.mapped_column(sa.String(64), index=True, unique=True)
    email: so.Mapped[str] = so.mapped_column(sa.String(120), index=True, unique=True)
    password_hash: so.Mapped[Optional[str]] = so.mapped_column(sa.String(256))
    role: so.Mapped[str] = so.mapped_column(sa.String(50))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# inheritance of User
class Manager(User):
    __mapper_args__ = {'polymorphic_identity': 'manager'}

    department: so.Mapped[Optional[str]] = so.mapped_column(sa.String(100), nullable=True)
    phone: so.Mapped[Optional[str]] = so.mapped_column(sa.String(20), nullable=True)

    def get_info(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "department": self.level,
            "phone": self.position
        }

# inheritance of User
class Doctor(User):
    __mapper_args__ = {'polymorphic_identity': 'doctor'}
    available_dates: so.Mapped[str] = so.mapped_column(sa.String(200), nullable=True)
    location: so.Mapped[str] = so.mapped_column(sa.String(100), nullable=True)

# inheritance of User
class Student(User):
    __mapper_args__ = {'polymorphic_identity': 'student'}

    nickname: so.Mapped[Optional[str]] = so.mapped_column(sa.String(64))
    age: so.Mapped[Optional[int]] = so.mapped_column(sa.Integer)
    gender: so.Mapped[Optional[str]] = so.mapped_column(sa.String(10))
    school: so.Mapped[Optional[str]] = so.mapped_column(sa.String(100))
    major: so.Mapped[Optional[str]] = so.mapped_column(sa.String(100))
    grade: so.Mapped[Optional[str]] = so.mapped_column(sa.String(50))

    appointments: so.Mapped[list["Appointment"]] = so.relationship(
        back_populates="student",
        foreign_keys="Appointment.student_id"
    )# One-to-many relationship

    badges: so.Mapped[list["Badge"]] = so.relationship(
        back_populates="student",
        cascade="all, delete-orphan"
    )# One-to-many relationship

    def add_badge(self, badge_name: str):
        badge = Badge(name=badge_name, earned_date=datetime.utcnow(), student=self)
        db.session.add(badge)
        db.session.commit()

    def view_badges(self):
        return [{
            "name": badge.name,
            "earned_date": badge.earned_date.strftime("%Y-%m-%d")
        } for badge in self.badges]

    def interact_with_pet(self, message: str):
        from app.pet import AIPetChatbot
        pet = AIPetChatbot("Buddy", self)
        mood = pet.analyze_mood(message)
        return pet.respond(message, mood)

class Appointment(db.Model):
    __tablename__ = 'appointment'

    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    date: so.Mapped[str] = so.mapped_column(sa.String(20))
    time: so.Mapped[str] = so.mapped_column(sa.String(20))
    status: so.Mapped[str] = so.mapped_column(sa.String(20), default='pending')

    student_id: so.Mapped[int] = so.mapped_column(sa.Integer, sa.ForeignKey('users.id'))# Many-to-one relationship
    doctor_id: so.Mapped[int] = so.mapped_column(sa.Integer, sa.ForeignKey('users.id'))# Many-to-one relationship


    student: so.Mapped["Student"] = so.relationship(
        back_populates="appointments",
        foreign_keys=[student_id]
    )
    doctor: so.Mapped["Doctor"] = so.relationship(
        foreign_keys=[doctor_id]
    )


class MentalTestRecord(db.Model):
    __tablename__ = 'mental_test_records'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    test_name = db.Column(db.String(64), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    level = db.Column(db.String(32), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<MentalTestRecord {self.test_name} {self.score}>'


class Badge(db.Model):
    __tablename__ = "badges"

    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    name: so.Mapped[str] = so.mapped_column(sa.String(100))
    earned_date: so.Mapped[datetime] = so.mapped_column(sa.DateTime)
    student_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey("users.id"))

    student: so.Mapped["Student"] = so.relationship(back_populates="badges")# Many-to-one relationship


class ChatHistory(db.Model):
    __tablename__ = 'chat_history'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    sender = db.Column(db.String(10))  # 'user' or 'pet'
    message = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='chat_messages')# Many-to-one relationship

@login.user_loader
def load_user(id):
    return db.session.get(User, int(id))
from local import db 
from flask_login import UserMixin


class users(db.Model,UserMixin):
    __tablename__='users'
    id = db.Column(db.Integer, primary_key=True)
    username= db.Column("name",db.String(100),nullable=False)
    password = db.Column(db.String(200), nullable=False)
    email =db.Column("email",db.String(100),nullable=False)

    role = db.Column(db.String(20),nullable=False,default="consumer",server_default="consumer")

    phone = db.Column(db.String(20),nullable=True)
    state = db.Column(db.String(50), nullable=True)
    city = db.Column(db.String(50), nullable=True)

    worker_profile = db.relationship("WorkerProfile",back_populates="user",uselist=False,cascade="all,delete-orphan")

    def __repr__(self):
        return f'<User:{self.username}'


class WorkerProfile(db.Model):
    __tablename__ = 'worker_profiles'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'),
                        nullable=False, unique=True)   # one profile per user
    occupation = db.Column(db.String(100), nullable=False)
    charges = db.Column(db.String(50), nullable=True)         # e.g. rupees per hour/day
    is_available = db.Column(db.Boolean, nullable=False,
                             default=True, server_default=db.true())
    experience = db.Column(db.Integer, nullable=True)   # years
    bio = db.Column(db.Text, nullable=True)

    user = db.relationship("users", back_populates="worker_profile")
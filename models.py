from __main__ import db #hide when migrating 
# from flask1 import db use when migrating
from flask_login import UserMixin


class users(db.Model,UserMixin):
    __tablename__='users'
    id = db.Column(db.Integer, primary_key=True)
    username= db.Column("name",db.String(100),nullable=False)
    password= db.Column("password",db.String(100),nullable=False)
    email =db.Column("email",db.String(100),nullable=False)
    def __repr__(self):
        return f'<User:{self.username}'
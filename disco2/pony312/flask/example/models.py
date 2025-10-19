from disco2.pony312.orm import Database, Required, Optional
from flask_login import UserMixin
from datetime import datetime

db = Database()

class User(db.Entity, UserMixin):
    login = Required(str, unique=True)
    password = Required(str)
    last_login = Optional(datetime)
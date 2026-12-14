from sqlalchemy import Column, Integer, String, Boolean, Date, Text
from backend.database import Base
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    is_admin = Column(Boolean, default=False)

    def set_password(self, password):
        self.password_hash = pwd_context.hash(password)

    def check_password(self, password):
        return pwd_context.verify(password, self.password_hash)

class Exhibition(Base):
    __tablename__ = "exhibitions"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    start_date = Column(Date)
    end_date = Column(Date)
    location = Column(String)
    category = Column(String)
    source = Column(String)
    url = Column(String)
    description = Column(Text)
    address = Column(String)
    exhibitors = Column(Text)  # JSON string of exhibitor list
    lat = Column(String)
    lng = Column(String)

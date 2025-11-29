from sqlalchemy import Column, Integer, String, Boolean, BigInteger
from database import Base

class Exercises(Base):
    __tablename__ = 'exercises'

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    url = Column(String, nullable=True)
    category = Column(String, nullable=False)

class Users(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    tg_user_id = Column(BigInteger, nullable=False)
    is_need_stop = Column(Boolean, nullable=False, default=False)
    interval_in_hours = Column(Integer, nullable=False, default=1)
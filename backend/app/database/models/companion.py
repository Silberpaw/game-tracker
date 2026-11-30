from sqlalchemy import Column, String, Integer, ForeignKey, DateTime
from app.database.base import Base

class Account(Base):
    __tablename__ = 'companion_accounts'
    id = Column(String(36), primary_key=True)
    username = Column(String(80), nullable=False)
    email = Column(String(254), unique=True, nullable=False)
    password = Column(String(512), nullable=False)

class LoginSession(Base):
    __tablename__ = 'companion_sessions'
    id = Column(String(64), primary_key=True)
    user_id = Column(String(36), ForeignKey('companion_accounts.id', ondelete='CASCADE'), nullable=False, index=True)
    expires = Column(DateTime(timezone=True), nullable=False)

class EventRecord(Base):
    __tablename__ = 'companion_events'
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey('companion_accounts.id', ondelete='CASCADE'), nullable=False, index=True)
    game_account = Column(String(120), nullable=False)
    event = Column(String(40), nullable=False)
    placement = Column(Integer, nullable=False)
    aura_type = Column(String(20), nullable=False)
    edicts = Column(Integer, nullable=False)
    armor = Column(Integer, nullable=False)
    aura = Column(Integer, nullable=False)
    date = Column(String(10), nullable=False)

    event_name = Column(String(120), nullable=False, default='')

class Feedback(Base):
    __tablename__ = 'companion_feedback'
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey('companion_accounts.id', ondelete='CASCADE'), nullable=False)
    title = Column(String(120), nullable=False)
    body = Column(String(2000), nullable=False)
    date = Column(String(10), nullable=False)

class GameAccount(Base):
    __tablename__ = 'companion_game_accounts'
    user_id = Column(String(36), ForeignKey('companion_accounts.id', ondelete='CASCADE'), primary_key=True)
    name = Column(String(120), primary_key=True)

from sqlalchemy import JSON
class PersonalRecord(Base):
    __tablename__ = 'companion_personal_records'
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey('companion_accounts.id', ondelete='CASCADE'), nullable=False, index=True)
    game_account = Column(String(120), nullable=False)
    kind = Column(String(20), nullable=False)
    payload = Column(JSON, nullable=False)

from datetime import datetime, timezone, timedelta, date as CalendarDate
from uuid import uuid4
import hashlib, secrets
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from app.database.session import get_db
from app.database.models.companion import Account, LoginSession, EventRecord, Feedback, GameAccount
from app.services.companion import EVENT_REWARDS, AURAS, reward, EVENT_AURAS
import os

router = APIRouter(prefix='/api/companion')
ph = PasswordHasher()
COOKIE = 'crown_session'
def digest(token): return hashlib.sha256(token.encode()).hexdigest()
def now(): return datetime.now(timezone.utc)
class Credentials(BaseModel):
    email: str = Field(min_length=3,max_length=254)
    password: str = Field(min_length=12,max_length=128)
class Registration(Credentials):
    username: str = Field(min_length=1,max_length=80)
class EventInput(BaseModel):
    event: str
    event_name: str = Field(default="",max_length=120)
    placement: int = Field(ge=1)
    aura_type: str = 'None'
    game_account: str = Field(default='Main',min_length=1,max_length=120)
    date: CalendarDate

def current(request: Request, db: Session = Depends(get_db)):
    token=request.cookies.get(COOKIE)
    s=db.get(LoginSession,digest(token)) if token else None
    if not s or s.expires.replace(tzinfo=timezone.utc)<=now(): raise HTTPException(401,'Sign in required')
    user=db.get(Account,s.user_id)
    if not user: raise HTTPException(401,'Sign in required')
    return user

def login_cookie(db,user,response):
    token=secrets.token_urlsafe(32)
    db.add(LoginSession(id=digest(token),user_id=user.id,expires=now()+timedelta(days=7)))
    db.commit()
    response.set_cookie(COOKIE,token,httponly=True,samesite='strict',secure=os.getenv('CROWN_SECURE_COOKIE')=='1',max_age=604800,path='/api/companion')
    return {'username':user.username}
@router.post('/register')
def register(body:Registration,response:Response,db:Session=Depends(get_db)):
    email=body.email.strip().lower()
    if '@' not in email or not body.username.strip(): raise HTTPException(422,'Invalid account details')
    user=Account(id=str(uuid4()),email=email,username=body.username.strip(),password=ph.hash(body.password))
    db.add(user)
    try: db.flush()
    except IntegrityError:
        db.rollback(); raise HTTPException(409,'Account already exists')
    return login_cookie(db,user,response)
@router.post('/login')
def login(body:Credentials,response:Response,db:Session=Depends(get_db)):
    user=db.query(Account).filter_by(email=body.email.strip().lower()).first()
    try: valid=bool(user and ph.verify(user.password,body.password))
    except VerificationError: valid=False
    if not valid: raise HTTPException(401,'Invalid credentials')
    return login_cookie(db,user,response)
@router.post('/logout')
def logout(request:Request,response:Response,db:Session=Depends(get_db)):
    token=request.cookies.get(COOKIE)
    if token:
        s=db.get(LoginSession,digest(token))
        if s: db.delete(s); db.commit()
    response.delete_cookie(COOKIE,path='/api/companion'); return {'ok':True}
@router.get('/me')
def me(user:Account=Depends(current)): return {'username':user.username}
@router.get('/rewards')
def rewards(): return {k:[{'min':a,'max':b,**v} for (a,b),v in rows.items()] for k,rows in EVENT_REWARDS.items()}
def serialize(e): return {k:getattr(e,k) for k in ('id','event','event_name','placement','aura_type','game_account','date','edicts','armor','aura')}
@router.get('/events')
def events(user:Account=Depends(current),db:Session=Depends(get_db)):
    return [serialize(e) for e in db.query(EventRecord).filter_by(user_id=user.id).order_by(EventRecord.date.desc()).all()]
def apply(e,b):
    r=reward(b.event,b.placement)
    if r is None: raise HTTPException(422,'Invalid reward')
    if b.event_name and b.event_name not in EVENT_AURAS: raise HTTPException(422,'Unknown event name')
    aura_type=EVENT_AURAS.get(b.event_name,b.aura_type)
    r=dict(r)
    if aura_type=='None' and b.event_name: r['aura']=0
    if r['aura'] and aura_type not in AURAS: raise HTTPException(422,'Invalid aura type')
    for k,v in r.items(): setattr(e,k,v)
    e.event=b.event; e.event_name=b.event_name; e.placement=b.placement; e.aura_type=aura_type if r['aura'] else 'None'; e.game_account=b.game_account.strip(); e.date=b.date.isoformat()
    if not e.game_account: raise HTTPException(422,'Account name required')
@router.post('/events')
def add(b:EventInput,user:Account=Depends(current),db:Session=Depends(get_db)):
    e=EventRecord(id=str(uuid4()),user_id=user.id); apply(e,b); ensure_game(db,user,e.game_account); db.add(e); db.commit(); return serialize(e)
def owned(id,user,db):
    e=db.query(EventRecord).filter_by(id=id,user_id=user.id).first()
    if not e: raise HTTPException(404,'Event not found')
    return e
@router.put('/events/{id}')
def edit(id:str,b:EventInput,user:Account=Depends(current),db:Session=Depends(get_db)):
    e=owned(id,user,db); apply(e,b); ensure_game(db,user,e.game_account); db.commit(); return serialize(e)
@router.delete('/events/{id}')
def delete(id:str,user:Account=Depends(current),db:Session=Depends(get_db)):
    db.delete(owned(id,user,db)); db.commit(); return {'ok':True}

@router.get('/catalog')
def catalog(): return EVENT_AURAS
class GameInput(BaseModel):
    name: str = Field(min_length=1,max_length=120)
def ensure_game(db,user,name):
    if not db.get(GameAccount,(user.id,name)): db.add(GameAccount(user_id=user.id,name=name))
@router.get('/game-accounts')
def game_accounts(user:Account=Depends(current),db:Session=Depends(get_db)):
    return sorted({x.name for x in db.query(GameAccount).filter_by(user_id=user.id)} | {x.game_account for x in db.query(EventRecord).filter_by(user_id=user.id)})
@router.post('/game-accounts')
def add_game(b:GameInput,user:Account=Depends(current),db:Session=Depends(get_db)):
    name=b.name.strip()
    if not name: raise HTTPException(422,'Account name required')
    ensure_game(db,user,name); db.commit(); return {'name':name}
class FeedbackInput(BaseModel):
    title: str = Field(min_length=1,max_length=120)
    body: str = Field(min_length=1,max_length=2000)
@router.get('/feedback')
def feedback(db:Session=Depends(get_db)):
    return [{'id':f.id,'title':f.title,'body':f.body,'date':f.date,'author':u.username} for f,u in db.query(Feedback,Account).join(Account,Feedback.user_id==Account.id).order_by(Feedback.date.desc(),Feedback.id).limit(200)]
@router.post('/feedback')
def add_feedback(b:FeedbackInput,user:Account=Depends(current),db:Session=Depends(get_db)):
    if not b.title.strip() or not b.body.strip(): raise HTTPException(422,'Empty feedback')
    db.add(Feedback(id=str(uuid4()),user_id=user.id,title=b.title.strip(),body=b.body.strip(),date=now().date().isoformat())); db.commit(); return {'ok':True}

from app.database.models.companion import PersonalRecord
from typing import Literal
class PersonalInput(BaseModel):
    game_account: str = Field(min_length=1,max_length=120)
    kind: Literal['transaction','resource','offer','knight','goal']
    payload: dict

def personal_json(r): return dict(id=r.id,game_account=r.game_account,kind=r.kind,payload=r.payload)
@router.get('/personal')
def personal_list(user:Account=Depends(current),db:Session=Depends(get_db)):
    return [personal_json(r) for r in db.query(PersonalRecord).filter_by(user_id=user.id)]
def personal_apply(r,b,db,user):
    import json
    if len(json.dumps(b.payload))>16000: raise HTTPException(422,'Record too large')
    if not b.game_account.strip(): raise HTTPException(422,'Account required')
    r.game_account=b.game_account.strip(); r.kind=b.kind; r.payload=b.payload
    ensure_game(db,user,r.game_account)
@router.post('/personal')
def personal_add(b:PersonalInput,user:Account=Depends(current),db:Session=Depends(get_db)):
    r=PersonalRecord(id=str(uuid4()),user_id=user.id); personal_apply(r,b,db,user); db.add(r); db.commit(); return personal_json(r)
@router.put('/personal/{id}')
def personal_edit(id:str,b:PersonalInput,user:Account=Depends(current),db:Session=Depends(get_db)):
    r=db.query(PersonalRecord).filter_by(id=id,user_id=user.id).first()
    if not r: raise HTTPException(404,'Record not found')
    personal_apply(r,b,db,user); db.commit(); return personal_json(r)
@router.delete('/personal/{id}')
def personal_delete(id:str,user:Account=Depends(current),db:Session=Depends(get_db)):
    r=db.query(PersonalRecord).filter_by(id=id,user_id=user.id).first()
    if not r: raise HTTPException(404,'Record not found')
    db.delete(r); db.commit(); return {'ok':True}

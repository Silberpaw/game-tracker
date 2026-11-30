from dataclasses import asdict
from datetime import datetime
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.repositories.postgres import *
from app.services.ranking_service import RankingService
from app.services.comparison_service import ComparisonService
from app.services.player_statistics_service import PlayerStatisticsService
from app.services.knight_statistics_service import KnightStatisticsService
from app.services.calculator_service import CalculatorService
from app.schemas.inputs import CalculatorInput

router = APIRouter(prefix='/api')

class Repositories:
    def __init__(self, db: Session = Depends(get_db)):
        self.servers = PostgresServerRepository(db)
        self.alliances = PostgresAllianceRepository(db)
        self.players = PostgresPlayerRepository(db)
        self.knights = PostgresKnightRepository(db)
        self.ownership = PostgresPlayerKnightRepository(db)
        self.ps = PostgresPlayerSnapshotRepository(db)
        self.ks = PostgresKnightSnapshotRepository(db)


def require(value):
    if value is None:
        raise HTTPException(404, 'Not found')
    return value


def growth_dict(value):
    return None if value is None else {**asdict(value), 'absolute': value.absolute,
        'percent': value.percent, 'days': value.days, 'per_day': value.per_day}


def player_label(r, player):
    server = r.servers.get_by_id(player.server_id)
    alliance = r.alliances.get_by_id(player.alliance_id) if player.alliance_id else None
    return {**asdict(player), 'server': server.name if server else None,
            'alliance': alliance.tag if alliance else None}


def knight_label(r, owned):
    knight = require(r.knights.get_by_id(owned.knight_id))
    player = require(r.players.get_by_id(owned.player_id))
    return {**asdict(owned), 'name': knight.name, 'player': player.name,
            'server': player_label(r, player)['server']}

def player_summary(r, player):
    latest = r.ps.get_latest(player.player_id)
    return {**player_label(r, player), 'value': latest.state_power if latest else None,
            'vip_level': latest.vip_level if latest else None,
            'recorded_at': latest.recorded_at if latest else None}

@router.get('/servers')
def servers(r: Repositories = Depends()):
    return [{**asdict(s), 'name': s.name} for s in r.servers.get_all()]

@router.get('/alliances')
def alliances(r: Repositories = Depends()):
    return r.alliances.get_all()

@router.get('/players')
def players(q: str = '', r: Repositories = Depends()):
    items = r.players.search_by_name(q) if q.strip() else r.players.get_all()
    return [player_summary(r, p) for p in items]

@router.get('/knights')
def knights(r: Repositories = Depends()):
    return r.knights.get_all()

@router.get('/player-knights')
def player_knights(r: Repositories = Depends()):
    return [{**knight_label(r, o), **knight_summary(r, o)} for o in r.ownership.get_all()]

@router.get('/players/{player_id}')
def player_profile(player_id: UUID, r: Repositories = Depends()):
    player = require(r.players.get_by_id(player_id))
    stats = PlayerStatisticsService(r.ps)
    return {'player': player_label(r, player), 'history': stats.history(player_id),
            'latest': stats.latest(player_id), 'growth': growth_dict(stats.growth(player_id)),
            'knights': [knight_label(r, o) for o in r.ownership.find_by_player(player_id)]}

@router.get('/player-knights/{owned_id}')
def knight_profile(owned_id: UUID, r: Repositories = Depends()):
    owned = require(r.ownership.get_by_id(owned_id))
    stats = KnightStatisticsService(r.ks)
    return {'knight': knight_label(r, owned), 'history': stats.history(owned_id),
            'latest': stats.latest(owned_id), 'growth': {m: growth_dict(stats.growth(owned_id,m)) for m in stats.METRICS},
            'attributes_per_talent': stats.attributes_per_talent(owned_id)}

@router.get('/rankings/players')
def player_ranking(server_id: UUID | None = None, r: Repositories = Depends()):
    service = RankingService(r.players,r.ps,r.ownership,r.ks)
    return [{**asdict(e), **player_label(r, require(r.players.get_by_id(e.entity_id))),
             'recorded_at': r.ps.get_latest(e.entity_id).recorded_at} for e in service.player_ranking(server_id)]

@router.get('/rankings/knights')
def knight_ranking(metric: str = 'total_attributes', knight_id: UUID | None = None,
                   server_id: UUID | None = None, r: Repositories = Depends()):
    service = RankingService(r.players,r.ps,r.ownership,r.ks)
    try:
        entries = service.knight_ranking(metric,knight_id,server_id)
    except ValueError as e:
        raise HTTPException(422,str(e)) from e
    return [{**asdict(e), **knight_label(r,require(r.ownership.get_by_id(e.entity_id))),
             'recorded_at': r.ks.get_latest(e.entity_id).recorded_at} for e in entries]

@router.get('/compare/players')
def compare_players(ids: list[UUID] = Query(max_length=20), r: Repositories = Depends()):
    return [{**asdict(e), **player_label(r,require(r.players.get_by_id(e.entity_id)))}
            for e in ComparisonService(r.ps,r.ks).compare_players(ids)]

@router.get('/compare/knights')
def compare_knights(ids: list[UUID] = Query(max_length=20), metric: str = 'attributes_per_talent', r: Repositories = Depends()):
    try:
        entries = ComparisonService(r.ps,r.ks).compare_knights(ids,metric)
    except ValueError as e:
        raise HTTPException(422,str(e)) from e
    return [{**asdict(e), **knight_label(r,require(r.ownership.get_by_id(e.entity_id)))} for e in entries]

@router.post('/calculators')
def calculate(data: CalculatorInput):
    c = CalculatorService()
    return {'knight_power': c.knight_power(data.strength_talents,data.level,data.book_bonus),
            'talent_bonus': c.talent_bonus(data.talent_stars,data.level),
            'ballroom': c.lover_power(data.charm), 'greetings': c.lover_power(data.charm,False)}


def knight_summary(r, owned):
    latest = r.ks.get_latest(owned.player_knight_id)
    return {'value': latest.total_attributes if latest else None,
            'knight_power': latest.knight_power if latest else None,
            'recorded_at': latest.recorded_at if latest else None,
            'total_talents': latest.total_talents if latest else None,
            'total_attributes': latest.total_attributes if latest else None,
            'tier': latest.tier if latest else None}

# Local-only management: disabled unless explicitly enabled in the server process.
import os
from fastapi import Request
from pydantic import BaseModel, Field
from app.services.player_service import PlayerService
from app.services.knight_service import KnightService
from app.services.data_import_service import DataImportService
from app.schemas.inputs import PlayerObservation, KnightObservation
from sqlalchemy.exc import IntegrityError


def local_management(request: Request):
    if os.environ.get('CROWN_LOCAL_MANAGEMENT') != '1':
        raise HTTPException(403, 'Local management is disabled')
    if request.headers.get('content-type','').split(';')[0] not in ('application/json','application/octet-stream'):
        raise HTTPException(415,'Unsupported content type')
    origin = request.headers.get('origin')
    if origin and origin not in ('http://localhost:4200','http://127.0.0.1:4200','http://localhost:8000','http://127.0.0.1:8000'):
        raise HTTPException(403,'Origin not allowed')

class PlayerEdit(BaseModel):
    name: str = Field(min_length=1,max_length=150)
    server_id: UUID
    alliance_id: UUID | None = None
    player_id: UUID | None = None

class KnightEdit(BaseModel):
    name: str = Field(min_length=1,max_length=150)
    player_id: UUID

class ImportBatch(BaseModel):
    kind: str
    rows: list[dict] = Field(max_length=5000)
    commit: bool = False

@router.post('/management/player', dependencies=[Depends(local_management)])
def manage_player(data: PlayerEdit, db: Session = Depends(get_db)):
    r = Repositories(db)
    service = PlayerService(r.players,r.servers,r.alliances)
    try:
        if data.player_id:
            service.transfer_player(data.player_id,data.server_id)
            service.rename_player(data.player_id,data.name)
            player = service.join_alliance(data.player_id,data.alliance_id) if data.alliance_id else service.leave_alliance(data.player_id)
        else:
            player = service.create_player(data.server_id,data.name,data.alliance_id)
        db.commit()
        return player
    except (ValueError,LookupError,IntegrityError) as e:
        db.rollback()
        raise HTTPException(422,'Invalid player or conflicting data') from e

@router.post('/management/knight', dependencies=[Depends(local_management)])
def manage_knight(data: KnightEdit, db: Session = Depends(get_db)):
    r = Repositories(db)
    service = KnightService(r.knights,r.players,r.ownership)
    try:
        knight = r.knights.find_by_name(data.name) or service.create_knight(data.name)
        owned = service.assign_knight(data.player_id,knight.knight_id)
        db.commit()
        return owned
    except (ValueError,LookupError,IntegrityError) as e:
        db.rollback()
        raise HTTPException(422,'Invalid knight or player') from e

@router.post('/management/import', dependencies=[Depends(local_management)])
def manage_import(data: ImportBatch, db: Session = Depends(get_db)):
    from import_table import parse_row
    if data.kind not in ('players','knights'):
        raise HTTPException(422,'Invalid import kind')
    r = Repositories(db)
    service = DataImportService(r.players,r.ownership,r.ps,r.ks)
    errors = []
    count = 0
    for index,row in enumerate(data.rows,2):
        try:
            with db.begin_nested():
                observation = parse_row(row,data.kind)
                (service.record_player if data.kind == 'players' else service.record_knight)(observation)
            count += 1
        except (ValueError,TypeError,KeyError,LookupError,IntegrityError) as e:
            errors.append({'row':index,'error':str(e) if not isinstance(e,IntegrityError) else 'Database constraint violation'})
    if data.commit and not errors:
        db.commit()
    else:
        db.rollback()
    return {'valid':count,'errors':errors,'committed':data.commit and not errors}

from fastapi import Request
from pathlib import Path
from tempfile import TemporaryDirectory

@router.post('/management/upload', dependencies=[Depends(local_management)])
async def upload_table(request: Request, filename: str, kind: str, commit: bool = False, db: Session = Depends(get_db)):
    from import_table import read_rows
    suffix = Path(filename).suffix.lower()
    if suffix not in ('.csv','.xlsx'):
        raise HTTPException(422,'Use CSV or XLSX')
    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body)>5_000_000:
            raise HTTPException(413,'Maximum file size is 5 MB')
    try:
        with TemporaryDirectory() as folder:
            path = Path(folder)/('upload'+suffix)
            path.write_bytes(body)
            rows=[]
            for row in read_rows(path):
                if any(v is not None and v != '' for v in row.values()):
                    rows.append(row)
                if len(rows)>5000:
                    raise ValueError('Maximum 5000 rows')
        return manage_import(ImportBatch(kind=kind,rows=rows,commit=commit),db)
    except (ValueError,TypeError,KeyError, OSError) as e:
        raise HTTPException(422,str(e)) from e

@router.post('/management/screenshot', dependencies=[Depends(local_management)])
async def screenshot_preview(request: Request):
    from app.services.screenshot_ocr import recognize
    from starlette.concurrency import run_in_threadpool
    body=bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body)>8_000_000:
            raise HTTPException(413,'Maximum screenshot size is 8 MB')
    try:
        return await run_in_threadpool(recognize,bytes(body))
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(503,str(exc)) from exc

class ScreenshotConfirmation(BaseModel):
    kind: str
    server: str = Field(max_length=30)
    player: str = Field(max_length=150)
    knight: str = Field(default='', max_length=150)
    recorded_at: str
    fields: dict[str, str]

@router.post('/management/screenshot/confirm', dependencies=[Depends(local_management)])
def confirm_screenshot(data: ScreenshotConfirmation, db: Session = Depends(get_db)):
    from app.services.screenshot_import import confirm
    try:
        result = confirm(Repositories(db), data)
        db.commit()
        return result
    except (ValueError, LookupError, IntegrityError) as exc:
        db.rollback()
        raise HTTPException(422, str(exc) if not isinstance(exc, IntegrityError) else 'Conflicting database record') from exc

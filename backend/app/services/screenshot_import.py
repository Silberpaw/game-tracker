"""Resolve confirmed identities and record a snapshot in the caller's transaction."""
import re
from datetime import datetime, timezone
from uuid import uuid4
from app.domain.server import Server
from app.services.player_service import PlayerService
from app.services.knight_service import KnightService
from app.services.data_import_service import DataImportService
from import_table import parse_row


def unique(items, label):
    if len(items) > 1:
        raise ValueError(f'Ambiguous {label}; resolve duplicate records before importing')
    return items[0] if items else None


def confirm(r, data):
    match = re.fullmatch(r'(MS|S)-([1-9][0-9]{0,8})', data.server.strip().upper())
    player_name, knight_name = data.player.strip(), data.knight.strip()
    if not match or not player_name or data.kind not in ('players', 'knights') or (data.kind == 'knights' and not knight_name):
        raise ValueError('Confirm valid server, player and knight names')
    allowed = {'state_power'} if data.kind == 'players' else {'total_attributes','knight_power','total_talents','level','strength_attributes','intellect_attributes','leadership_attributes','charisma_attributes'}
    if not data.fields or not set(data.fields) <= allowed:
        raise ValueError('Enter valid observation fields')
    for k,v in data.fields.items():
        if not re.fullmatch(r'[0-9]{1,19}',v) or int(v) > (2147483647 if k in ('level','total_talents') else 9223372036854775807):
            raise ValueError(f'Invalid integer: {k}')
    date = datetime.fromisoformat(data.recorded_at.replace('Z','+00:00'))
    if date.utcoffset() is None:
        raise ValueError('Timezone required')
    server = unique([s for s in r.servers.get_all() if s.name.upper() == data.server.strip().upper()], 'server')
    if server is None:
        server = Server(uuid4(), int(match[2]), match[1], 'Unknown')
        r.servers.save(server)
    player = unique([p for p in r.players.find_by_server(server.server_id) if p.name.casefold() == player_name.casefold()], 'player')
    if player is None:
        player = PlayerService(r.players,r.servers,r.alliances).create_player(server.server_id,player_name)
    row = {**data.fields,'recorded_at':date.astimezone(timezone.utc).isoformat()}
    if data.kind == 'knights':
        service = KnightService(r.knights,r.players,r.ownership)
        knight = r.knights.find_by_name(knight_name) or service.create_knight(knight_name)
        owned = service.assign_knight(player.player_id,knight.knight_id)
        row['player_knight_id'] = owned.player_knight_id
        repo = r.ks
    else:
        row['player_id'] = player.player_id
        repo = r.ps
    observation = parse_row(row,data.kind)
    existing = repo.get_by_id(observation.snapshot_id)
    if existing:
        if any(getattr(existing,k) != getattr(observation,k) for k in data.fields):
            raise ValueError('Conflicting observation at this date')
        return {'duplicate':True}
    importer = DataImportService(r.players,r.ownership,r.ps,r.ks)
    (importer.record_knight if data.kind == 'knights' else importer.record_player)(observation)
    return {'duplicate':False,'player_id':player.player_id}

"""Opt-in local screenshot examples. No OCR or live collection."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid5, NAMESPACE_URL

ROWS = '''1|S-111|vVv|Little Sunshine|34.105
2|MS-326|MDR|santy|33.233
3|MS-233|ROK|Odin|22.063
4|MS-82|BBg|Jayden|21.17
5|MS-80|ETA|Noobey|20.295
6|MS-92|HAR|Tarpan|20.137
7|MS-6|Phx|Akpa|20.121
8|MS-226|OHA|Showtime|20.035
9|MS-215|WHY|Santa Bay|19.91
10|MS-233|ROK|Valkyrie|19.12
11|MS-42|INV|SUS|18.79
12|MS-81|MIG|PhoenixR|18.613
13|MS-120|GON|Elessar|18.447
14|MS-208|CAT|NORTHPAWLDANCER|18.063
15|MS-249|NBS|Sir_Henry|17.501
16|MS-326||Sealside|17.377
17|MS-54|RDs|Liv|17.005
18|MS-336||Don Lorenzo|16.945
20|MS-152|MEW|Donna Nalá|16.268
21|MS-322|WOW|Megmas|16.22
23|MS-148|BAD|Squall|15.735
24|MS-91|SET|Devilona|15.575
25|MS-120|GON|Pink Rabbit*|15.34
26|MS-5|LoS|Eszter|15.327
29|MS-36|ELF|Gucio|15.027
32|MS-355|DEF|Solasido|14.646'''
KNIGHTS = [('Little Sunshine','Queen Elizabeth','4.8328'),('Tarpan','Vlad Dracula','4.0404'),('Odin','Queen Elizabeth','4.0178'),('Liv','Queen Elizabeth','3.5141'),('SUS','Queen Christina','3.4436')]
REGION = 'Screenshot examples'

def uid(*parts):
    return uuid5(NAMESPACE_URL, 'crownmetrics:screenshot-examples:' + ':'.join(map(str, parts)))

def billions(value):
    return int(Decimal(value) * 10**9)

def rows():
    for line in ROWS.splitlines():
        rank, server, tag, name, power = line.split('|')
        yield int(rank), server, tag, name, billions(power)

def seed(db):
    from app.domain.server import Server
    from app.domain.alliance import Alliance
    from app.domain.player import Player
    from app.domain.knight import Knight
    from app.domain.player_knight import PlayerKnight
    from app.domain.player_snapshot import PlayerSnapshot
    from app.domain.knight_snapshot import KnightSnapshot
    from app.repositories.postgres import (PostgresServerRepository, PostgresAllianceRepository, PostgresPlayerRepository, PostgresKnightRepository, PostgresPlayerKnightRepository, PostgresPlayerSnapshotRepository, PostgresKnightSnapshotRepository)
    sr, ar, pr, kr, own, ps, ks = [cls(db) for cls in (PostgresServerRepository, PostgresAllianceRepository, PostgresPlayerRepository, PostgresKnightRepository, PostgresPlayerKnightRepository, PostgresPlayerSnapshotRepository, PostgresKnightSnapshotRepository)]
    # Fixed illustrative import timestamp, not verified screenshot capture time.
    at = datetime(2026,11,29,tzinfo=timezone.utc)
    players = {}
    for rank, server, tag, name, power in rows():
        prefix, number = server.rsplit('-',1)
        s = sr.find_by_name(server, REGION) or Server(uid('server',server),int(number),prefix,REGION)
        if s.server_id != uid('server',server):
            raise ValueError('Example region already contains unrelated server')
        sr.save(s)
        a = None
        if tag:
            a = ar.find_by_tag(s.server_id,tag) or Alliance(uid('alliance',server,tag),s.server_id, {'vVv':'Vampires','OHA':'Ohana'}.get(tag,tag),tag)
            ar.save(a)
        p = Player(uid('player',server,name),s.server_id,name,a.alliance_id if a else None)
        pr.save(p)
        players[name] = p
        ps.save(PlayerSnapshot(snapshot_id=uid('player-snapshot',p.player_id),player_id=p.player_id,server_id=s.server_id,player_name=name,state_power=power,recorded_at=at,alliance_id=p.alliance_id,rank=rank,vip_level=12 if name=='Little Sunshine' else None))
    for name, knight, attributes in KNIGHTS:
        p = players[name]
        k = kr.find_by_name(knight) or Knight(uid('knight',knight),knight)
        kr.save(k)
        o = own.find_by_player_and_knight(p.player_id,k.knight_id) or PlayerKnight(uid('ownership',p.player_id,k.knight_id),p.player_id,k.knight_id)
        own.save(o)
        details = {}
        if name=='Little Sunshine':
            details = dict(knight_power=118211609,total_talents=43227,level=500,strength_attributes=1227448402,intellect_attributes=1223395334,leadership_attributes=1192810185,charisma_attributes=1189223470)
        ks.save(KnightSnapshot(snapshot_id=uid('knight-snapshot',o.player_knight_id),player_knight_id=o.player_knight_id,recorded_at=at,total_attributes=billions(attributes),**details))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--commit',action='store_true')
    args=parser.parse_args()
    print(f'{len(list(rows()))} player examples, {len(KNIGHTS)} knight examples; rounded display values; illustrative date.')
    if args.commit:
        from app.database.session import SessionLocal
        with SessionLocal.begin() as db:
            seed(db)
        print('Examples committed.')
    else:
        print('Preview only. Use --commit to write to your local database.')

if __name__=='__main__':
    main()

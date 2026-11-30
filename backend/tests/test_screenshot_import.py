from types import SimpleNamespace
from app.services.screenshot_import import confirm
from app.services.screenshot_ocr import suggestions
from app.repositories.memory.server_repository import InMemoryServerRepository
from app.repositories.memory.player_repository import InMemoryPlayerRepository
from app.repositories.memory.alliance_repository import InMemoryAllianceRepository
from app.repositories.memory.knight_repository import InMemoryKnightRepository
from app.repositories.memory.player_knight_repository import InMemoryPlayerKnightRepository
from app.repositories.memory.knight_snapshot_repository import InMemoryKnightSnapshotRepository
from app.repositories.memory.player_snapshot_repository import InMemoryPlayerSnapshotRepository

def test_create_and_reuse():
    r=SimpleNamespace(servers=InMemoryServerRepository(),players=InMemoryPlayerRepository(),alliances=InMemoryAllianceRepository(),knights=InMemoryKnightRepository(),ownership=InMemoryPlayerKnightRepository(),ks=InMemoryKnightSnapshotRepository(),ps=InMemoryPlayerSnapshotRepository())
    d=SimpleNamespace(kind='knights',server='S-111',player='Aphro',knight='Belisarius',recorded_at='2026-11-29T06:00:00Z',fields={'total_attributes':'1938600000','knight_power':'112031215','strength_attributes':'1167215841'})
    assert not confirm(r,d)['duplicate']
    assert confirm(r,d)['duplicate']
    p=r.players.get_all()[0]; owned=r.ownership.find_by_player(p.player_id)[0]
    assert r.ks.get_latest(owned.player_knight_id).strength_attributes==1167215841
    d.player='Other'; assert not confirm(r,d)['duplicate']
    assert len(r.players.get_all())==2 and len(r.knights.get_all())==1

def test_owner_from_raw_text():
    assert suggestions('[S-111]Aphro\nLv.500 Overall Attributes:')['identity']=={'server':'S-111','player':'Aphro'}

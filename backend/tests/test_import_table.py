import pytest
from uuid import uuid4
from import_table import parse_row

def test_player_csv():
    row = dict(player_id=str(uuid4()), recorded_at='2026-11-29T12:00:00Z', state_power='17600000000')
    a = parse_row(row, 'players')
    assert a.state_power == 17600000000
    assert a.snapshot_id == parse_row(row, 'players').snapshot_id

def test_invalid_number():
    with pytest.raises(ValueError):
        parse_row(dict(player_id=str(uuid4()), recorded_at='2026-11-29T12:00:00Z', state_power='1.5'), 'players')

def test_knight_missing_optional():
    a = parse_row(dict(player_knight_id=str(uuid4()), recorded_at='2026-11-29T12:00:00Z', total_talents='24000'), 'knights')
    assert a.knight_power is None

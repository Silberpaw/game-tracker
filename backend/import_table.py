"""Preview or atomically import observations for existing UUIDs. Local CLI only."""
import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
from app.schemas.inputs import PlayerObservation, KnightObservation


def read_rows(path):
    if path.suffix.lower() == '.csv':
        with path.open(encoding='utf-8-sig', newline='') as f:
            yield from csv.DictReader(f)
    elif path.suffix.lower() == '.xlsx':
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            rows = iter(book.active.values)
            headers = next(rows)
            yield from (dict(zip(headers, row)) for row in rows)
        finally:
            book.close()
    else:
        raise ValueError('Use CSV or XLSX; for JSON use import_observations.py')


def parse_row(row, kind):
    schema = PlayerObservation if kind == 'players' else KnightObservation
    identity = 'player_id' if kind == 'players' else 'player_knight_id'
    numeric = {'state_power','vip_level','rank','knight_power','total_talents','total_attributes','level','strength_attributes','intellect_attributes','leadership_attributes','charisma_attributes'}
    clean = {}
    for key, value in row.items():
        if value is None or value == '':
            continue
        if key not in schema.model_fields:
            raise ValueError(f'Unknown column: {key}')
        if key in numeric:
            if isinstance(value, bool) or isinstance(value, float):
                raise ValueError(f'{key} must be an exact integer (use text for large Excel numbers)')
            value = int(value)
        clean[key] = value
    if 'snapshot_id' not in clean:
        clean['snapshot_id'] = uuid5(NAMESPACE_URL, f"crownmetrics:{kind}:{clean[identity]}:{clean['recorded_at']}")
    return schema.model_validate(clean)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--kind', choices=['players','knights'], required=True)
    parser.add_argument('--commit', action='store_true')
    args = parser.parse_args()
    observations, errors = [], []
    for line, row in enumerate(read_rows(args.file), 2):
        if not any(v is not None and v != '' for v in row.values()):
            continue
        try:
            observations.append(parse_row(row, args.kind))
        except (ValueError, TypeError, KeyError) as e:
            errors.append(f'Row {line}: {e}')
    for error in errors:
        print(error)
    print(f'{len(observations)} valid rows; {len(errors)} invalid rows')
    if errors:
        raise SystemExit(1)
    if not args.commit:
        print('Preview only; database identities not checked. Add --commit to import.')
        return
    from app.database.session import SessionLocal
    from app.repositories.postgres import (PostgresPlayerRepository, PostgresPlayerKnightRepository, PostgresPlayerSnapshotRepository, PostgresKnightSnapshotRepository)
    from app.services.data_import_service import DataImportService
    with SessionLocal.begin() as db:
        service = DataImportService(PostgresPlayerRepository(db), PostgresPlayerKnightRepository(db), PostgresPlayerSnapshotRepository(db), PostgresKnightSnapshotRepository(db))
        for observation in observations:
            (service.record_player if args.kind == 'players' else service.record_knight)(observation)
    print('Import committed successfully')

if __name__ == '__main__':
    main()

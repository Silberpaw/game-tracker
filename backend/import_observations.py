"""Local, transactional import of observations for already identified entities."""
import argparse
import json
from pathlib import Path
from app.database.session import SessionLocal
from app.repositories.postgres import (PostgresPlayerRepository, PostgresPlayerKnightRepository,
    PostgresPlayerSnapshotRepository, PostgresKnightSnapshotRepository)
from app.schemas.inputs import PlayerObservation, KnightObservation
from app.services.data_import_service import DataImportService

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    args = parser.parse_args()
    data = json.loads(args.file.read_text(encoding='utf-8'))
    with SessionLocal.begin() as db:
        service = DataImportService(PostgresPlayerRepository(db), PostgresPlayerKnightRepository(db),
                                    PostgresPlayerSnapshotRepository(db), PostgresKnightSnapshotRepository(db))
        for row in data.get('players', []):
            service.record_player(PlayerObservation.model_validate(row))
        for row in data.get('knights', []):
            service.record_knight(KnightObservation.model_validate(row))
    print('Import committed successfully')

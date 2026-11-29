from abc import ABC, abstractmethod
from datetime import datetime
from uuid import UUID

from app.domain.knight_snapshot import KnightSnapshot


class KnightSnapshotRepository(ABC):

    @abstractmethod
    def save(self, snapshot: KnightSnapshot) -> None:
        pass

    @abstractmethod
    def get_by_id(
        self, snapshot_id: UUID
    ) -> KnightSnapshot | None:
        pass

    @abstractmethod
    def find_by_player_knight(
        self, player_knight_id: UUID
    ) -> list[KnightSnapshot]:
        pass

    @abstractmethod
    def get_latest(
        self, player_knight_id: UUID
    ) -> KnightSnapshot | None:
        pass

    @abstractmethod
    def get_earliest(
        self, player_knight_id: UUID
    ) -> KnightSnapshot | None:
        pass

    @abstractmethod
    def find_by_period(
        self,
        player_knight_id: UUID,
        start: datetime,
        end: datetime
    ) -> list[KnightSnapshot]:
        pass

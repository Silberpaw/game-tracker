from abc import ABC, abstractmethod
from datetime import datetime
from uuid import UUID

from app.domain.player_snapshot import PlayerSnapshot


class PlayerSnapshotRepository(ABC):

    @abstractmethod
    def save(self, snapshot: PlayerSnapshot) -> None:
        pass

    @abstractmethod
    def get_by_id(
        self, snapshot_id: UUID
    ) -> PlayerSnapshot | None:
        pass

    @abstractmethod
    def find_by_player(
        self, player_id: UUID
    ) -> list[PlayerSnapshot]:
        pass

    @abstractmethod
    def get_latest(
        self, player_id: UUID
    ) -> PlayerSnapshot | None:
        pass

    @abstractmethod
    def get_earliest(
        self, player_id: UUID
    ) -> PlayerSnapshot | None:
        pass

    @abstractmethod
    def find_by_period(
        self,
        player_id: UUID,
        start: datetime,
        end: datetime
    ) -> list[PlayerSnapshot]:
        pass

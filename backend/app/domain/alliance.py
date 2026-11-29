from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class Alliance:
    alliance_id: UUID
    server_id: UUID
    name: str
    tag: str

    def __post_init__(self):
        if not isinstance(self.alliance_id, UUID):
            raise ValueError("Invalid alliance ID")

        if not isinstance(self.server_id, UUID):
            raise ValueError("Invalid server ID")

        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Alliance name must not be empty")

        if not isinstance(self.tag, str) or not self.tag.strip():
            raise ValueError("Alliance tag must not be empty")

    @property
    def display_name(self) -> str:
        return f"({self.tag}) {self.name}"

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class Server:
    server_id: UUID
    number: int
    prefix: str
    region: str

    def __post_init__(self):
        if not isinstance(self.server_id, UUID):
            raise ValueError("Invalid server ID")

        if type(self.number) is not int or self.number <= 0:
            raise ValueError("Server number must be a positive integer")

        if not isinstance(self.prefix, str) or not self.prefix.strip():
            raise ValueError("Server prefix must not be empty")

        if not isinstance(self.region, str) or not self.region.strip():
            raise ValueError("Server region must not be empty")

    @property
    def name(self) -> str:
        return f"{self.prefix}-{self.number}"

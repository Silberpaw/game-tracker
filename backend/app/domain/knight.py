from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class Knight:
    knight_id: UUID
    name: str
    category: str | None = None
    base_stars: int | None = None

    def __post_init__(self):
        if not isinstance(self.knight_id, UUID):
            raise ValueError("Invalid knight ID")

        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Knight name must not be empty")

        if self.category is not None:
            if not isinstance(self.category, str) or not self.category.strip():
                raise ValueError("Invalid knight category")

        if self.base_stars is not None:
            if type(self.base_stars) is not int or self.base_stars <= 0:
                raise ValueError("Invalid number of base stars")

from dataclasses import dataclass, field


@dataclass
class SkillGroup:
    category: str
    items: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "SkillGroup":
        return cls(category=data["category"], items=list(data.get("items", [])))

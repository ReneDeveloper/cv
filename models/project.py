from dataclasses import dataclass, field


@dataclass
class Project:
    name: str
    description: str = ""
    technologies: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        return cls(name=data["name"], description=data.get("description", ""), technologies=list(data.get("technologies", [])))

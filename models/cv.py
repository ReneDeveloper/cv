import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .certification import Certification
from .education import Education
from .experience import Experience
from .project import Project
from .skill import SkillGroup


@dataclass
class Language:
    name: str
    detail: str = ""

    @classmethod
    def from_dict(cls, data: Any) -> "Language":
        if isinstance(data, str):
            return cls(name=data)
        return cls(name=data["name"], detail=data.get("detail", ""))


@dataclass
class PersonalInfo:
    name: str
    headline: str = ""
    highlight: str = ""
    location: str = ""
    email: str = ""
    phone: str = ""
    website: str = ""
    photo_path: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PersonalInfo":
        return cls(**{key: data.get(key, "") for key in ("name", "headline", "highlight", "location", "email", "phone", "website", "photo_path")})


@dataclass
class CV:
    personal: PersonalInfo
    summary: str
    skills: list[SkillGroup] = field(default_factory=list)
    experience: list[Experience] = field(default_factory=list)
    education: list[Education] = field(default_factory=list)
    projects: list[Project] = field(default_factory=list)
    certifications: list[Certification] = field(default_factory=list)
    languages: list[Language] = field(default_factory=list)
    locale: str = "en"

    @classmethod
    def from_json(cls, path: Path) -> "CV":
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"JSON inválido en {path}: {exc}") from exc
        if not isinstance(data, dict):
            raise ValueError("La raíz del JSON debe ser un objeto.")
        for key in ("personal", "summary"):
            if key not in data:
                raise ValueError(f"Falta el campo obligatorio '{key}'.")
        if not isinstance(data["personal"], dict) or not data["personal"].get("name", "").strip():
            raise ValueError("'personal.name' es obligatorio y no puede estar vacío.")
        personal_data = dict(data["personal"])
        image_path = personal_data.get("photo_path", "")
        if image_path:
            image = Path(image_path)
            personal_data["photo_path"] = str(image if image.is_absolute() else (path.parent / image).resolve())
        return cls(personal=PersonalInfo.from_dict(personal_data), summary=str(data["summary"]),
                   skills=[SkillGroup.from_dict(x) for x in data.get("skills", [])],
                   experience=[Experience.from_dict(x) for x in data.get("experience", [])],
                   education=[Education.from_dict(x) for x in data.get("education", [])],
                   projects=[Project.from_dict(x) for x in data.get("projects", [])],
                   certifications=sorted(
                       [Certification.from_dict(x) for x in data.get("certifications", [])],
                       key=lambda cert: (int(str(cert.year)) if str(cert.year).isdigit() else -1),
                       reverse=True,
                   ),
                   languages=[Language.from_dict(item) for item in data.get("languages", [])],
                   locale=str(data.get("locale", "en")))

from dataclasses import dataclass


@dataclass
class Certification:
    name: str
    issuer: str = ""
    year: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "Certification":
        return cls(name=data["name"], issuer=data.get("issuer", ""), year=data.get("year", ""))

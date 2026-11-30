from dataclasses import dataclass, field


@dataclass
class Experience:
    company: str
    position: str
    company_url: str = ""
    start_date: str = "TODO"
    end_date: str = "TODO"
    tenure: str = ""
    note: str = ""
    location: str = ""
    bullets: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "Experience":
        return cls(company=data["company"], company_url=data.get("company_url", ""), position=data["position"],
                   start_date=data.get("start_date", "TODO"), end_date=data.get("end_date", "TODO"),
                   tenure=data.get("tenure", data.get("period", "")),
                   note=data.get("note", ""),
                   location=data.get("location", ""), bullets=list(data.get("bullets", [])))

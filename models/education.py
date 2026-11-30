from dataclasses import dataclass


@dataclass
class Education:
    institution: str
    qualification: str = "TODO"
    start_date: str = "TODO"
    end_date: str = "TODO"

    @classmethod
    def from_dict(cls, data: dict) -> "Education":
        return cls(
            institution=data.get("institution", "TODO"),
            qualification=data.get("qualification", "TODO"),
            start_date=data.get("start_date", data.get("period", "TODO")),
            end_date=data.get("end_date", "TODO"),
        )

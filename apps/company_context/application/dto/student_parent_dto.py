from dataclasses import asdict, dataclass
from datetime import datetime
import json

from apps.company_context.domain.entities.student_parent import StudentParent


@dataclass(frozen=True)
class StudentParentDto:
    student_id: int
    parent_id: int
    relation: str
    status: str
    created_at: datetime | None = None
    updated_at: datetime | None = None
    id: int | None = None
    
    def to_dict(self, exclude_password: bool = True) -> dict:
        data = asdict(self)
        if exclude_password:
            data.pop("password", None)
        if self.created_at:
            data["created_at"] = self.created_at.isoformat()
        if self.updated_at:
            data["updated_at"] = self.updated_at.isoformat()
        return data

    def to_json(self, exclude_password: bool = True) -> str:
        return json.dumps(self.to_dict(exclude_password=exclude_password))

    @staticmethod
    def to_domain(m):
        return StudentParent(
            student_id=m.student_id,
            parent_id=m.parent_id,
            relation=m.relation,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            id=m.id,
        )

    @staticmethod
    def to_dto(m):
        return StudentParentDto(
            student_id=m.student_id,
            parent_id=m.parent_id,
            relation=m.relation,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            id=m.id,
        )

__all__ = ["StudentParentDto"]

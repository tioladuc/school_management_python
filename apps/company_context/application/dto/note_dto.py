from dataclasses import asdict, dataclass
from datetime import datetime
import json

from apps.company_context.domain.entities.note import Note


@dataclass(frozen=True)
class NoteDto:
    yearly_student_id: int
    subject_id: int
    assessment_id: int
    mark: float
    status: str
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by_id: int | None = None
    update_by_id: int | None = None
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
        return Note(
            yearly_student_id=m.yearly_student_id,
            subject_id=m.subject_id,
            assessment_id=m.assessment_id,
            mark=m.mark,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            created_by_id=m.created_by_id,
            update_by_id=m.update_by_id,
            id=m.id,
        )

    @staticmethod
    def to_dto(m):
        return NoteDto(
            yearly_student_id=m.yearly_student_id,
            subject_id=m.subject_id,
            assessment_id=m.assessment_id,
            mark=m.mark,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            created_by_id=m.created_by_id,
            update_by_id=m.update_by_id,
            id=m.id,
        )

__all__ = ["NoteDto"]

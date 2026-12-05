from dataclasses import asdict, dataclass
from datetime import datetime

from django.core.serializers import json

from apps.company_context.domain.entities.yearly_student import YearlyStudent


@dataclass(frozen=True)
class YearlyStudentDto:
    student_id: int
    academic_year_id: int
    class_room_id: int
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
        return YearlyStudent(
            student_id=m.student_id,
            academic_year_id=m.academic_year_id,
            class_room_id=m.class_room_id,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            id=m.id,
        )

    @staticmethod
    def to_dto(m):
        return YearlyStudentDto(
            student_id=m.student_id,
            academic_year_id=m.academic_year_id,
            class_room_id=m.class_room_id,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            id=m.id,
        )

__all__ = ["YearlyStudentDto"]

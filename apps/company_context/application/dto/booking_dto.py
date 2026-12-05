from dataclasses import asdict, dataclass
from datetime import date, datetime
import json

from apps.company_context.domain.entities.booking import Booking


@dataclass(frozen=True)
class BookingDto:
    book_id: int
    yearly_student_id: int
    booking_date: date
    return_date: date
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
        return Booking(
            book_id=m.book_id,
            yearly_student_id=m.yearly_student_id,
            booking_date=m.booking_date,
            return_date=m.return_date,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            created_by_id=m.created_by_id,
            update_by_id=m.update_by_id,
            id=m.id,
        )

    @staticmethod
    def to_dto(m):
        return BookingDto(
            book_id=m.book_id,
            yearly_student_id=m.yearly_student_id,
            booking_date=m.booking_date,
            return_date=m.return_date,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            created_by_id=m.created_by_id,
            update_by_id=m.update_by_id,
            id=m.id,
        )

__all__ = ["BookingDto"]

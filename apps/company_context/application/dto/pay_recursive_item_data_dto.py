from dataclasses import asdict, dataclass
from datetime import date, datetime

from django.core.serializers import json

from apps.company_context.domain.entities.pay_recursive_item_data import PayRecursiveItemData


@dataclass(frozen=True)
class PayRecursiveItemDataDto:
    pay_recursive_item_id: int
    yearly_staff_id: int
    start_period: date
    end_period: date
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
        return PayRecursiveItemData(
            pay_recursive_item_id=m.pay_recursive_item_id,
            yearly_staff_id=m.yearly_staff_id,
            start_period=m.start_period,
            end_period=m.end_period,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            created_by_id=m.created_by_id,
            update_by_id=m.update_by_id,
            id=m.id,
        )

    @staticmethod
    def to_dto(m):
        return PayRecursiveItemDataDto(
            pay_recursive_item_id=m.pay_recursive_item_id,
            yearly_staff_id=m.yearly_staff_id,
            start_period=m.start_period,
            end_period=m.end_period,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            created_by_id=m.created_by_id,
            update_by_id=m.update_by_id,
            id=m.id,
        )

__all__ = ["PayRecursiveItemDataDto"]

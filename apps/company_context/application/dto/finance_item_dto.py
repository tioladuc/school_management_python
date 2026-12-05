from dataclasses import asdict, dataclass
from datetime import datetime

from django.core.serializers import json

from apps.company_context.domain.entities.finance_item import FinanceItem


@dataclass(frozen=True)
class FinanceItemDto:
    finance_subcategory_id: int
    code: str
    name_fr: str
    name_en: str
    description_fr: str
    description_en: str
    initial_amount: float
    current_amount: float
    finance_type: str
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
        return FinanceItem(
            finance_subcategory_id=m.finance_subcategory_id,
            code=m.code,
            name_fr=m.name_fr,
            name_en=m.name_en,
            description_fr=m.description_fr,
            description_en=m.description_en,
            initial_amount=m.initial_amount,
            current_amount=m.current_amount,
            finance_type=m.finance_type,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            created_by_id=m.created_by_id,
            update_by_id=m.update_by_id,
            id=m.id,
        )

    @staticmethod
    def to_dto(m):
        return FinanceItemDto(
            finance_subcategory_id=m.finance_subcategory_id,
            code=m.code,
            name_fr=m.name_fr,
            name_en=m.name_en,
            description_fr=m.description_fr,
            description_en=m.description_en,
            initial_amount=m.initial_amount,
            current_amount=m.current_amount,
            finance_type=m.finance_type,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
            created_by_id=m.created_by_id,
            update_by_id=m.update_by_id,
            id=m.id,
        )

__all__ = ["FinanceItemDto"]

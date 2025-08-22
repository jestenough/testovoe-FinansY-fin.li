from typing import TypeVar, Generic, Type, Union
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import BaseModel

ModelType = TypeVar("ModelType", bound=BaseModel)
PrimaryKeyType = Union[int, str]

class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], session: AsyncSession):
        self.model: Type[ModelType] = model
        self.session: AsyncSession = session
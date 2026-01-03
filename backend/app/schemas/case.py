from pydantic import BaseModel
from typing import Optional


class CreateCaseRequest(BaseModel):
    name: str
    description: Optional[str] = None

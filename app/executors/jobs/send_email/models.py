from pydantic import BaseModel


class EmailRequest(BaseModel):
    to: str
    subject: str | None = None

class EmailResponse(BaseModel):
    result: str
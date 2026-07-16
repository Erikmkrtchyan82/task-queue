import json
from time import sleep

from app.executors.registry import executor
from app.executors.jobs.send_email.models import EmailRequest, EmailResponse


# TODO: send email
def send(to: str, subject: str | None = None):
    if not subject:
        subject = '<None>'
    sleep(5)
    return EmailResponse(result=f"Email sent to {to} with content {subject}")


@executor
def send_email(payload: dict) -> dict:
    print(f"Running send_email with {json.dumps(payload)}")
    request = EmailRequest.model_validate(payload)
    response = send(**request.model_dump())
    return response.model_dump()

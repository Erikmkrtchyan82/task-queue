import logging
from time import sleep

from app.executors.registry import executor
from app.executors.jobs.send_email.models import EmailRequest, EmailResponse

logger = logging.getLogger(__name__)


# TODO: send email
def send(to: str, subject: str | None = None):
    if not subject:
        subject = "<None>"
    sleep(5)
    return EmailResponse(result=f"Email sent to {to} with content {subject}")


@executor
def send_email(payload: dict) -> dict:
    request = EmailRequest.model_validate(payload)
    logger.info("Sending email to %s", request.to)
    response = send(**request.model_dump())
    return response.model_dump()

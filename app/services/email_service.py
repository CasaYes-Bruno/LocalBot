from __future__ import annotations

import boto3
from botocore.exceptions import ClientError
from jinja2 import Environment, PackageLoader, select_autoescape

from app.core.config import get_settings

settings = get_settings()

env = Environment(loader=PackageLoader("app", "templates"), autoescape=select_autoescape(["html", "xml"]))


class EmailService:
    def __init__(self) -> None:
        self._client = None if settings.aws.ses_sender == "no-reply@example.com" else boto3.client("ses", region_name=settings.aws.region)

    def send_digest(self, to_email: str, subject: str, context: dict) -> str:
        template = env.get_template("weekly_digest.html")
        html_body = template.render(**context)
        if not self._client:
            return "demo-message-id"
        try:
            response = self._client.send_email(
                Source=settings.aws.ses_sender,
                Destination={"ToAddresses": [to_email]},
                Message={
                    "Subject": {"Data": subject, "Charset": "UTF-8"},
                    "Body": {"Html": {"Data": html_body, "Charset": "UTF-8"}},
                },
                ConfigurationSetName=settings.aws.ses_configuration_set,
            )
        except ClientError as exc:
            raise RuntimeError(f"SES send failed: {exc}") from exc
        return response["MessageId"]

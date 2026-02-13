from __future__ import annotations

import uuid
from datetime import date, datetime

import structlog
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db import models
from app.services.ai_service import AIContentService
from app.services.email_service import EmailService
from app.services.visual_service import VisualService

logger = structlog.get_logger(__name__)
settings = get_settings()


class DigestOrchestrator:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.ai_service = AIContentService()
        self.email_service = EmailService()
        self.visual_service = VisualService()

    def run_for_agent(self, agent: models.Agent, reference_week: date) -> models.WeeklyDigestRun:
        digest_run = models.WeeklyDigestRun(agent_id=agent.id, reference_week=reference_week)
        self.db.add(digest_run)
        self.db.flush()

        try:
            metric = self._pick_metric(agent)
            if not metric:
                digest_run.status = models.DigestStatusEnum.skipped.value
                return digest_run

            hook = self.ai_service.build_hook(
                municipality=metric["municipality"],
                metric=metric["summary"],
                yoy=metric["yoy_delta"] or 0.0,
                language=agent.content_language,
            )
            caption = self.ai_service.build_caption(
                municipality=metric["municipality"],
                metric_summary=metric["summary"],
                language=agent.content_language,
            )

            copy_variant = models.AICopyVariant(
                digest_run_id=digest_run.id,
                language=agent.content_language,
                hook_text=hook,
                caption_text=caption,
                temperature_used=settings.openai.hook_temperature,
            )
            self.db.add(copy_variant)

            visual_public_id, visual_url = self.visual_service.build_card(
                municipality=metric["municipality"],
                value=metric["value"],
                yoy_delta=metric["yoy_delta"],
                language=agent.content_language,
            )
            self.db.add(
                models.VisualAsset(
                    digest_run_id=digest_run.id,
                    cloudinary_public_id=visual_public_id,
                    cdn_url=visual_url,
                    theme_variant=agent.content_language,
                )
            )

            message_id = self.email_service.send_digest(
                to_email=agent.email,
                subject=f"{metric['municipality']} • Facto do Mercado",
                context={
                    "municipality_name": metric["municipality"],
                    "hook_text": hook,
                    "metric_summary": metric["summary"],
                    "caption_text": caption,
                    "visual_url": visual_url,
                    "copy_caption_url": f"https://local-authority.app/copy/{digest_run.id}",
                    "next_release_date": metric["next_release"] or "Em breve",
                },
            )
            digest_run.status = models.DigestStatusEnum.sent.value
            digest_run.email_sent_at = datetime.utcnow()
            digest_run.ses_message_id = message_id
        except Exception as exc:  # pylint: disable=broad-except
            logger.exception("digest_run_failed", agent_id=str(agent.id), error=str(exc))
            digest_run.status = models.DigestStatusEnum.failed.value
        finally:
            self.db.flush()
        return digest_run

    def _pick_metric(self, agent: models.Agent) -> dict | None:
        municipality = self.db.get(models.Municipality, agent.primary_municipality_id)
        if not municipality:
            return None

        indicator = (
            self.db.query(models.IndicatorValue)
            .filter(models.IndicatorValue.municipality_id == municipality.id)
            .order_by(models.IndicatorValue.created_at.desc())
            .first()
        )
        if not indicator:
            return None

        next_release = (
            self.db.query(models.PublicationSchedule)
            .filter(models.PublicationSchedule.indicator_code == indicator.indicator_code)
            .order_by(models.PublicationSchedule.release_date.asc())
            .first()
        )
        return {
            "municipality": municipality.name_pt,
            "summary": f"{indicator.indicator_code}: €{float(indicator.value):,.0f} | YoY {indicator.yoy_delta or 0:+.1f}%",
            "value": float(indicator.value),
            "yoy_delta": float(indicator.yoy_delta or 0),
            "next_release": next_release.release_date.isoformat() if next_release else None,
        }

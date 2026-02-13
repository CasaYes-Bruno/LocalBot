from __future__ import annotations

import cloudinary
import cloudinary.uploader

from app.core.config import get_settings

settings = get_settings()
cloudinary.config(
    cloud_name=settings.cloudinary.cloud_name,
    api_key=settings.cloudinary.api_key,
    api_secret=settings.cloudinary.api_secret,
)


class VisualService:
    def build_card(self, municipality: str, value: float, yoy_delta: float | None, language: str) -> tuple[str, str]:
        if settings.cloudinary.api_key == "demo":
            return "demo-card", f"https://placehold.co/600x400?text={municipality}"
        template = settings.cloudinary.pt_template_id if language == "pt" else settings.cloudinary.en_template_id
        transformation = {
            "public_id": template,
            "overlays": {
                "municipality": municipality,
                "value": f"€{value:,.0f}",
                "yoy": f"{yoy_delta:+.1f}%" if yoy_delta is not None else "--",
            },
        }
        response = cloudinary.uploader.upload_large(
            "", resource_type="image", eager=[{"effect": "overlay", **transformation}]
        )
        public_id = response.get("public_id")
        url = response.get("secure_url")
        if not public_id or not url:
            raise RuntimeError("Failed to create Cloudinary asset")
        return public_id, url

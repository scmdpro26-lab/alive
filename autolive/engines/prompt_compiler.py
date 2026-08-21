"""
Prompt Compiler and Multi-Model Adapters for S-Live AI Video Generation.
Transforms structured Shot models into synchronized, deterministic prompts for Veo 3, Kling, and Runway
with strict Master Negative Constraints, alluring high-fashion styling, and Vietnamese soft speech specification.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from autolive.domain.models.shot import Shot, CompiledPrompt


# S-Live Official Studio Standard & Clean Frame Specification
STUDIO_LIGHTING_ENV = (
    "S-Live official live commerce studio, professional commercial videography, soft natural window light mixed with warm ambient studio light, "
    "creamy shallow depth of field with aesthetic indoor plants, 9:16 vertical smartphone format, "
    "smooth handheld-gimbal camera movement, 4K photorealistic detail, color-graded like a premium commercial, "
    "pure raw footage aesthetic, completely clean unobstructed frame with NO on-screen text, NO captions, "
    "NO subtitles, NO typography, NO name tags, NO lower-thirds, NO price tags, NO product labels, NO UI elements, "
    "NO chat bubbles, NO comments, NO follow buttons, NO icons, NO logos, NO watermarks, NO fake graphics overlay"
)

# S-Live Master Hardened Negative Constraints
MASTER_NEGATIVE_FLAGS = (
    "--no_text --no_captions --no_subtitles --no_name_tags --no_lower_thirds "
    "--no_price_tags --no_ui --no_chat_bubbles --no_follow_buttons --no_watermarks --no_logos --no_graphics"
)


class BaseModelAdapter(ABC):
    """Abstract model adapter for video generation prompt targets."""

    @abstractmethod
    def render(self, sections: Dict[str, str], duration_s: float, **kwargs) -> str:
        """Renders compiled sections and duration into target-specific syntax."""
        pass


class Veo3Adapter(BaseModelAdapter):
    """Adapter for Google DeepMind Veo 3."""

    def render(self, sections: Dict[str, str], duration_s: float, **kwargs) -> str:
        parts = []
        if sections.get("BASE_FORMAT"):
            parts.append(sections["BASE_FORMAT"])
        else:
            parts.append("Cinematic vertical video (9:16), shot on location, professional commercial videography")

        if sections.get("IDENTITY"):
            parts.append(sections["IDENTITY"])

        if sections.get("ENVIRONMENT"):
            parts.append(f"in {sections['ENVIRONMENT']}")

        if sections.get("ACTION"):
            parts.append(sections["ACTION"])

        if sections.get("PRODUCT"):
            parts.append(sections["PRODUCT"])

        if sections.get("CAMERA"):
            parts.append(sections["CAMERA"])

        if sections.get("STYLE"):
            parts.append(sections["STYLE"])

        prompt_body = ", ".join([p.strip().rstrip(",") for p in parts if p.strip()])

        dur_str = f"{int(round(duration_s))}s"
        flags = [f"--ar 9:16", f"--duration {dur_str}"]

        if sections.get("FLAGS"):
            flags.append(sections["FLAGS"])

        flags.append(MASTER_NEGATIVE_FLAGS)

        return f"{prompt_body} {' '.join(flags)}".strip()


class KlingAdapter(BaseModelAdapter):
    """Adapter for Kling AI video generation."""

    def render(self, sections: Dict[str, str], duration_s: float, **kwargs) -> str:
        body = ", ".join([v for k, v in sections.items() if v and k not in ("FLAGS", "NEGATIVE")])
        dur_str = f"{int(round(duration_s))}s"
        return f"{body} --aspect 9:16 --duration {dur_str} --negative_prompt 'text, captions, subtitles, name tags, lower thirds, price tags, UI, chat bubbles, follow buttons, watermark, logos, fake graphics'"


class RunwayAdapter(BaseModelAdapter):
    """Adapter for Runway Gen-3."""

    def render(self, sections: Dict[str, str], duration_s: float, **kwargs) -> str:
        body = ", ".join([v for k, v in sections.items() if v and k not in ("FLAGS", "NEGATIVE")])
        dur_str = f"{int(round(duration_s))}s"
        return f"{body} (9:16 vertical, {dur_str}, clean frame no text no UI)"


MODEL_ADAPTERS: Dict[str, BaseModelAdapter] = {
    "veo3": Veo3Adapter(),
    "kling": KlingAdapter(),
    "runway": RunwayAdapter(),
}


class PromptCompiler:
    """
    Compiles structured Shot models into synchronized, model-specific prompts.
    Guarantees single source of truth for duration, S-Live persona consistency, clean frame, and Vietnamese soft speech.
    """

    @classmethod
    def compile(cls, shot: Shot, model_target: str = "veo3") -> CompiledPrompt:
        adapter = MODEL_ADAPTERS.get(model_target.lower(), MODEL_ADAPTERS["veo3"])

        char_desc = shot.persona.descriptor if shot.persona else ""
        prod_name = shot.product.name if shot.product else "Sản phẩm"
        prod_features = ", ".join(shot.product.verified_features) if shot.product and shot.product.verified_features else ""

        sections: Dict[str, str] = {}
        sections["BASE_FORMAT"] = "Cinematic vertical video (9:16), shot on location, professional commercial videography"

        if shot.segment_type == "HOOK":
            sections["IDENTITY"] = f"S-Live official creator {char_desc}"
            sections["ENVIRONMENT"] = STUDIO_LIGHTING_ENV
            sections["ACTION"] = (
                f"looking directly into camera with charming eye contact, speaking natural fluent Vietnamese with a soft, gentle, sweet and melodious voice, "
                f"holding and presenting {prod_name} proudly with natural fluid hand movements, lively captivating expressions welcoming audience to S-Live"
            )
            sections["FLAGS"] = f"--visual_anchor '{prod_name}' --slive_sync"

        elif shot.segment_type == "BODY_CLOSEUP":
            sections["IDENTITY"] = ""
            sections["ENVIRONMENT"] = STUDIO_LIGHTING_ENV
            sections["PRODUCT"] = f"cinematic extreme macro 8k close-up commercial B-roll of {prod_name}, showcasing {prod_features}"
            sections["CAMERA"] = f"{shot.camera.shot_size.lower()} {shot.camera.movement.lower()}"
            sections["FLAGS"] = f"--product_focus '{prod_name}'"

        elif shot.segment_type == "BODY_MODEL":
            sections["IDENTITY"] = f"S-Live official creator {char_desc}"
            sections["ENVIRONMENT"] = STUDIO_LIGHTING_ENV
            sections["ACTION"] = (
                f"elegantly wearing and demonstrating {prod_name}, presenting key benefits: {prod_features}, "
                f"speaking natural fluent Vietnamese with a soft, gentle and charming tone, turning smoothly 45 degrees showcasing stunning body silhouette and flawless styling"
            )
            sections["CAMERA"] = f"{shot.camera.shot_size.lower()} {shot.camera.movement.lower()}"
            sections["FLAGS"] = "--persona_locked 'S-Live Host'"

        elif shot.segment_type == "CTA":
            sections["IDENTITY"] = f"S-Live official creator {char_desc}"
            sections["ENVIRONMENT"] = STUDIO_LIGHTING_ENV
            sections["ACTION"] = (
                "smiling enthusiastically, speaking natural fluent Vietnamese with a sweet, soft and persuasive voice, "
                "gesturing naturally with open hands toward bottom-left with warm inviting eyes, pure authentic creator motion, lively high-engagement S-Live finish"
            )
            sections["FLAGS"] = "--persona_locked 'S-Live Host'"

        final_text = adapter.render(sections, duration_s=shot.duration_budget_s)

        return CompiledPrompt(
            shot_id=shot.shot_id,
            model_target=model_target,
            sections=sections,
            final_text=final_text,
            duration_s=shot.duration_budget_s,
        )

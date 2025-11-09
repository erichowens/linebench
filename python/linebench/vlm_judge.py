#!/usr/bin/env python3
"""
VLM Judge for LineBench: Evaluate line/junction detector results using Vision Language Models.

Supports:
- Anthropic Claude 3.5 Sonnet (via ANTHROPIC_API_KEY)
- OpenAI GPT-4 Vision (via OPENAI_API_KEY)

The judge analyzes detector overlay images and provides:
- Summary: Overall assessment of detector performance
- Details: Specific observations about each detector
- Rankings: Which detector performs best for the given image
"""
import base64
import json
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Literal, Optional

from dotenv import load_dotenv

load_dotenv()

VLMProvider = Literal["anthropic", "openai"]


@dataclass
class VLMJudgment:
    """Structured output from VLM judge."""

    summary: str
    details: list[str]
    model: str
    timestamp: str
    rankings: Optional[dict[str, int]] = None  # model_name -> rank (1 = best)


class VLMJudge:
    """Vision Language Model judge for evaluating detector results."""

    def __init__(
        self,
        provider: VLMProvider = "anthropic",
        model: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        self.provider = provider
        self.api_key = api_key or self._get_api_key()

        if provider == "anthropic":
            import anthropic

            self.model = model or "claude-3-5-sonnet-20241022"
            self.client = anthropic.Anthropic(api_key=self.api_key)
        elif provider == "openai":
            import openai

            self.model = model or "gpt-4o"
            self.client = openai.OpenAI(api_key=self.api_key)
        else:
            raise ValueError(f"Unsupported provider: {provider}")

    def _get_api_key(self) -> str:
        """Get API key from environment."""
        if self.provider == "anthropic":
            key = os.getenv("ANTHROPIC_API_KEY")
            if not key:
                raise ValueError(
                    "ANTHROPIC_API_KEY not found. Set it in .env or environment."
                )
            return key
        elif self.provider == "openai":
            key = os.getenv("OPENAI_API_KEY")
            if not key:
                raise ValueError("OPENAI_API_KEY not found. Set it in .env or environment.")
            return key
        raise ValueError(f"Unknown provider: {self.provider}")

    def _encode_image(self, image_path: Path) -> str:
        """Encode image as base64."""
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def _get_media_type(self, image_path: Path) -> str:
        """Get media type from file extension."""
        ext = image_path.suffix.lower()
        mapping = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
        }
        return mapping.get(ext, "image/jpeg")

    def judge(
        self,
        base_image: Path,
        overlay_images: dict[str, Path],
        metrics: Optional[dict[str, dict]] = None,
    ) -> VLMJudgment:
        """
        Judge detector results using VLM.

        Args:
            base_image: Path to the base/original image
            overlay_images: Dict of {model_name: overlay_image_path}
            metrics: Optional dict of {model_name: metrics_dict} with quantitative data

        Returns:
            VLMJudgment with summary, details, and rankings
        """
        if self.provider == "anthropic":
            return self._judge_anthropic(base_image, overlay_images, metrics)
        elif self.provider == "openai":
            return self._judge_openai(base_image, overlay_images, metrics)
        raise ValueError(f"Unsupported provider: {self.provider}")

    def _judge_anthropic(
        self,
        base_image: Path,
        overlay_images: dict[str, Path],
        metrics: Optional[dict[str, dict]],
    ) -> VLMJudgment:
        """Judge using Anthropic Claude."""
        # Build prompt
        prompt_parts = [
            "You are an expert evaluator of line and junction detection algorithms.",
            "",
            "I will show you:",
            "1. The original image",
        ]

        model_names = list(overlay_images.keys())
        for i, name in enumerate(model_names, start=2):
            prompt_parts.append(
                f"{i}. Overlay from detector '{name}' showing detected lines (blue) and junctions (red)"
            )

        prompt_parts.extend(
            [
                "",
                "Please analyze each detector's performance and provide:",
                "1. A brief summary (2-3 sentences) comparing all detectors",
                "2. Specific observations for each detector (as bullet points)",
                "3. A ranking from best to worst",
                "",
                "Consider:",
                "- Completeness: Are important structural lines detected?",
                "- Precision: Are false positives minimal?",
                "- Junction quality: Are junctions accurately located?",
                "- Aesthetic quality: Does the detection look clean and useful?",
            ]
        )

        if metrics:
            prompt_parts.extend(["", "Quantitative metrics:"])
            for name, m in metrics.items():
                prompt_parts.append(
                    f"- {name}: {m.get('lines_count', 'N/A')} lines, "
                    f"{m.get('junctions_count', 'N/A')} junctions, "
                    f"{m.get('time_s', 'N/A')}s processing time"
                )

        prompt_parts.extend(
            [
                "",
                "Format your response as JSON with this structure:",
                "{",
                '  "summary": "Brief overall assessment",',
                '  "details": ["Observation 1", "Observation 2", ...],',
                '  "rankings": {"model1": 1, "model2": 2, ...}',
                "}",
            ]
        )

        prompt = "\n".join(prompt_parts)

        # Build message content with images
        content = []

        # Add base image
        base_b64 = self._encode_image(base_image)
        base_media = self._get_media_type(base_image)
        content.append(
            {
                "type": "image",
                "source": {"type": "base64", "media_type": base_media, "data": base_b64},
            }
        )

        # Add overlay images
        for name in model_names:
            overlay_path = overlay_images[name]
            overlay_b64 = self._encode_image(overlay_path)
            overlay_media = self._get_media_type(overlay_path)
            content.append(
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": overlay_media,
                        "data": overlay_b64,
                    },
                }
            )

        # Add text prompt
        content.append({"type": "text", "text": prompt})

        # Call API
        response = self.client.messages.create(
            model=self.model, max_tokens=2048, messages=[{"role": "user", "content": content}]
        )

        # Parse response
        response_text = response.content[0].text

        # Try to extract JSON from response
        try:
            # Look for JSON in the response
            start = response_text.find("{")
            end = response_text.rfind("}") + 1
            if start != -1 and end > start:
                json_str = response_text[start:end]
                result = json.loads(json_str)
            else:
                result = json.loads(response_text)

            return VLMJudgment(
                summary=result.get("summary", "No summary provided"),
                details=result.get("details", []),
                rankings=result.get("rankings", {}),
                model=self.model,
                timestamp=datetime.now().isoformat(),
            )
        except json.JSONDecodeError:
            # Fallback: use raw response
            return VLMJudgment(
                summary=response_text[:200],
                details=[response_text],
                rankings={},
                model=self.model,
                timestamp=datetime.now().isoformat(),
            )

    def _judge_openai(
        self,
        base_image: Path,
        overlay_images: dict[str, Path],
        metrics: Optional[dict[str, dict]],
    ) -> VLMJudgment:
        """Judge using OpenAI GPT-4 Vision."""
        # Build prompt (similar to Anthropic)
        prompt_parts = [
            "You are an expert evaluator of line and junction detection algorithms.",
            "",
            "I will show you:",
            "1. The original image",
        ]

        model_names = list(overlay_images.keys())
        for i, name in enumerate(model_names, start=2):
            prompt_parts.append(
                f"{i}. Overlay from detector '{name}' showing detected lines (blue) and junctions (red)"
            )

        prompt_parts.extend(
            [
                "",
                "Please analyze each detector's performance and provide:",
                "1. A brief summary (2-3 sentences) comparing all detectors",
                "2. Specific observations for each detector (as bullet points)",
                "3. A ranking from best to worst",
                "",
                "Consider:",
                "- Completeness: Are important structural lines detected?",
                "- Precision: Are false positives minimal?",
                "- Junction quality: Are junctions accurately located?",
                "- Aesthetic quality: Does the detection look clean and useful?",
            ]
        )

        if metrics:
            prompt_parts.extend(["", "Quantitative metrics:"])
            for name, m in metrics.items():
                prompt_parts.append(
                    f"- {name}: {m.get('lines_count', 'N/A')} lines, "
                    f"{m.get('junctions_count', 'N/A')} junctions, "
                    f"{m.get('time_s', 'N/A')}s processing time"
                )

        prompt_parts.extend(
            [
                "",
                "Format your response as JSON with this structure:",
                "{",
                '  "summary": "Brief overall assessment",',
                '  "details": ["Observation 1", "Observation 2", ...],',
                '  "rankings": {"model1": 1, "model2": 2, ...}',
                "}",
            ]
        )

        prompt = "\n".join(prompt_parts)

        # Build message content with images
        content = [{"type": "text", "text": prompt}]

        # Add base image
        base_b64 = self._encode_image(base_image)
        base_media = self._get_media_type(base_image)
        content.append(
            {"type": "image_url", "image_url": {"url": f"data:{base_media};base64,{base_b64}"}}
        )

        # Add overlay images
        for name in model_names:
            overlay_path = overlay_images[name]
            overlay_b64 = self._encode_image(overlay_path)
            overlay_media = self._get_media_type(overlay_path)
            content.append(
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:{overlay_media};base64,{overlay_b64}"},
                }
            )

        # Call API
        response = self.client.chat.completions.create(
            model=self.model, messages=[{"role": "user", "content": content}], max_tokens=2048
        )

        # Parse response
        response_text = response.choices[0].message.content

        # Try to extract JSON from response
        try:
            # Look for JSON in the response
            start = response_text.find("{")
            end = response_text.rfind("}") + 1
            if start != -1 and end > start:
                json_str = response_text[start:end]
                result = json.loads(json_str)
            else:
                result = json.loads(response_text)

            return VLMJudgment(
                summary=result.get("summary", "No summary provided"),
                details=result.get("details", []),
                rankings=result.get("rankings", {}),
                model=self.model,
                timestamp=datetime.now().isoformat(),
            )
        except json.JSONDecodeError:
            # Fallback: use raw response
            return VLMJudgment(
                summary=response_text[:200],
                details=[response_text],
                rankings={},
                model=self.model,
                timestamp=datetime.now().isoformat(),
            )

    def to_manifest_format(self, judgment: VLMJudgment) -> dict:
        """Convert VLMJudgment to manifest format."""
        return {
            "summary": judgment.summary,
            "details": judgment.details,
            "model": judgment.model,
            "timestamp": judgment.timestamp,
            "rankings": judgment.rankings or {},
        }

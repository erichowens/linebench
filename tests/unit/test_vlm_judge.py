"""Unit tests for VLM judge functionality."""
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from linebench.vlm_judge import VLMJudge, VLMJudgment


class TestVLMJudge:
    """Test VLM judge initialization and configuration."""

    def test_init_anthropic(self):
        """Test initialization with Anthropic provider."""
        with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}):
            judge = VLMJudge(provider="anthropic")
            assert judge.provider == "anthropic"
            assert judge.model == "claude-3-5-sonnet-20241022"

    def test_init_openai(self):
        """Test initialization with OpenAI provider."""
        with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
            judge = VLMJudge(provider="openai")
            assert judge.provider == "openai"
            assert judge.model == "gpt-4o"

    def test_init_custom_model(self):
        """Test initialization with custom model."""
        with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}):
            judge = VLMJudge(provider="anthropic", model="claude-3-opus-20240229")
            assert judge.model == "claude-3-opus-20240229"

    def test_init_missing_api_key(self):
        """Test that missing API key raises error."""
        with patch.dict("os.environ", {}, clear=True):
            with pytest.raises(ValueError, match="ANTHROPIC_API_KEY not found"):
                VLMJudge(provider="anthropic")

    def test_get_media_type(self):
        """Test media type detection from file extension."""
        with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}):
            judge = VLMJudge(provider="anthropic")
            assert judge._get_media_type(Path("test.jpg")) == "image/jpeg"
            assert judge._get_media_type(Path("test.jpeg")) == "image/jpeg"
            assert judge._get_media_type(Path("test.png")) == "image/png"
            assert judge._get_media_type(Path("test.webp")) == "image/webp"

    def test_to_manifest_format(self):
        """Test conversion of VLMJudgment to manifest format."""
        with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}):
            judge = VLMJudge(provider="anthropic")
            judgment = VLMJudgment(
                summary="Test summary",
                details=["Detail 1", "Detail 2"],
                model="claude-3-5-sonnet-20241022",
                timestamp="2024-01-01T00:00:00",
                rankings={"model1": 1, "model2": 2},
            )
            manifest = judge.to_manifest_format(judgment)
            assert manifest["summary"] == "Test summary"
            assert manifest["details"] == ["Detail 1", "Detail 2"]
            assert manifest["model"] == "claude-3-5-sonnet-20241022"
            assert manifest["timestamp"] == "2024-01-01T00:00:00"
            assert manifest["rankings"] == {"model1": 1, "model2": 2}


class TestVLMJudgment:
    """Test VLMJudgment data structure."""

    def test_judgment_creation(self):
        """Test creating a VLMJudgment."""
        judgment = VLMJudgment(
            summary="Good detection",
            details=["Line quality is high", "Junction accuracy is excellent"],
            model="claude-3-5-sonnet-20241022",
            timestamp="2024-01-01T00:00:00",
            rankings={"lsd": 1, "sold2": 2},
        )
        assert judgment.summary == "Good detection"
        assert len(judgment.details) == 2
        assert judgment.rankings["lsd"] == 1

    def test_judgment_without_rankings(self):
        """Test creating a VLMJudgment without rankings."""
        judgment = VLMJudgment(
            summary="Test",
            details=[],
            model="test-model",
            timestamp="2024-01-01T00:00:00",
        )
        assert judgment.rankings is None

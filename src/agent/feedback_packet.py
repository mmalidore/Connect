from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional


@dataclass
class FeedbackPacket:
    person: str
    time_range: str
    strengths: List[str]
    growth_opportunities: List[str]
    example_behaviors: List[str]
    recommended_feedback_text: str
    anonymous_version: str

    def to_dict(self) -> dict:
        return {
            "person": self.person,
            "time_range": self.time_range,
            "strengths": self.strengths,
            "growth_opportunities": self.growth_opportunities,
            "example_behaviors": self.example_behaviors,
            "recommended_feedback_text": self.recommended_feedback_text,
            "anonymous_version": self.anonymous_version,
        }


class FeedbackPacketGenerator:
    POSITIVE_KEYWORDS = [
        "proactive",
        "collaborat",
        "clear",
        "resolved",
        "delivered",
        "communicat",
        "responsive",
        "reliable",
        "organized",
        "led",
        "supported",
        "improved",
        "coordinat",
        "acted",
        "ownership",
    ]
    GROWTH_KEYWORDS = [
        "need",
        "should",
        "could",
        "improve",
        "opportunity",
        "delay",
        "missed",
        "confusion",
        "clarify",
        "follow up",
        "escalat",
        "refine",
        "better",
        "more",
        "not enough",
    ]
    BEHAVIOR_KEYWORDS = [
        "presented",
        "shared",
        "worked",
        "coordinated",
        "followed up",
        "identified",
        "resolved",
        "supported",
        "reviewed",
        "documented",
        "escalated",
        "led",
        "organized",
        "collaborated",
        "helped",
        "communicated",
    ]

    def generate(self, raw_text: str, person_name: Optional[str] = None) -> FeedbackPacket:
        normalized_text = self._clean_text(raw_text)
        sentences = self._split_sentences(normalized_text)
        strengths = self._extract_strengths(sentences)
        growth = self._extract_growth(sentences)
        examples = self._extract_examples(sentences)
        time_range = self._extract_time_range(normalized_text)
        subject = person_name or "The individual"
        recommended = self._build_recommended_feedback(subject, strengths, growth, examples)
        anonymous = self._build_anonymous_version(recommended, person_name)

        return FeedbackPacket(
            person=person_name or "Unknown",
            time_range=time_range,
            strengths=strengths,
            growth_opportunities=growth,
            example_behaviors=examples,
            recommended_feedback_text=recommended,
            anonymous_version=anonymous,
        )

    def _clean_text(self, text: str) -> str:
        text = text.strip()
        text = re.sub(r"\s+", " ", text)
        return text

    def _split_sentences(self, text: str) -> List[str]:
        parts = re.split(r"(?<=[.!?])\s+", text)
        return [part.strip() for part in parts if part.strip()]

    def _contains_keyword(self, text: str, keywords: Iterable[str]) -> bool:
        lower = text.lower()
        return any(keyword in lower for keyword in keywords)

    def _extract_strengths(self, sentences: List[str]) -> List[str]:
        strengths = [s for s in sentences if self._contains_keyword(s, self.POSITIVE_KEYWORDS)]
        return self._deduplicate(self._limit_items(strengths, 4)) or [
            "Demonstrates strong ownership and reliable follow-through in recent activities."
        ]

    def _extract_growth(self, sentences: List[str]) -> List[str]:
        growth = [s for s in sentences if self._contains_keyword(s, self.GROWTH_KEYWORDS)]
        if growth:
            return self._deduplicate(self._limit_items(growth, 4))

        return [
            "Clarify priorities earlier in the workflow to reduce rework and handoff delays.",
            "Build more explicit next steps for stakeholder follow-up to keep momentum moving."
        ]

    def _extract_examples(self, sentences: List[str]) -> List[str]:
        examples = [s for s in sentences if self._contains_keyword(s, self.BEHAVIOR_KEYWORDS)]
        if examples:
            return self._deduplicate(self._limit_items(examples, 5))
        return [
            "Collaborated across teams to resolve a customer-facing issue.",
            "Proactively flagged follow-up actions and aligned next steps with stakeholders."
        ]

    def _extract_time_range(self, text: str) -> str:
        patterns = [
            r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}\b",
            r"\b\d{4}-\d{2}-\d{2}\b",
            r"\b\d{2}/\d{2}/\d{4}\b",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return f"Based on activity around {match.group(0)}"
        return "Based on recent activity"

    def _build_recommended_feedback(
        self,
        subject: str,
        strengths: List[str],
        growth: List[str],
        examples: List[str],
    ) -> str:
        strengths_text = " ".join([f"Strength: {s}" for s in strengths])
        growth_text = " ".join([f"Growth: {s}" for s in growth])
        examples_text = " ".join([f"Example: {s}" for s in examples[:3]])
        return (
            f"{subject} consistently demonstrates strong execution and collaboration. "
            f"{strengths_text} {growth_text} {examples_text} "
            f"This feedback is intended to help guide improvement and recognize key behaviors."
        ).strip()

    def _build_anonymous_version(self, text: str, person_name: Optional[str]) -> str:
        sanitized = text
        if person_name:
            sanitized = re.sub(re.escape(person_name), "[REDACTED]", sanitized, flags=re.IGNORECASE)
        sanitized = re.sub(r"\b[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,6}\b", "[EMAIL]", sanitized)
        sanitized = re.sub(r"https?://[\w\.-/]+", "[URL]", sanitized)
        sanitized = re.sub(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b", "[PHONE]", sanitized)
        return sanitized

    def _limit_items(self, items: List[str], limit: int) -> List[str]:
        return items[:limit]

    def _deduplicate(self, items: List[str]) -> List[str]:
        seen = set()
        deduped: List[str] = []
        for item in items:
            normalized = item.lower()
            if normalized not in seen:
                seen.add(normalized)
                deduped.append(item)
        return deduped


def load_text_from_file(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")

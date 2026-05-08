from __future__ import annotations

import re
from datetime import datetime
from typing import Any, Dict, List, Optional

from .models import ActivityType, ExtractedRecord, FeedbackData, SourceType
from .utils import chunk_text, safe_iso_date


class ExtractionPipeline:
    ACTIVITY_KEYWORDS: Dict[ActivityType, List[str]] = {
        "Customer Interaction": ["customer", "client", "call", "meeting", "demo", "presentation"],
        "Task Completed": ["completed", "finished", "done", "resolved", "closed"],
        "Issue Resolution": ["issue", "bug", "fix", "root cause", "troubleshoot", "escalated"],
        "ICM Work": ["icm", "investigation", "case", "support ticket", "incident"],
        "Internal Collaboration": ["sync", "collaboration", "team", "internal", "handoff"],
        "Escalation": ["escalation", "escalated", "urgent", "priority", "escalate"],
        "Follow-Up Needed": ["follow up", "next steps", "pending", "waiting on", "requires"],
        "Impact Statement": ["impact", "business impact", "customer impact", "risk", "value"],
        "General Work Activity": ["update", "work", "task", "activity", "note"],
    }

    FEEDBACK_KEYWORDS = ["feedback", "suggestion", "improvement", "complaint", "praise", "input", "request"]
    IMPACT_KEYWORDS = ["impact", "risk", "value", "business impact", "customer impact"]
    FOLLOW_UP_KEYWORDS = ["follow up", "next step", "pending", "action item", "needs", "requires"]
    POSITIVE_FEEDBACK_KEYWORDS = ["praise", "excellent", "great", "well done", "commend", "appreciate"]
    CONSTRUCTIVE_FEEDBACK_KEYWORDS = ["improve", "better", "should", "could", "need", "opportunity"]

    SOURCE_NORMALIZATION: Dict[str, SourceType] = {
        "teams": "Teams Chat",
        "chat": "Teams Chat",
        "email": "Email",
        "icm": "ICM",
        "work item": "Work Item",
        "task": "Work Item",
    }

    def clean_text(self, text: str) -> str:
        normalized = re.sub(r"\s+", " ", text.strip())
        return normalized

    def classify_activity(self, text: str) -> ActivityType:
        lower = text.lower()
        for activity, keywords in self.ACTIVITY_KEYWORDS.items():
            if any(keyword in lower for keyword in keywords):
                return activity
        if any(keyword in lower for keyword in self.FEEDBACK_KEYWORDS):
            return "Feedback Moment"
        return "General Work Activity"

    def summarize_text(self, text: str) -> str:
        chunks = chunk_text(text, chunk_size=600, overlap=120)
        summary_segments: List[str] = []
        for chunk in chunks:
            first_sentence = re.split(r"(?<=[.!?])\s+", chunk.strip())[0]
            summary_segments.append(first_sentence)
        summary = " ".join(summary_segments)
        if len(summary) > 300:
            summary = summary[:297].rstrip() + "..."
        return summary

    def detect_impact(self, text: str) -> Optional[str]:
        lower = text.lower()
        if any(keyword in lower for keyword in self.IMPACT_KEYWORDS):
            match = re.search(r"(?:impact|risk|value|customer impact|business impact)[^\n.?!]*", text, re.IGNORECASE)
            return match.group(0).strip() if match else self.summarize_text(text)
        return None

    def detect_follow_up(self, text: str) -> Optional[str]:
        lower = text.lower()
        if any(keyword in lower for keyword in self.FOLLOW_UP_KEYWORDS):
            match = re.search(r"(?:follow up|next step|pending|action item|requires)[^\n.?!]*", text, re.IGNORECASE)
            return match.group(0).strip() if match else self.summarize_text(text)
        return None

    def extract_feedback(self, text: str) -> FeedbackData:
        lower = text.lower()
        if not any(keyword in lower for keyword in self.FEEDBACK_KEYWORDS):
            return FeedbackData(
                type=None,
                strengths_observed=None,
                areas_for_growth=None,
                example_behavior=None,
                recommended_feedback_text=None,
            )

        feedback_type = self._detect_feedback_type(text)
        strengths = self._extract_strengths_from_feedback(text)
        growth = self._extract_growth_from_feedback(text)
        example = self._extract_example_behavior(text)
        recommended = self._generate_recommended_feedback_text(strengths, growth, example)

        return FeedbackData(
            type=feedback_type,
            strengths_observed=strengths,
            areas_for_growth=growth,
            example_behavior=example,
            recommended_feedback_text=recommended,
        )

    def _detect_feedback_type(self, text: str) -> Optional[str]:
        lower = text.lower()
        if any(keyword in lower for keyword in self.POSITIVE_FEEDBACK_KEYWORDS):
            return "Positive"
        if any(keyword in lower for keyword in self.CONSTRUCTIVE_FEEDBACK_KEYWORDS):
            return "Constructive"
        return None

    def _extract_strengths_from_feedback(self, text: str) -> Optional[str]:
        lower = text.lower()
        if "strength" in lower or any(kw in lower for kw in self.POSITIVE_FEEDBACK_KEYWORDS):
            match = re.search(r"(?:strength|commend|praise)[^\n.?!]*", text, re.IGNORECASE)
            return match.group(0).strip() if match else self.summarize_text(text)
        return None

    def _extract_growth_from_feedback(self, text: str) -> Optional[str]:
        lower = text.lower()
        if "improve" in lower or any(kw in lower for kw in self.CONSTRUCTIVE_FEEDBACK_KEYWORDS):
            match = re.search(r"(?:improve|better|should|could)[^\n.?!]*", text, re.IGNORECASE)
            return match.group(0).strip() if match else self.summarize_text(text)
        return None

    def _extract_example_behavior(self, text: str) -> Optional[str]:
        sentences = self._split_sentences(text)
        for sentence in sentences:
            if any(kw in sentence.lower() for kw in self.BEHAVIOR_KEYWORDS):
                return sentence.strip()
        return None

    def _generate_recommended_feedback_text(self, strengths: Optional[str], growth: Optional[str], example: Optional[str]) -> Optional[str]:
        parts = []
        if strengths:
            parts.append(f"Strength observed: {strengths}")
        if growth:
            parts.append(f"Area for growth: {growth}")
        if example:
            parts.append(f"Example behavior: {example}")
        if parts:
            return ". ".join(parts) + "."
        return None

    def _split_sentences(self, text: str) -> List[str]:
        return re.split(r"(?<=[.!?])\s+", text)

    def normalize_source(self, source: str) -> SourceType:
        normalized = source.strip().lower()
        for key, mapped in self.SOURCE_NORMALIZATION.items():
            if key in normalized:
                return mapped
        return "Other"

    def extract_structured_data(self, item: Any) -> ExtractedRecord:
        text = self.clean_text(item.text)
        date = safe_iso_date(item.timestamp)
        activity_type = self.classify_activity(text)
        summary = self.summarize_text(text)
        impact = self.detect_impact(text)
        follow_up = self.detect_follow_up(text)
        feedback = self.extract_feedback(text)
        source = self.normalize_source(item.source)

        return ExtractedRecord(
            id=item.id,
            date=date,
            activity_type=activity_type,
            summary=summary,
            impact=impact,
            follow_up=follow_up,
            source=source,
            link_to_original=item.link_to_original,
            feedback=feedback,
        )

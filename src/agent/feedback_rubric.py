from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Set
from enum import Enum


class FeedbackType(Enum):
    POSITIVE = "positive"
    CONSTRUCTIVE = "constructive"


class BehaviorDimension(Enum):
    COMMUNICATION = "communication"
    LEADERSHIP = "leadership"
    TECHNICAL_SKILLS = "technical_skills"
    COLLABORATION = "collaboration"
    PROBLEM_SOLVING = "problem_solving"
    INNOVATION = "innovation"
    RELIABILITY = "reliability"
    ADAPTABILITY = "adaptability"


@dataclass
class BehaviorSignal:
    """Represents a signal of positive or constructive behavior."""
    dimension: BehaviorDimension
    feedback_type: FeedbackType
    keywords: Set[str]
    weight: float = 1.0  # Importance weight for this signal


@dataclass
class RubricConfig:
    """Configuration for the feedback rubric."""
    dimensions: List[BehaviorDimension]
    signals: List[BehaviorSignal]
    min_confidence_threshold: float = 0.3
    max_signals_per_dimension: int = 3


@dataclass
class DimensionScore:
    """Score for a specific behavior dimension."""
    dimension: BehaviorDimension
    positive_signals: int
    constructive_signals: int
    confidence: float
    examples: List[str]


@dataclass
class RubricEvaluation:
    """Complete rubric evaluation result."""
    overall_score: float
    dimension_scores: Dict[BehaviorDimension, DimensionScore]
    dominant_dimensions: List[BehaviorDimension]
    feedback_type: FeedbackType
    confidence: float


class FeedbackRubric:
    """
    Behavior-based feedback rubric for evaluating feedback content.

    This rubric analyzes text to identify behavioral signals across multiple
    dimensions and provides structured evaluation of feedback quality.
    """

    def __init__(self, config: Optional[RubricConfig] = None):
        self.config = config or self._create_default_config()

    def _create_default_config(self) -> RubricConfig:
        """Create the default rubric configuration with common behavioral signals."""
        signals = [
            # Communication signals
            BehaviorSignal(BehaviorDimension.COMMUNICATION, FeedbackType.POSITIVE,
                         {"clear", "concise", "articulate", "well-explained", "good listener"}),
            BehaviorSignal(BehaviorDimension.COMMUNICATION, FeedbackType.CONSTRUCTIVE,
                         {"unclear", "verbose", "confusing", "poor listener", "miscommunication"}),

            # Leadership signals
            BehaviorSignal(BehaviorDimension.LEADERSHIP, FeedbackType.POSITIVE,
                         {"leads", "mentors", "guides", "inspires", "takes initiative"}),
            BehaviorSignal(BehaviorDimension.LEADERSHIP, FeedbackType.CONSTRUCTIVE,
                         {"micromanages", "indecisive", "lacks direction", "avoids responsibility"}),

            # Technical skills signals
            BehaviorSignal(BehaviorDimension.TECHNICAL_SKILLS, FeedbackType.POSITIVE,
                         {"expert", "skilled", "knowledgeable", "innovative solution", "technical depth"}),
            BehaviorSignal(BehaviorDimension.TECHNICAL_SKILLS, FeedbackType.CONSTRUCTIVE,
                         {"outdated knowledge", "technical debt", "poor code quality", "lacks expertise"}),

            # Collaboration signals
            BehaviorSignal(BehaviorDimension.COLLABORATION, FeedbackType.POSITIVE,
                         {"team player", "helpful", "supports others", "collaborative", "inclusive"}),
            BehaviorSignal(BehaviorDimension.COLLABORATION, FeedbackType.CONSTRUCTIVE,
                         {"siloed", "uncooperative", "disruptive", "excludes others"}),

            # Problem solving signals
            BehaviorSignal(BehaviorDimension.PROBLEM_SOLVING, FeedbackType.POSITIVE,
                         {"creative solution", "analytical", "troubleshooting", "problem solver"}),
            BehaviorSignal(BehaviorDimension.PROBLEM_SOLVING, FeedbackType.CONSTRUCTIVE,
                         {"avoids problems", "poor judgment", "misses obvious issues"}),

            # Innovation signals
            BehaviorSignal(BehaviorDimension.INNOVATION, FeedbackType.POSITIVE,
                         {"innovative", "creative", "forward-thinking", "improves processes"}),
            BehaviorSignal(BehaviorDimension.INNOVATION, FeedbackType.CONSTRUCTIVE,
                         {"resists change", "stuck in old ways", "lacks creativity"}),

            # Reliability signals
            BehaviorSignal(BehaviorDimension.RELIABILITY, FeedbackType.POSITIVE,
                         {"reliable", "dependable", "meets deadlines", "follows through"}),
            BehaviorSignal(BehaviorDimension.RELIABILITY, FeedbackType.CONSTRUCTIVE,
                         {"misses deadlines", "unreliable", "inconsistent", "drops ball"}),

            # Adaptability signals
            BehaviorSignal(BehaviorDimension.ADAPTABILITY, FeedbackType.POSITIVE,
                         {"flexible", "adapts quickly", "handles change well", "learns fast"}),
            BehaviorSignal(BehaviorDimension.ADAPTABILITY, FeedbackType.CONSTRUCTIVE,
                         {"resists change", "rigid", "slow to adapt", "uncomfortable with ambiguity"}),
        ]

        return RubricConfig(
            dimensions=[d for d in BehaviorDimension],
            signals=signals,
            min_confidence_threshold=0.3,
            max_signals_per_dimension=3
        )

    def evaluate_feedback(self, text: str) -> RubricEvaluation:
        """
        Evaluate feedback text using the behavior rubric.

        Args:
            text: The feedback text to evaluate

        Returns:
            Complete rubric evaluation with scores and insights
        """
        text_lower = text.lower()
        dimension_scores = {}

        # Evaluate each dimension
        for dimension in self.config.dimensions:
            dimension_signals = [s for s in self.config.signals if s.dimension == dimension]
            positive_count = 0
            constructive_count = 0
            examples = []

            for signal in dimension_signals:
                matches = sum(1 for keyword in signal.keywords if keyword in text_lower)
                if matches > 0:
                    if signal.feedback_type == FeedbackType.POSITIVE:
                        positive_count += matches
                    else:
                        constructive_count += matches

                    # Add example if we found matches
                    example_keywords = [k for k in signal.keywords if k in text_lower]
                    if example_keywords:
                        examples.append(f"{signal.feedback_type.value}: {', '.join(example_keywords[:2])}")

            # Calculate confidence based on signal strength
            total_signals = positive_count + constructive_count
            confidence = min(total_signals / self.config.max_signals_per_dimension, 1.0)

            if confidence >= self.config.min_confidence_threshold:
                dimension_scores[dimension] = DimensionScore(
                    dimension=dimension,
                    positive_signals=positive_count,
                    constructive_signals=constructive_count,
                    confidence=confidence,
                    examples=examples[:self.config.max_signals_per_dimension]
                )

        # Determine overall feedback type and score
        total_positive = sum(ds.positive_signals for ds in dimension_scores.values())
        total_constructive = sum(ds.constructive_signals for ds in dimension_scores.values())

        if total_positive > total_constructive:
            feedback_type = FeedbackType.POSITIVE
            overall_score = total_positive / max(total_positive + total_constructive, 1)
        else:
            feedback_type = FeedbackType.CONSTRUCTIVE
            overall_score = total_constructive / max(total_positive + total_constructive, 1)

        # Find dominant dimensions
        dominant_dimensions = sorted(
            dimension_scores.keys(),
            key=lambda d: dimension_scores[d].positive_signals + dimension_scores[d].constructive_signals,
            reverse=True
        )[:3]

        # Overall confidence
        avg_confidence = sum(ds.confidence for ds in dimension_scores.values()) / max(len(dimension_scores), 1)

        return RubricEvaluation(
            overall_score=overall_score,
            dimension_scores=dimension_scores,
            dominant_dimensions=dominant_dimensions,
            feedback_type=feedback_type,
            confidence=avg_confidence
        )

    def get_rubric_summary(self, evaluation: RubricEvaluation) -> Dict[str, any]:
        """Get a summary of the rubric evaluation for reporting."""
        return {
            "feedback_type": evaluation.feedback_type.value,
            "overall_score": round(evaluation.overall_score, 2),
            "confidence": round(evaluation.confidence, 2),
            "dominant_dimensions": [d.value for d in evaluation.dominant_dimensions],
            "dimension_breakdown": {
                ds.dimension.value: {
                    "positive_signals": ds.positive_signals,
                    "constructive_signals": ds.constructive_signals,
                    "confidence": round(ds.confidence, 2),
                    "examples": ds.examples
                }
                for ds in evaluation.dimension_scores.values()
            }
        }
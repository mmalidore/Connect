from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple
import re
from datetime import datetime


@dataclass
class StrengthPattern:
    """Represents a clustered strength pattern."""
    theme: str
    keywords: Set[str]
    frequency: int
    confidence: float
    examples: List[str]
    last_seen: datetime


@dataclass
class StrengthCluster:
    """A cluster of related strengths."""
    cluster_id: str
    primary_theme: str
    strength_patterns: List[StrengthPattern]
    total_frequency: int
    average_confidence: float
    representative_examples: List[str]


@dataclass
class ClusteringConfig:
    """Configuration for strength clustering."""
    min_cluster_size: int = 2
    max_clusters: int = 10
    similarity_threshold: float = 0.6
    min_pattern_frequency: int = 1
    theme_keywords: Dict[str, Set[str]] = None

    def __post_init__(self):
        if self.theme_keywords is None:
            self.theme_keywords = {
                "leadership": {"leads", "mentors", "guides", "inspires", "takes initiative", "visionary"},
                "communication": {"clear", "concise", "articulate", "well-explained", "good listener", "persuasive"},
                "technical": {"expert", "skilled", "knowledgeable", "innovative solution", "technical depth", "architect"},
                "collaboration": {"team player", "helpful", "supports others", "collaborative", "inclusive", "bridge-builder"},
                "problem_solving": {"creative solution", "analytical", "troubleshooting", "problem solver", "strategic"},
                "reliability": {"reliable", "dependable", "meets deadlines", "follows through", "consistent"},
                "adaptability": {"flexible", "adapts quickly", "handles change well", "learns fast", "resilient"},
                "innovation": {"innovative", "creative", "forward-thinking", "improves processes", "disruptive"},
            }


class StrengthClustering:
    """
    Aggregates and clusters strengths from feedback packets to identify patterns.

    This module analyzes multiple feedback packets to find common themes,
    rank strengths by frequency and confidence, and provide insights into
    collective feedback patterns.
    """

    def __init__(self, config: Optional[ClusteringConfig] = None):
        self.config = config or ClusteringConfig()
        self.strength_patterns: Dict[str, StrengthPattern] = {}
        self.clusters: Dict[str, StrengthCluster] = {}

    def add_feedback_packet(self, packet_data: Dict[str, any]) -> None:
        """
        Add a feedback packet to the clustering analysis.

        Args:
            packet_data: Dictionary containing feedback packet data
        """
        strengths_text = packet_data.get("strengths", "")
        if not strengths_text:
            return

        # Extract keywords from strengths text
        keywords = self._extract_keywords(strengths_text)
        if not keywords:
            return

        # Update existing patterns or create new ones
        now = datetime.now()
        for keyword in keywords:
            if keyword in self.strength_patterns:
                pattern = self.strength_patterns[keyword]
                pattern.frequency += 1
                pattern.last_seen = now
                if len(pattern.examples) < 3:  # Keep up to 3 examples
                    pattern.examples.append(strengths_text[:100] + "...")
            else:
                self.strength_patterns[keyword] = StrengthPattern(
                    theme=self._classify_theme(keyword),
                    keywords={keyword},
                    frequency=1,
                    confidence=self._calculate_confidence(keyword),
                    examples=[strengths_text[:100] + "..."],
                    last_seen=now
                )

    def _extract_keywords(self, text: str) -> Set[str]:
        """Extract relevant keywords from strengths text."""
        text_lower = text.lower()

        # Split into words and filter
        words = re.findall(r'\b\w+\b', text_lower)
        keywords = set()

        for word in words:
            if len(word) > 3:  # Skip very short words
                # Check if word matches any theme keywords
                for theme, theme_words in self.config.theme_keywords.items():
                    if word in theme_words:
                        keywords.add(word)

        return keywords

    def _classify_theme(self, keyword: str) -> str:
        """Classify a keyword into a theme."""
        for theme, keywords in self.config.theme_keywords.items():
            if keyword in keywords:
                return theme
        return "general"

    def _calculate_confidence(self, keyword: str) -> float:
        """Calculate confidence score for a keyword based on theme match strength."""
        # Simple confidence based on whether it's in our known theme keywords
        for theme_keywords in self.config.theme_keywords.values():
            if keyword in theme_keywords:
                return 0.8  # High confidence for known keywords
        return 0.4  # Lower confidence for unknown keywords

    def generate_clusters(self) -> List[StrengthCluster]:
        """
        Generate clusters from accumulated strength patterns.

        Returns:
            List of strength clusters sorted by total frequency
        """
        # Group patterns by theme
        theme_groups = defaultdict(list)
        for pattern in self.strength_patterns.values():
            if pattern.frequency >= self.config.min_pattern_frequency:
                theme_groups[pattern.theme].append(pattern)

        clusters = []
        cluster_id = 0

        for theme, patterns in theme_groups.items():
            if len(patterns) >= self.config.min_cluster_size:
                # Create cluster for this theme
                total_freq = sum(p.frequency for p in patterns)
                avg_confidence = sum(p.confidence * p.frequency for p in patterns) / total_freq

                # Get representative examples
                all_examples = []
                for pattern in patterns:
                    all_examples.extend(pattern.examples)
                representative_examples = list(set(all_examples))[:5]  # Unique examples, max 5

                cluster = StrengthCluster(
                    cluster_id=f"cluster_{cluster_id}",
                    primary_theme=theme,
                    strength_patterns=patterns,
                    total_frequency=total_freq,
                    average_confidence=avg_confidence,
                    representative_examples=representative_examples
                )

                clusters.append(cluster)
                cluster_id += 1

        # Sort clusters by total frequency
        clusters.sort(key=lambda c: c.total_frequency, reverse=True)

        # Limit to max clusters
        self.clusters = {c.cluster_id: c for c in clusters[:self.config.max_clusters]}

        return list(self.clusters.values())

    def get_top_strengths(self, limit: int = 10) -> List[Tuple[str, int]]:
        """
        Get the most frequent individual strengths.

        Returns:
            List of (keyword, frequency) tuples sorted by frequency
        """
        strength_counts = Counter()
        for pattern in self.strength_patterns.values():
            for keyword in pattern.keywords:
                strength_counts[keyword] += pattern.frequency

        return strength_counts.most_common(limit)

    def get_theme_summary(self) -> Dict[str, Dict[str, any]]:
        """
        Get a summary of strengths by theme.

        Returns:
            Dictionary mapping themes to summary statistics
        """
        theme_stats = defaultdict(lambda: {
            "total_frequency": 0,
            "pattern_count": 0,
            "average_confidence": 0.0,
            "top_keywords": []
        })

        for pattern in self.strength_patterns.values():
            theme = pattern.theme
            stats = theme_stats[theme]
            stats["total_frequency"] += pattern.frequency
            stats["pattern_count"] += 1

        # Calculate averages and top keywords
        for theme, stats in theme_stats.items():
            if stats["pattern_count"] > 0:
                # Get patterns for this theme
                theme_patterns = [p for p in self.strength_patterns.values() if p.theme == theme]
                total_weighted_confidence = sum(p.confidence * p.frequency for p in theme_patterns)
                stats["average_confidence"] = total_weighted_confidence / stats["total_frequency"]

                # Top keywords by frequency
                keyword_counts = Counter()
                for pattern in theme_patterns:
                    for keyword in pattern.keywords:
                        keyword_counts[keyword] += pattern.frequency
                stats["top_keywords"] = [k for k, _ in keyword_counts.most_common(5)]

        return dict(theme_stats)

    def get_clustering_report(self) -> Dict[str, any]:
        """Generate a comprehensive clustering report."""
        clusters = self.generate_clusters()
        top_strengths = self.get_top_strengths()
        theme_summary = self.get_theme_summary()

        return {
            "total_patterns": len(self.strength_patterns),
            "total_clusters": len(clusters),
            "top_individual_strengths": [{"keyword": k, "frequency": f} for k, f in top_strengths],
            "clusters": [
                {
                    "id": c.cluster_id,
                    "theme": c.primary_theme,
                    "total_frequency": c.total_frequency,
                    "average_confidence": round(c.average_confidence, 2),
                    "pattern_count": len(c.strength_patterns),
                    "examples": c.representative_examples
                }
                for c in clusters
            ],
            "theme_summary": theme_summary,
            "generated_at": datetime.now().isoformat()
        }
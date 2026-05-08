import pytest
from ..agent.strength_clustering import StrengthClustering, ClusteringConfig


@pytest.fixture
def clustering():
    return StrengthClustering()


@pytest.fixture
def sample_packets():
    return [
        {
            "id": "packet-1",
            "strengths": "Alice is an excellent communicator and strong leader"
        },
        {
            "id": "packet-2",
            "strengths": "Alice demonstrates clear communication and takes initiative"
        },
        {
            "id": "packet-3",
            "strengths": "Alice is innovative, great technical skills, and reliable"
        },
        {
            "id": "packet-4",
            "strengths": "Alice leads effectively and adapts quickly to changes"
        }
    ]


def test_add_feedback_packet(clustering, sample_packets):
    clustering.add_feedback_packet(sample_packets[0])

    assert len(clustering.strength_patterns) > 0


def test_multiple_packets(clustering, sample_packets):
    for packet in sample_packets:
        clustering.add_feedback_packet(packet)

    assert len(clustering.strength_patterns) > 0


def test_generate_clusters(clustering, sample_packets):
    for packet in sample_packets:
        clustering.add_feedback_packet(packet)

    clusters = clustering.generate_clusters()

    assert len(clusters) > 0
    for cluster in clusters:
        assert cluster.cluster_id is not None
        assert cluster.primary_theme is not None
        assert cluster.total_frequency > 0


def test_top_strengths(clustering, sample_packets):
    for packet in sample_packets:
        clustering.add_feedback_packet(packet)

    top_strengths = clustering.get_top_strengths(limit=5)

    assert len(top_strengths) > 0
    # Check format: list of (keyword, frequency) tuples
    for keyword, frequency in top_strengths:
        assert isinstance(keyword, str)
        assert isinstance(frequency, int)
        assert frequency > 0


def test_theme_summary(clustering, sample_packets):
    for packet in sample_packets:
        clustering.add_feedback_packet(packet)

    summary = clustering.get_theme_summary()

    assert isinstance(summary, dict)
    for theme, stats in summary.items():
        assert "total_frequency" in stats
        assert "pattern_count" in stats
        assert "average_confidence" in stats
        assert "top_keywords" in stats


def test_clustering_report(clustering, sample_packets):
    for packet in sample_packets:
        clustering.add_feedback_packet(packet)

    report = clustering.get_clustering_report()

    assert "total_patterns" in report
    assert "total_clusters" in report
    assert "top_individual_strengths" in report
    assert "clusters" in report
    assert "theme_summary" in report
    assert "generated_at" in report


def test_empty_clustering(clustering):
    clusters = clustering.generate_clusters()

    # Should handle empty state gracefully
    assert isinstance(clusters, list)
    assert len(clusters) == 0


def test_custom_config():
    config = ClusteringConfig(
        min_cluster_size=1,
        max_clusters=5,
        similarity_threshold=0.5
    )
    clustering = StrengthClustering(config=config)

    # Should use custom config
    assert clustering.config.min_cluster_size == 1
    assert clustering.config.max_clusters == 5


def test_keyword_extraction(clustering):
    packet = {
        "strengths": "Alice is very clear in her communication and leads the team well"
    }
    clustering.add_feedback_packet(packet)

    # Should extract keywords
    assert len(clustering.strength_patterns) > 0

    # Should identify known theme keywords
    keywords = set(clustering.strength_patterns.keys())
    assert any(k in keywords for k in ["clear", "leads"])  # Or similar keywords
import pytest
from ..agent.feedback_rubric import FeedbackRubric, FeedbackType, BehaviorDimension, RubricEvaluation


@pytest.fixture
def rubric():
    return FeedbackRubric()


def test_rubric_positive_feedback(rubric):
    text = "Alice is an excellent communicator. She's a strong leader and very innovative."
    evaluation = rubric.evaluate_feedback(text)

    assert evaluation.feedback_type == FeedbackType.POSITIVE
    assert evaluation.overall_score > 0.5
    assert evaluation.confidence > 0
    assert len(evaluation.dominant_dimensions) > 0


def test_rubric_constructive_feedback(rubric):
    text = "Bob needs to improve his communication. He's indecisive and lacks clarity."
    evaluation = rubric.evaluate_feedback(text)

    assert evaluation.feedback_type == FeedbackType.CONSTRUCTIVE
    assert len(evaluation.dominant_dimensions) > 0


def test_rubric_mixed_feedback(rubric):
    text = "Alice is a strong problem solver but could improve her time management."
    evaluation = rubric.evaluate_feedback(text)

    assert evaluation.dimension_scores is not None
    assert len(evaluation.dimension_scores) > 0


def test_rubric_summary(rubric, sample_text_for_extraction):
    evaluation = rubric.evaluate_feedback(sample_text_for_extraction)
    summary = rubric.get_rubric_summary(evaluation)

    assert "feedback_type" in summary
    assert "overall_score" in summary
    assert "confidence" in summary
    assert "dominant_dimensions" in summary
    assert "dimension_breakdown" in summary


def test_dimension_identification(rubric):
    text = "Great technical expertise and strong collaboration with the team"
    evaluation = rubric.evaluate_feedback(text)

    # Should identify technical and collaboration dimensions
    dimension_names = {d.value for d in evaluation.dimension_scores.keys()}
    assert "technical_skills" in dimension_names or "collaboration" in dimension_names


def test_signal_detection(rubric):
    text = "The leader mentors junior team members and takes initiative"
    evaluation = rubric.evaluate_feedback(text)

    # Leadership dimension should be detected
    leadership_dim = BehaviorDimension.LEADERSHIP
    if leadership_dim in evaluation.dimension_scores:
        score = evaluation.dimension_scores[leadership_dim]
        assert score.positive_signals > 0


def test_confidence_calculation(rubric):
    weak_text = "ok"  # Minimal content
    weak_eval = rubric.evaluate_feedback(weak_text)

    strong_text = "Excellent communicator, strong leader, innovative problem solver, reliable team player"
    strong_eval = rubric.evaluate_feedback(strong_text)

    # Strong text should have higher confidence
    assert strong_eval.confidence >= weak_eval.confidence
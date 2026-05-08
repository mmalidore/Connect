from src.agent.feedback_packet import FeedbackPacketGenerator


def test_feedback_packet_generates_strengths_and_growth() -> None:
    raw_text = (
        "The team member coordinated with the support team to resolve the database incident "
        "and communicated updates clearly to stakeholders. They requested a follow-up on deployment readiness "
        "and documented the next steps. The client praised the responsive troubleshooting, but there is opportunity "
        "to improve the clarity of handoff notes for cross-functional partners."
    )
    generator = FeedbackPacketGenerator()
    packet = generator.generate(raw_text=raw_text)

    assert packet.person == "Unknown"
    assert packet.time_range == "Based on recent activity"
    assert len(packet.strengths) >= 1
    assert len(packet.growth_opportunities) >= 1
    assert len(packet.example_behaviors) >= 1
    assert "feedback" in packet.recommended_feedback_text.lower()
    assert packet.anonymous_version != ""


def test_feedback_packet_for_other_replaces_person_name() -> None:
    raw_text = "Jordan led the review session and provided clear next steps for the team."
    generator = FeedbackPacketGenerator()
    packet = generator.generate(raw_text=raw_text, person_name="Jordan")

    assert packet.person == "Jordan"
    assert "Jordan" not in packet.anonymous_version
    assert "[REDACTED]" in packet.anonymous_version

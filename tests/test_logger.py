import os
import tempfile

from src.agent.logger import ProcessLogger
from src.agent.models import SummaryRecord


def test_logger_marks_processed_and_persists() -> None:
    with tempfile.TemporaryDirectory() as temp_dir:
        processed_path = os.path.join(temp_dir, "processed.json")
        summary_path = os.path.join(temp_dir, "summary.json")

        logger = ProcessLogger(processed_log_path=processed_path, summary_log_path=summary_path)
        assert not logger.has_processed("item-1")

        logger.mark_processed("item-1", {"tracker_success": True, "tracker_message": "ok"})
        assert logger.has_processed("item-1")
        assert "item-1" in logger.get_processed_ids()

        summary = SummaryRecord(period="daily-2026-05-07", generated_at="2026-05-07T18:00:00Z", summary="test", item_count=1)
        logger.log_summary(summary)

        with open(summary_path, "r", encoding="utf-8") as handle:
            data = handle.read()
        assert "daily-2026-05-07" in data

from __future__ import annotations

import argparse
import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .agentry_stub import AgentrySnapshotSource
from .config import load_config
from .extractor import ExtractionPipeline
from .feedback_packet import FeedbackPacketGenerator
from .logger import ProcessLogger
from .models import ExtractedRecord
from .summary import SummaryGenerator
from .tracker import create_tracker_writer


class ConnectAgent:
    def __init__(self, config_path: str = "config.json") -> None:
        self.config = load_config(config_path)
        self.logger = ProcessLogger(
            processed_log_path=self.config.processed_log_path,
            summary_log_path=self.config.summary_log_path,
        )
        self.source = AgentrySnapshotSource(self.config.agentry_snapshot_path)
        self.extractor = ExtractionPipeline()
        self.tracker = create_tracker_writer(self.config)
        self.summary_generator = SummaryGenerator()
        self.feedback_generator = FeedbackPacketGenerator()

    async def run_once(self) -> None:
        items = self.source.fetch_items()
        processed: List[ExtractedRecord] = []

        for item in items:
            if self.logger.has_processed(item.id):
                continue
            record = self.extractor.extract_structured_data(item)
            tracker_result = self.tracker.write(record.to_dict())
            metadata = {
                "tracker_success": tracker_result.success,
                "tracker_message": tracker_result.message,
            }
            self.logger.mark_processed(item.id, metadata)
            processed.append(record)

        if processed:
            daily = self.summary_generator.generate_daily_summary(processed)
            self.logger.log_summary(daily)
            weekly = self.summary_generator.generate_weekly_summary(processed)
            self.logger.log_summary(weekly)
            print("Generated summary records:")
            print(json.dumps(daily.__dict__, indent=2))
            print(json.dumps(weekly.__dict__, indent=2))
        else:
            print("No new items to process.")

    async def run_daemon(self, poll_seconds: int = 60) -> None:
        while True:
            await self.run_once()
            print(f"Sleeping for {poll_seconds} seconds...")
            await asyncio.sleep(poll_seconds)

    def generate_peer_feedback_packet(self, text: str, output_file: Optional[str] = None, export_word: bool = False) -> None:
        packet = self.feedback_generator.generate(raw_text=text)
        payload = packet.to_dict()
        if output_file:
            Path(output_file).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"Feedback packet written to {output_file}")
        else:
            print(json.dumps(payload, indent=2, ensure_ascii=False))

        if export_word:
            try:
                from ..service.word_export import export_to_word
                word_file = export_to_word(packet, data_type="feedback_packet")
                print(f"Word document created: {word_file}")
            except ImportError:
                print("Warning: python-docx not installed. Install with: pip install python-docx")
            except Exception as e:
                print(f"Warning: Failed to export to Word: {e}")

    def generate_feedback_for_other(self, text: str, person_name: str, output_file: Optional[str] = None, export_word: bool = False) -> None:
        packet = self.feedback_generator.generate(raw_text=text, person_name=person_name)
        payload = packet.to_dict()
        if output_file:
            Path(output_file).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"Feedback packet written to {output_file}")
        else:
            print(json.dumps(payload, indent=2, ensure_ascii=False))

        if export_word:
            try:
                from ..service.word_export import export_to_word
                word_file = export_to_word(packet, data_type="feedback_packet")
                print(f"Word document created: {word_file}")
            except ImportError:
                print("Warning: python-docx not installed. Install with: pip install python-docx")
            except Exception as e:
                print(f"Warning: Failed to export to Word: {e}")

    def process_batch_directory(self, batch_dir: str, output_dir: Optional[str] = None, export_word: bool = False) -> None:
        """Process all text files in a directory for feedback packet generation."""
        batch_path = Path(batch_dir)
        if not batch_path.exists() or not batch_path.is_dir():
            raise ValueError(f"Batch directory {batch_dir} does not exist or is not a directory")

        output_path = Path(output_dir) if output_dir else batch_path / "output"
        output_path.mkdir(exist_ok=True)

        processed_count = 0
        for file_path in batch_path.glob("*.txt"):
            if file_path.is_file():
                try:
                    raw_text = file_path.read_text(encoding="utf-8")
                    packet = self.feedback_generator.generate(raw_text=raw_text)

                    output_file = output_path / f"{file_path.stem}_packet.json"
                    output_file.write_text(
                        json.dumps(packet.to_dict(), indent=2, ensure_ascii=False),
                        encoding="utf-8"
                    )
                    print(f"Processed {file_path.name} -> {output_file.name}")

                    if export_word:
                        try:
                            from ..service.word_export import export_to_word
                            word_file = export_to_word(packet, data_type="feedback_packet")
                            print(f"Word document created: {word_file}")
                        except ImportError:
                            print("Warning: python-docx not installed. Install with: pip install python-docx")
                        except Exception as e:
                            print(f"Warning: Failed to export {file_path.name} to Word: {e}")

                    processed_count += 1
                except Exception as e:
                    print(f"Error processing {file_path.name}: {e}")

        print(f"Batch processing complete. Processed {processed_count} files.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Connect extraction agent loop")
    parser.add_argument("--run-once", action="store_true", help="Run one pass of the agent")
    parser.add_argument("--daemon", action="store_true", help="Run continuously")
    parser.add_argument("--poll", type=int, default=60, help="Poll interval in seconds for daemon mode")
    parser.add_argument("--config", type=str, default="config.json", help="Path to the agent config file")
    parser.add_argument("--peer-feedback", action="store_true", help="Generate a feedback packet from raw text")
    parser.add_argument("--feedback-for-other", action="store_true", help="Generate feedback about another person")
    parser.add_argument("--person-name", type=str, help="Name of the person for feedback-for-other mode")
    parser.add_argument("--input-file", type=str, help="Path to raw text input for feedback modes")
    parser.add_argument("--output-file", type=str, help="Optional JSON output path for feedback packet")
    parser.add_argument("--batch-dir", type=str, help="Directory containing text files to process in batch mode")
    parser.add_argument("--batch-output-dir", type=str, help="Output directory for batch processing results")
    parser.add_argument("--export-word", action="store_true", help="Export results to Microsoft Word documents")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    agent = ConnectAgent(config_path=args.config)

    if args.batch_dir:
        agent.process_batch_directory(args.batch_dir, args.batch_output_dir, args.export_word)
        return

    if args.peer_feedback or args.feedback_for_other:
        if not args.input_file:
            raise ValueError("--input-file is required for feedback packet generation.")
        raw_text = Path(args.input_file).read_text(encoding="utf-8")
        if args.feedback_for_other:
            if not args.person_name:
                raise ValueError("--person-name is required when generating feedback for another person.")
            agent.generate_feedback_for_other(raw_text, args.person_name, output_file=args.output_file, export_word=args.export_word)
        else:
            agent.generate_peer_feedback_packet(raw_text, output_file=args.output_file, export_word=args.export_word)
        return

    if args.daemon:
        asyncio.run(agent.run_daemon(poll_seconds=args.poll))
    else:
        asyncio.run(agent.run_once())


if __name__ == "__main__":
    main()

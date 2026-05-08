from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import Depends, FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .auth import User, get_auth_dependency
from ..agent.config import load_config
from ..agent.extractor import ExtractionPipeline
from ..agent.feedback_packet import FeedbackPacketGenerator
from ..agent.loop import ConnectAgent
from ..agent.models import ExtractedRecord, FeedbackPacket
from .word_export import WordExporter, export_to_word
from .notify import NotificationService, notify_feedback, notify_batch_complete, notify_custom, test_notifications


# Pydantic models for API
class FeedbackPacketRequest(BaseModel):
    text: str = Field(..., description="Raw text to analyze for feedback")
    person_name: Optional[str] = Field(None, description="Name of person for feedback-for-others mode")


class FeedbackPacketResponse(BaseModel):
    packet: Dict[str, Any] = Field(..., description="Generated feedback packet")


class ActivityExtractionRequest(BaseModel):
    text: str = Field(..., description="Raw text to extract activities from")
    source: str = Field("Other", description="Source type: Teams Chat, Email, ICM, Work Item, Other")


class ActivityExtractionResponse(BaseModel):
    records: List[Dict[str, Any]] = Field(..., description="Extracted activity records")


class BatchProcessingRequest(BaseModel):
    files: List[UploadFile] = File(..., description="Text files to process")


class BatchProcessingResponse(BaseModel):
    results: List[Dict[str, Any]] = Field(..., description="Batch processing results")


class WordExportRequest(BaseModel):
    data: Dict[str, Any] = Field(..., description="Data to export to Word document")
    data_type: str = Field("generic", description="Type of data: feedback_packet, extraction_results, or generic")
    filename: Optional[str] = Field(None, description="Optional filename for the document")
    open_after_export: bool = Field(True, description="Whether to open the document after creation")


class WordExportResponse(BaseModel):
    filepath: str = Field(..., description="Path to the created Word document")
    filename: str = Field(..., description="Name of the created file")
    message: str = Field(..., description="Success message")


class NotificationRequest(BaseModel):
    message: str = Field(..., description="Notification message to send")
    title: Optional[str] = Field(None, description="Optional notification title")
    notification_type: str = Field("custom", description="Type of notification: custom, feedback, batch_complete")


class NotificationResponse(BaseModel):
    results: Dict[str, bool] = Field(..., description="Results for each notification channel")
    message: str = Field(..., description="Response message")


# Authentication
auth_dependency = get_auth_dependency()


# Service dependencies
def get_config() -> Any:
    """Load agent configuration."""
    return load_config()


def get_feedback_generator() -> FeedbackPacketGenerator:
    """Get feedback packet generator instance."""
    return FeedbackPacketGenerator()


def get_extraction_pipeline() -> ExtractionPipeline:
    """Get extraction pipeline instance."""
    return ExtractionPipeline()


def get_agent() -> ConnectAgent:
    """Get ConnectAgent instance."""
    return ConnectAgent()


# FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    yield
    # Shutdown


app = FastAPI(
    title="Connect Activity & Feedback Intelligence Agent",
    description="Internal service for activity extraction and feedback packet generation",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "connect-agent"}


@app.post("/feedback/packet", response_model=FeedbackPacketResponse)
async def generate_feedback_packet(
    request: FeedbackPacketRequest,
    user: User = Depends(auth_dependency),
    generator: FeedbackPacketGenerator = Depends(get_feedback_generator),
) -> FeedbackPacketResponse:
    """
    Generate a feedback packet from raw text.

    - For peer feedback: omit person_name
    - For feedback-for-others: include person_name
    """
    packet = generator.generate(raw_text=request.text, person_name=request.person_name)
    return FeedbackPacketResponse(packet=packet.to_dict())


@app.post("/activity/extract", response_model=ActivityExtractionResponse)
async def extract_activities(
    request: ActivityExtractionRequest,
    user: User = Depends(auth_dependency),
    pipeline: ExtractionPipeline = Depends(get_extraction_pipeline),
) -> ActivityExtractionResponse:
    """
    Extract structured activities from raw text.
    """
    # Create a mock AgentryItem for extraction
    from ..agent.models import AgentryItem
    item = AgentryItem(
        id=f"api-{user.id}-{hash(request.text)}",
        timestamp="2026-05-07T12:00:00",  # Current timestamp
        source=request.source,
        text=request.text,
    )

    record = pipeline.extract_structured_data(item)
    return ActivityExtractionResponse(records=[record.to_dict()])


@app.post("/batch/process", response_model=BatchProcessingResponse)
async def batch_process_files(
    files: List[UploadFile] = File(...),
    user: User = Depends(auth_dependency),
    generator: FeedbackPacketGenerator = Depends(get_feedback_generator),
) -> BatchProcessingResponse:
    """
    Process multiple text files for feedback packet generation.
    """
    results = []
    for file in files:
        if not file.filename.endswith(('.txt', '.md')):
            continue

        content = await file.read()
        text = content.decode('utf-8')

        packet = generator.generate(raw_text=text)
        results.append({
            "filename": file.filename,
            "packet": packet.to_dict()
        })

    return BatchProcessingResponse(results=results)


@app.get("/user/me")
async def get_user_info(user: User = Depends(auth_dependency)):
    """Get current user information."""
    return user


@app.post("/export/word", response_model=WordExportResponse)
async def export_to_word_document(
    request: WordExportRequest,
    user: User = Depends(auth_dependency),
) -> WordExportResponse:
    """
    Export structured data to a Microsoft Word document.

    Supports feedback packets, extraction results, and generic data.
    The document is saved to the output directory and optionally opened.
    """
    try:
        # Export to Word
        filepath = export_to_word(
            data=request.data,
            data_type=request.data_type,
            filename=request.filename,
            open_after_export=request.open_after_export
        )

        return WordExportResponse(
            filepath=str(filepath),
            filename=filepath.name,
            message=f"Word document created successfully: {filepath.name}"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to export to Word document: {str(e)}"
        )


@app.post("/notify", response_model=NotificationResponse)
async def send_notification(
    request: NotificationRequest,
    user: User = Depends(auth_dependency),
) -> NotificationResponse:
    """
    Send notification to configured Slack and Microsoft Teams channels.

    Supports custom messages, feedback notifications, and batch completion notifications.
    """
    try:
        if request.notification_type == "feedback":
            # For feedback notifications, expect feedback data in message field as JSON
            import json
            feedback_data = json.loads(request.message)
            results = notify_feedback(feedback_data)
        elif request.notification_type == "batch_complete":
            # For batch completion, expect batch info in message field as JSON
            import json
            batch_info = json.loads(request.message)
            results = notify_batch_complete(batch_info)
        else:
            # Custom notification
            results = notify_custom(request.message, request.title)

        return NotificationResponse(
            results=results,
            message=f"Notification sent to {len([r for r in results.values() if r])}/{len(results)} channels"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send notification: {str(e)}"
        )


@app.post("/notify/test", response_model=NotificationResponse)
async def test_notifications_endpoint(
    user: User = Depends(auth_dependency),
) -> NotificationResponse:
    """
    Test all configured notification channels with a test message.
    """
    try:
        results = test_notifications()
        return NotificationResponse(
            results=results,
            message=f"Test notification sent to {len([r for r in results.values() if r])}/{len(results)} channels"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to test notifications: {str(e)}"
        )
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
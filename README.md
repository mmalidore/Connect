# Connect Extraction Agent

A Python-based, modular extraction agent built to sit above Agentry and handle:

- Structured activity extraction
- Impact summarization
- Follow-up detection
- Feedback moment extraction
- Feedback packet generation
- Peer feedback mode
- Feedback-for-others mode
- Batch processing from directories
- Tracker writing
- Exportable JSON output
- CLI operation
- FastAPI service wrapper with authentication
- Feedback rubric analysis
- Strength clustering and aggregation
- Notion/Airtable sync capabilities
- Internal web UI for feedback tools

## Architecture

### Core Components

- **`src/agent/`** - Core extraction and feedback logic
  - `models.py` - Data schemas for activities, feedback, and records
  - `extractor.py` - Extraction pipeline for activities and feedback
  - `feedback_packet.py` - Feedback packet generation engine
  - `feedback_rubric.py` - Behavior-based feedback evaluation rubric
  - `strength_clustering.py` - Aggregation and clustering of strengths
  - `sync_services.py` - Notion and Airtable sync services
  - `loop.py` - Main agent loop with CLI
  - `tracker.py` - Abstract tracker writers for various backends
  - `summary.py` - Daily/weekly summary generation
  - `logger.py` - Processing log tracking
  - `config.py` - Configuration management

- **`src/service/`** - FastAPI service layer
  - `api.py` - REST API endpoints
  - `auth.py` - Authentication and authorization layer

- **`web/`** - React-based internal web UI
  - Peer feedback generation interface
  - Feedback-for-others mode
  - Activity extraction interface
  - Real-time API integration

## Data extraction schema

The agent extracts structured data with the following schema:

```json
{
  "id": "string",
  "date": "ISO date string",
  "activity_type": "Customer Interaction|Task Completed|Issue Resolution|ICM Work|Internal Collaboration|Escalation|Follow-Up Needed|Impact Statement|General Work Activity|Feedback Moment",
  "summary": "string",
  "impact": "string | null",
  "follow_up": "string | null",
  "source": "Teams Chat|Email|ICM|Work Item|Other",
  "link_to_original": "string | null",
  "feedback": {
    "type": "Positive|Constructive|null",
    "strengths_observed": "string | null",
    "areas_for_growth": "string | null",
    "example_behavior": "string | null",
    "recommended_feedback_text": "string | null"
  }
}
```

## Modes of operation

The agent supports multiple modes:

1. **Peer Feedback Mode**: Input raw text, output feedback packet about the user.
2. **Feedback-for-Others Mode**: Input person name + raw text, output feedback packet about that person.
3. **Batch Processing Mode**: Process multiple text files from a directory.
4. **Agentry Loop Mode**: Process Agentry context snapshots for full activity extraction and tracking.
5. **API Service Mode**: Run as a FastAPI service with REST endpoints.

## Getting started

1. Install Python 3.10+.
2. From the repository root, install dependencies:

```powershell
python -m pip install -r requirements.txt
```

3. Run the agent once:

```powershell
python -m agent.loop --run-once
```

4. Run the agent as a polling daemon:

```powershell
python -m agent.loop --daemon --poll 60
```

## Batch Processing

Process multiple text files from a directory:

```powershell
python -m agent.loop --batch-dir ./input_texts --batch-output-dir ./feedback_packets
```

This processes all `.txt` files in the input directory and generates feedback packets in the output directory.

## Feedback packet generation

The agent also supports feedback packet generation independent of Agentry.

- Peer feedback mode:

```powershell
python -m agent.loop --peer-feedback --input-file examples/feedback_input.txt
```

- Feedback-for-others mode:

```powershell
python -m agent.loop --feedback-for-other --person-name "Jordan" --input-file examples/feedback_input.txt
```

You can optionally write output to a file with `--output-file feedback_packet.json`.

## FastAPI Service

Run the agent as a REST API service:

```powershell
pip install fastapi uvicorn
python -m uvicorn src.service.api:app --reload --port 8000
```

API endpoints:
- `POST /feedback/packet` - Generate feedback packets
- `POST /activity/extract` - Extract structured activities
- `POST /batch/process` - Batch process uploaded files
- `GET /user/me` - Get current user information
- `GET /health` - Health check

Authentication uses API keys via the `X-API-Key` header.

## Web UI

Run the internal React web interface:

```powershell
cd web
npm install
npm start
```

Open http://localhost:3000 to access the web UI.

Configure the API endpoint in `web/.env`:
```
REACT_APP_API_BASE_URL=http://localhost:8000
REACT_APP_API_KEY=your-api-key
```

## Advanced Features

### Feedback Rubric

Evaluate feedback quality and behavioral signals:

```python
from src.agent.feedback_rubric import FeedbackRubric

rubric = FeedbackRubric()
evaluation = rubric.evaluate_feedback("Your feedback text here")
summary = rubric.get_rubric_summary(evaluation)
```

### Strength Clustering

Aggregate and cluster strengths from multiple feedback packets:

```python
from src.agent.strength_clustering import StrengthClustering

clustering = StrengthClustering()
# Add multiple feedback packets
for packet in feedback_packets:
    clustering.add_feedback_packet(packet)

# Generate clusters and analysis
clusters = clustering.generate_clusters()
report = clustering.get_clustering_report()
```

### Sync Services

Sync feedback data to Notion or Airtable:

```python
from src.agent.sync_services import create_sync_service

# Sync to Notion
notion_sync = create_sync_service("notion")
result = notion_sync.sync_feedback_packets(feedback_packets)

# Sync to Airtable
airtable_sync = create_sync_service("airtable")
result = airtable_sync.sync_feedback_packets(feedback_packets)
```

Set environment variables:
- `NOTION_API_KEY` and `NOTION_DATABASE_ID` for Notion
- `AIRTABLE_API_KEY` and `AIRTABLE_BASE_ID` for Airtable
## Configuration

The agent uses `config.json` for settings and tracker selection.

Environment variables (for service mode):
- `CONNECT_API_KEY` - API key for service authentication
- `CONNECT_SSO_ENABLED` - Enable SSO authentication (true/false)
- `CONNECT_SSO_HEADER` - Header name for SSO user ID
- `NOTION_API_KEY` - Notion API key for sync
- `NOTION_DATABASE_ID` - Notion database ID
- `AIRTABLE_API_KEY` - Airtable API key for sync
- `AIRTABLE_BASE_ID` - Airtable base ID

## Example integration

- `src/agent/agentry_stub.py` provides a sample Agentry context snapshot implementation.
- `src/agent/tracker.py` contains example tracker writers for Airtable, Notion, SharePoint Excel, and SQL.
- `src/agent/loop.py` is the main agent workflow.
- `src/service/api.py` provides REST API endpoints.
- `src/service/auth.py` provides authentication and authorization.
- `web/` contains the React-based web UI.

## Project structure

```
Connect/
├── src/
│   ├── agent/
│   │   ├── models.py              # Data schemas
│   │   ├── extractor.py           # Extraction pipeline
│   │   ├── feedback_packet.py      # Feedback packet generation
│   │   ├── feedback_rubric.py      # Feedback evaluation rubric
│   │   ├── strength_clustering.py  # Strength aggregation
│   │   ├── sync_services.py        # Notion/Airtable sync
│   │   ├── loop.py                 # Main agent loop
│   │   ├── tracker.py              # Tracker writers
│   │   ├── logger.py               # Process logging
│   │   └── config.py               # Configuration
│   ├── service/
│   │   ├── api.py                  # FastAPI REST service
│   │   └── auth.py                 # Authentication layer
│   └── __init__.py
├── web/
│   ├── src/
│   │   ├── components/             # React components
│   │   ├── App.tsx                 # Main React app
│   │   └── index.tsx               # React entry point
│   ├── public/
│   │   └── index.html              # HTML template
│   └── package.json                # React dependencies
├── tests/
│   ├── test_*.py                   # Core module tests
│   └── service/
│       └── test_api.py             # API service tests
├── examples/
│   └── *.json                      # Example inputs/outputs
├── data/                           # Process logs and outputs
├── README.md                        # This file
├── requirements.txt                # Python dependencies
└── config.json                      # Agent configuration
```

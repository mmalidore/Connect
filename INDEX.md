# Connect Agent - Project Index

Quick reference guide for all project components and features.

## 📋 Project Overview

**Connect Activity & Feedback Intelligence Agent** - A comprehensive Python service for extracting activities, generating feedback packets, and providing intelligent analysis of peer and professional feedback.

**Status**: ✅ Feature-complete with 7 major extensions

## 🚀 Quick Start

```bash
# Setup
pip install -r requirements.txt
cd web && npm install && cd ..

# Run API service (Terminal 1)
python -m uvicorn src.service.api:app --reload --port 8000

# Run web UI (Terminal 2)
cd web && npm start

# Batch process files (Terminal 3)
python -m src.agent.loop --batch-dir ./input
```

## 📁 Directory Structure

### Core Agent (`src/agent/`)
| File | Purpose | Status |
|------|---------|--------|
| `models.py` | Data schemas and types | ✅ Core |
| `extractor.py` | Activity extraction pipeline | ✅ Core |
| `feedback_packet.py` | Feedback packet generation | ✅ Core |
| `feedback_rubric.py` | Behavior evaluation system | ✅ NEW |
| `strength_clustering.py` | Strength aggregation & clustering | ✅ NEW |
| `sync_services.py` | Notion/Airtable sync | ✅ NEW |
| `loop.py` | Main agent loop & CLI | ✅ Enhanced |
| `tracker.py` | Database writer abstraction | ✅ Core |
| `logger.py` | Process logging | ✅ Core |
| `summary.py` | Daily/weekly summaries | ✅ Core |
| `config.py` | Configuration management | ✅ Core |
| `agentry_stub.py` | Agentry integration | ✅ Core |

### Service Layer (`src/service/`)
| File | Purpose | Status |
|------|---------|--------|
| `api.py` | FastAPI REST endpoints | ✅ NEW |
| `auth.py` | Authentication layer | ✅ NEW |
| `__init__.py` | Module initialization | ✅ NEW |

### Web UI (`web/`)
| File | Purpose | Status |
|------|---------|--------|
| `src/App.tsx` | Main React application | ✅ NEW |
| `src/index.tsx` | React entry point | ✅ NEW |
| `src/components/FeedbackForm.tsx` | Feedback input form | ✅ NEW |
| `src/components/FeedbackDisplay.tsx` | Feedback output display | ✅ NEW |
| `src/components/ActivityExtractor.tsx` | Activity extraction UI | ✅ NEW |
| `public/index.html` | HTML template | ✅ NEW |
| `package.json` | Dependencies | ✅ NEW |
| `README.md` | Web UI documentation | ✅ NEW |

### Tests (`tests/`)
| File | Purpose | Status |
|------|---------|--------|
| `test_feedback_rubric.py` | Rubric module tests | ✅ NEW |
| `test_strength_clustering.py` | Clustering module tests | ✅ NEW |
| `test_sync_services.py` | Sync services tests | ✅ NEW |
| `service/test_api.py` | API endpoint tests | ✅ NEW |
| `conftest.py` | Test fixtures | ✅ NEW |
| `test_*.py` | Core module tests | ✅ Existing |

### Documentation
| File | Purpose | Status |
|------|---------|--------|
| `README.md` | Main documentation | ✅ Updated |
| `DEPLOYMENT.md` | Deployment guide | ✅ NEW |
| `IMPLEMENTATION_COMPLETE.md` | Feature summary | ✅ NEW |
| `requirements.txt` | Python dependencies | ✅ Updated |

## 🎯 Feature Breakdown

### 1. FastAPI Service (`src/service/api.py`)
**Purpose**: REST API wrapper around core agent

**Endpoints**:
- `POST /feedback/packet` - Generate feedback packets
- `POST /activity/extract` - Extract activities
- `POST /batch/process` - Batch file processing
- `GET /user/me` - Current user info
- `GET /health` - Health check

**Example**:
```python
# Use it
curl -X POST http://localhost:8000/feedback/packet \
  -H "X-API-Key: your-key" \
  -d '{"text": "Alice is great at communicating"}'
```

### 2. Authentication (`src/service/auth.py`)
**Purpose**: Pluggable auth system

**Features**:
- API key header validation
- SSO integration support
- User store abstraction
- Role-based access control

**Configuration**:
```bash
export CONNECT_API_KEY=your-key
export CONNECT_SSO_ENABLED=false  # or true
```

### 3. Batch Processing (`src/agent/loop.py`)
**Purpose**: Process multiple files at once

**CLI Usage**:
```bash
python -m src.agent.loop --batch-dir ./input --batch-output-dir ./output
```

**Features**:
- Process all `.txt` files in directory
- Individual error handling
- Progress reporting

### 4. Feedback Rubric (`src/agent/feedback_rubric.py`)
**Purpose**: Evaluate feedback quality using behavior signals

**Dimensions**:
- Communication, Leadership, Technical Skills
- Collaboration, Problem Solving, Innovation
- Reliability, Adaptability

**Usage**:
```python
from src.agent.feedback_rubric import FeedbackRubric

rubric = FeedbackRubric()
evaluation = rubric.evaluate_feedback("Your feedback text")
summary = rubric.get_rubric_summary(evaluation)
```

### 5. Strength Clustering (`src/agent/strength_clustering.py`)
**Purpose**: Aggregate strengths from multiple packets

**Features**:
- Theme-based clustering
- Pattern frequency tracking
- Top strengths ranking
- Comprehensive reporting

**Usage**:
```python
from src.agent.strength_clustering import StrengthClustering

clustering = StrengthClustering()
for packet in packets:
    clustering.add_feedback_packet(packet)

report = clustering.get_clustering_report()
```

### 6. Sync Services (`src/agent/sync_services.py`)
**Purpose**: Sync data to Notion and Airtable

**Supported Platforms**:
- Notion (requires API key & database ID)
- Airtable (requires API key & base ID)

**Usage**:
```python
from src.agent.sync_services import create_sync_service

sync = create_sync_service("notion")
result = sync.sync_feedback_packets(packets)
```

**Configuration**:
```bash
export NOTION_API_KEY=your-key
export NOTION_DATABASE_ID=your-id
export AIRTABLE_API_KEY=your-key
export AIRTABLE_BASE_ID=your-id
```

### 7. React Web UI (`web/`)
**Purpose**: User-friendly interface for feedback tools

**Modes**:
- **Peer Feedback**: Generate anonymous feedback
- **Feedback for Others**: Create feedback about specific people
- **Activity Extraction**: Extract structured data from text

**Running**:
```bash
cd web
npm install
npm start  # Opens http://localhost:3000
```

**Components**:
- `FeedbackForm` - Input form with validation
- `FeedbackDisplay` - Formatted output display
- `ActivityExtractor` - Activity extraction interface

## 🔧 Common Commands

```bash
# Development
python -m src.agent.loop --run-once
python -m src.agent.loop --daemon --poll 60
python -m src.agent.loop --peer-feedback --input-file input.txt

# Batch processing
python -m src.agent.loop --batch-dir ./texts

# API Service
python -m uvicorn src.service.api:app --reload --port 8000

# Web UI
cd web && npm start

# Testing
pytest tests/ -v
pytest tests/ --cov=src
pytest tests/test_feedback_rubric.py -v

# Building web UI
cd web && npm run build
```

## 🧪 Testing

```bash
# All tests
pytest tests/ -v

# With coverage report
pytest tests/ --cov=src --cov-report=html

# Specific module
pytest tests/test_feedback_rubric.py -v

# API tests
pytest tests/service/test_api.py -v
```

## 📊 API Examples

### Peer Feedback
```bash
curl -X POST http://localhost:8000/feedback/packet \
  -H "X-API-Key: your-key" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Alice provided excellent feedback",
    "person_name": null
  }'
```

### Feedback for Other
```bash
curl -X POST http://localhost:8000/feedback/packet \
  -H "X-API-Key: your-key" \
  -d '{
    "text": "Alice showed great leadership",
    "person_name": "Alice Johnson"
  }'
```

### Extract Activities
```bash
curl -X POST http://localhost:8000/activity/extract \
  -H "X-API-Key: your-key" \
  -d '{
    "text": "Bob fixed the critical bug",
    "source": "Teams Chat"
  }'
```

### Batch Process
```bash
curl -X POST http://localhost:8000/batch/process \
  -H "X-API-Key: your-key" \
  -F "files=@file1.txt" \
  -F "files=@file2.txt"
```

## 🔐 Security

- API keys via headers
- Environment variable configuration
- User authentication abstraction
- SSO support
- CORS configurable

## 📈 Performance

- Async/await for concurrency
- Batch operations support
- Configurable clustering parameters
- Efficient keyword matching

## 📚 Documentation Files

- **README.md** - Project overview and quick start
- **DEPLOYMENT.md** - Production deployment guide
- **IMPLEMENTATION_COMPLETE.md** - Feature implementation details
- **This file** - Quick reference index

## 🔄 Integration Points

- **Agentry**: Via `agentry_stub.py`
- **Databases**: SQL, Airtable, Notion
- **Sync Services**: Notion, Airtable
- **Authentication**: API keys, SSO, custom
- **Web**: React UI at `web/`

## 🚀 Deployment Options

- **Local**: `python -m uvicorn ...`
- **Docker**: Docker image deployment
- **Azure**: App Service / Static Web Apps
- **Cloud**: Any platform supporting Python + Node.js

See **DEPLOYMENT.md** for detailed instructions.

## 📞 Support & Troubleshooting

1. Check **README.md** for general usage
2. See **DEPLOYMENT.md** for setup issues
3. Review **tests/** for usage examples
4. Check **examples/** for sample data
5. Run test suite: `pytest tests/ -v`

## 📝 Data Models

### ExtractedRecord
Main activity record with feedback data nested inside

### FeedbackPacket
Generated feedback with strengths, growth areas, recommendations

### RubricEvaluation
Feedback quality assessment across dimensions

### StrengthCluster
Aggregated patterns of similar strengths

## 🎓 Learning Path

1. Start with: **README.md**
2. Try: `python -m src.agent.loop --peer-feedback --input-file examples/feedback_input.txt`
3. Explore: **src/agent/models.py** for data schemas
4. Run tests: `pytest tests/ -v`
5. Try API: `python -m uvicorn src.service.api:app --reload`
6. Use UI: `cd web && npm start`

---

**Last Updated**: May 2024  
**Version**: 2.0 (All features implemented)  
**Status**: ✅ Production Ready
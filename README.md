# AI Voice-Based Interview System

## Architecture

```
project/
├── frontend/                    # Browser-based UI
│   ├── index.html              # System Check page
│   ├── interview.html          # Interview page
│   ├── css/
│   │   ├── common.css
│   │   ├── system-check.css
│   │   └── interview.css
│   └── js/
│       ├── system-check.js     # System check controller
│       ├── interview.js        # Interview controller
│       └── modules/
│           ├── camera.js       # Camera management
│           ├── microphone.js   # Mic level detection
│           ├── speaker.js      # Speaker test
│           ├── face-detection.js  # face-api.js integration
│           ├── recording.js    # Media recording
│           ├── tab-detection.js   # Tab switch detection
│           ├── upload.js       # API communication
│           └── websocket-client.js  # WebSocket client
│
├── backend/                    # FastAPI server
│   ├── main.py                # App entry point
│   ├── config.py              # Settings from .env
│   ├── routers/
│   │   ├── interview.py       # Interview CRUD & flow
│   │   ├── system_check.py    # Pre-interview checks
│   │   ├── proctoring.py      # Frame analysis API
│   │   └── websocket_router.py  # Real-time WebSocket
│   ├── services/
│   │   ├── interview_service.py   # Interview orchestration
│   │   ├── proctoring_service.py  # YOLO + MediaPipe detections
│   │   ├── system_check_service.py
│   │   └── db_service.py         # All DB operations (SP calls only)
│   ├── providers/
│   │   ├── factory.py            # Provider instantiation
│   │   ├── voice/
│   │   │   ├── base.py          # Voice TTS interface
│   │   │   └── elevenlabs_provider.py
│   │   ├── llm/
│   │   │   ├── base.py          # LLM interface
│   │   │   └── azure_openai_provider.py
│   │   └── stt/
│   │       ├── base.py          # STT interface
│   │       └── azure_stt_provider.py
│   └── models/
│       └── schemas.py           # Pydantic models
│
├── database/
│   ├── tables/                  # CREATE TABLE scripts
│   └── stored_procedures/       # All SP definitions
│
├── .env.example                # Environment config template
└── requirements.txt            # Python dependencies
```

## Setup Instructions

### 1. Database Setup (SQL Server)

1. Create a database named `InterviewSystem`
2. Run all scripts in `database/tables/` to create tables
3. Run all scripts in `database/stored_procedures/` to create SPs

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r ../requirements.txt

# Copy .env.example to .env and fill in your credentials
copy ..\.env.example .env

# Download YOLO model (auto-downloads on first run)
# Or manually: pip install ultralytics && yolo export model=yolov8n.pt

# Run the server
python main.py
```

### 3. Frontend Setup

Serve the frontend folder using any static server:

```bash
# Option 1: Python
cd frontend
python -m http.server 3000

# Option 2: VS Code Live Server extension

# Option 3: Node.js
npx serve frontend -l 3000
```

### 4. Environment Variables

Copy `.env.example` to `backend/.env` and fill in:

- **DB_SERVER**, **DB_NAME**, **DB_USERNAME**, **DB_PASSWORD** - SQL Server connection
- **AZURE_OPENAI_API_KEY**, **AZURE_OPENAI_ENDPOINT** - For AI question generation
- **ELEVENLABS_API_KEY**, **ELEVENLABS_VOICE_ID** - For voice synthesis
- **AZURE_SPEECH_KEY**, **AZURE_SPEECH_REGION** - For speech-to-text
- **VOICE_PROVIDER** - Set to `elevenlabs` (switchable in future)
- **STT_PROVIDER** - Set to `azure` (switchable in future)

## Flow

1. **System Check** (`index.html`):
   - Camera, Mic, Speaker verification
   - Face detection & position guidance (browser-side via face-api.js)
   - Brightness check
   - Practice recording
   - All checks must pass to proceed

2. **Interview** (`interview.html`):
   - WebSocket connection for real-time communication
   - AI generates questions via Azure OpenAI
   - Questions are spoken via ElevenLabs TTS
   - Candidate answers are recorded and transcribed
   - Answers evaluated by AI with score + feedback
   - Continuous proctoring (YOLO + MediaPipe on backend)
   - Tab switch detection (frontend)
   - Auto-termination on max violations

## Proctoring Detections

| Detection | Location | Technology |
|-----------|----------|-----------|
| Face Present | Frontend + Backend | face-api.js / MediaPipe |
| Face Position | Frontend | face-api.js |
| Brightness | Frontend + Backend | Canvas/OpenCV |
| Multiple Persons | Backend | YOLO v8 |
| Phone Detection | Backend | YOLO v8 |
| Face Covered | Backend | MediaPipe landmarks |
| Head Pose | Backend | MediaPipe Face Mesh |
| Eye Gaze | Backend | MediaPipe iris landmarks |
| Tab Switch | Frontend | Visibility API |

## Switching Providers

To switch voice provider (e.g., from ElevenLabs to another):

1. Create a new provider class in `backend/providers/voice/` implementing `BaseVoiceProvider`
2. Add the provider option in `backend/providers/factory.py`
3. Update `VOICE_PROVIDER` in `.env`

Same pattern applies for LLM and STT providers.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/interview/candidate | Create candidate |
| POST | /api/interview/create | Create interview |
| POST | /api/interview/start | Start interview |
| POST | /api/interview/next-question/{id} | Get next AI question |
| POST | /api/interview/submit-answer | Submit text answer |
| POST | /api/interview/submit-answer-audio/{id}/{q} | Submit audio answer |
| GET | /api/interview/report/{id} | Get interview report |
| POST | /api/system-check/save-results | Save check results |
| POST | /api/system-check/upload-practice/{id} | Upload practice video |
| POST | /api/proctoring/analyze-frame | Analyze frame (multipart) |
| POST | /api/proctoring/event | Log frontend proctoring event |
| WS | /ws/interview/{id} | Real-time interview WebSocket |

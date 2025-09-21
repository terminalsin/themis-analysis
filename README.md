# Video Analysis Temporal Workflows

A clean, organized Python application using Temporal workflows for video analysis with Google Gemini AI.

## Project Structure

```
analysis-experiment/
├── src/                          # Main source code
│   ├── __init__.py
│   ├── models/                   # Data models and schemas
│   │   ├── __init__.py
│   │   └── schemas.py           # Pydantic models
│   ├── services/                # External service integrations
│   │   ├── __init__.py
│   │   └── gemini_service.py    # Gemini API service
│   ├── activities/              # Temporal activities
│   │   ├── __init__.py
│   │   └── file_activities.py   # File upload/analysis activities
│   ├── workflows/               # Temporal workflows
│   │   ├── __init__.py
│   │   └── video_workflows.py   # Upload and analysis workflows
│   └── config/                  # Configuration management
│       ├── __init__.py
│       └── settings.py          # Application settings
├── worker.py                    # Temporal worker entry point
├── client.py                    # Client for workflow interaction
├── main.py                      # Legacy/example usage
├── typescript-client-guide.md   # TypeScript client documentation
├── pyproject.toml              # Project dependencies
└── README.md                   # This file
```

## Features

- **Clean Architecture**: Organized into logical layers (models, services, activities, workflows)
- **Two Workflows**: 
  - `UploadWorkflow`: Uploads files to Gemini and returns file ID
  - `AnalysisWorkflow`: Analyzes uploaded files and returns structured reports
- **Type Safety**: Full Pydantic models for data validation
- **Configurable**: Settings-based configuration with environment variable support
- **Logging**: Comprehensive logging throughout the application
- **Error Handling**: Robust error handling with retry policies

## Setup

### 1. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt
# or if using uv
uv sync
```

### 2. Environment Configuration

Create a `.env` file:

```env
# Gemini API configuration (handled by google-genai library)
# Make sure you have your Gemini API key configured

# Optional: Override default settings
TEMPORAL_ADDRESS=localhost:7233
TASK_QUEUE=video-analysis-queue
ENVIRONMENT=development
```

### 3. Start Temporal Server

```bash
# Option 1: Using Temporal CLI
temporal server start-dev

# Option 2: Using Docker
docker run --rm -p 7233:7233 -p 8233:8233 temporalio/auto-setup:latest
```

## Usage

### 1. Start the Worker

The worker processes the workflows:

```bash
python worker.py
```

### 2. Use the Client

#### Python Client

```python
import asyncio
from client import VideoAnalysisClient

async def main():
    client = await VideoAnalysisClient.create()
    
    # Upload and analyze a video
    report = await client.upload_and_analyze("path/to/video.mp4")
    
    print(f"Resolution: {report['resolution']}")
    print(f"Timeline events: {len(report['timeline'])}")

asyncio.run(main())
```

#### Separate Upload and Analysis

```python
async def separate_workflows():
    client = await VideoAnalysisClient.create()
    
    # Step 1: Upload file
    file_id = await client.upload_file("video.mp4")
    print(f"File uploaded: {file_id}")
    
    # Step 2: Analyze file (can be done later)
    report = await client.analyze_file(file_id)
    print(f"Analysis complete: {report['resolution']}")
```

#### TypeScript Client

See `typescript-client-guide.md` for complete TypeScript implementation.

### 3. Run Example

```bash
python main.py
```

## Data Models

### AccidentReport

```python
{
    "timeline": [
        {
            "timestamp": "0:05",
            "description": "Vehicle enters intersection"
        }
    ],
    "parties": [
        {
            "party": "self",
            "at_fault": false
        }
    ],
    "resolution": "other-at-fault",
    "resolution_details": "Other vehicle ran red light"
}
```

## Architecture Benefits

### 1. Separation of Concerns

- **Models**: Data structures and validation
- **Services**: External API integrations
- **Activities**: Temporal activity definitions
- **Workflows**: Temporal workflow orchestration
- **Config**: Centralized configuration management

### 2. Scalability

- Each component can be modified independently
- Easy to add new workflows or activities
- Configuration-driven behavior
- Comprehensive logging for monitoring

### 3. Maintainability

- Clear file organization
- Type hints throughout
- Consistent error handling
- Documented code structure

### 4. Testability

- Services can be mocked easily
- Activities are isolated units
- Configuration is injectable
- Clear interfaces between components

## Development

### Adding New Workflows

1. Create workflow in `src/workflows/`
2. Add activities in `src/activities/`
3. Update `__init__.py` files
4. Register in `worker.py`

### Adding New Services

1. Create service in `src/services/`
2. Add to `__init__.py`
3. Use dependency injection pattern
4. Add configuration to `settings.py`

### Configuration

All settings are in `src/config/settings.py`:

- Temporal connection settings
- Workflow timeout configurations
- Retry policies
- Environment-specific settings

## Error Handling

The system includes comprehensive error handling:

- **Retry Policies**: Automatic retries with exponential backoff
- **Timeouts**: Configurable timeouts for different operations
- **Logging**: Detailed logging at each step
- **Validation**: Pydantic models ensure data integrity

## Monitoring

- All workflows and activities log their progress
- Temporal UI available at `http://localhost:8233`
- Structured logging with timestamps and context

## Next Steps

1. Add unit tests for each component
2. Add integration tests for workflows
3. Add metrics and monitoring
4. Add deployment configurations
5. Add more analysis workflows

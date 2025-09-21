"""Client for interacting with video analysis workflows."""

import asyncio
import logging
from temporalio.client import Client
from src.workflows.video_workflows import UploadWorkflow, AnalysisWorkflow
from src.config.settings import Settings

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class VideoAnalysisClient:
    """Client for video analysis workflows."""

    def __init__(self, client: Client, settings: Settings):
        """Initialize the client.

        Args:
            client: Temporal client instance
            settings: Application settings
        """
        self.client = client
        self.settings = settings

    @classmethod
    async def create(cls, address: str | None = None) -> "VideoAnalysisClient":
        """Create a new client instance.

        Args:
            address: Temporal server address. If None, uses settings default.

        Returns:
            VideoAnalysisClient instance
        """
        settings = Settings()
        client_address = address or settings.temporal_address

        logger.info(f"Connecting to Temporal server at {client_address}")
        client = await Client.connect(client_address)

        return cls(client, settings)

    async def upload_file(self, file_path: str, workflow_id: str | None = None) -> str:
        """Upload a file and return the file ID.

        Args:
            file_path: Path to the file to upload
            workflow_id: Optional workflow ID. If None, auto-generated.

        Returns:
            The Gemini file ID
        """
        workflow_id = workflow_id or f"upload-{asyncio.get_event_loop().time()}"

        logger.info(f"Starting upload workflow: {workflow_id}")
        handle = await self.client.start_workflow(
            UploadWorkflow.run,
            file_path,
            id=workflow_id,
            task_queue=self.settings.task_queue,
        )

        result = await handle.result()
        logger.info(f"Upload completed: {result.file_id}")
        return result.file_id

    async def analyze_file(self, file_id: str, workflow_id: str | None = None) -> dict:
        """Analyze a file and return the report.

        Args:
            file_id: The Gemini file ID to analyze
            workflow_id: Optional workflow ID. If None, auto-generated.

        Returns:
            The analysis report as a dictionary
        """
        workflow_id = workflow_id or f"analysis-{asyncio.get_event_loop().time()}"

        logger.info(f"Starting analysis workflow: {workflow_id}")
        handle = await self.client.start_workflow(
            AnalysisWorkflow.run,
            file_id,
            id=workflow_id,
            task_queue=self.settings.task_queue,
        )

        result = await handle.result()
        logger.info(f"Analysis completed for file: {file_id}")
        return result.report.model_dump()

    async def upload_and_analyze(self, file_path: str) -> dict:
        """Upload and analyze a file in sequence.

        Args:
            file_path: Path to the file to process

        Returns:
            The analysis report as a dictionary
        """
        logger.info(f"Starting full workflow for: {file_path}")

        # Upload file
        file_id = await self.upload_file(file_path)

        # Analyze file
        report = await self.analyze_file(file_id)

        logger.info("Full workflow completed")
        return report


async def example_usage():
    """Example usage of the client."""
    client = await VideoAnalysisClient.create()

    try:
        # Example 1: Upload and analyze
        report = await client.upload_and_analyze("compressed.mp4")

        print("Analysis Report:")
        print(f"Resolution: {report['resolution']}")
        print(f"Timeline events: {len(report['timeline'])}")
        print(f"Parties involved: {len(report['parties'])}")
        print(f"Details: {report['resolution_details']}")

    except Exception as e:
        logger.error(f"Example failed: {e}")


if __name__ == "__main__":
    asyncio.run(example_usage())

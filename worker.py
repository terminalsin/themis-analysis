"""Temporal worker for video analysis workflows."""

import asyncio
import logging
from temporalio.client import Client
from temporalio.worker import Worker
from src.workflows.video_workflows import UploadWorkflow, AnalysisWorkflow
from src.activities.file_activities import upload_file_activity, analyze_file_activity
from src.config.settings import Settings

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def main():
    """Main function to run the Temporal worker."""
    settings = Settings()

    try:
        # Connect to Temporal server
        logger.info(f"Connecting to Temporal server at {settings.temporal_address}")
        client = await Client.connect(settings.temporal_address)

        # Create worker
        worker = Worker(
            client,
            task_queue=settings.task_queue,
            workflows=[UploadWorkflow, AnalysisWorkflow],
            activities=[upload_file_activity, analyze_file_activity],
        )

        logger.info(f"Starting Temporal worker on task queue '{settings.task_queue}'")
        await worker.run()

    except Exception as e:
        logger.error(f"Worker failed to start: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())

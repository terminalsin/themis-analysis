"""Temporal workflows for video analysis operations."""

import logging
from datetime import timedelta
from temporalio import workflow
from temporalio.common import RetryPolicy
from src.activities.file_activities import upload_file_activity, analyze_file_activity
from src.models.schemas import UploadResult, AnalysisResult
from src.config.settings import Settings

logger = logging.getLogger(__name__)


@workflow.defn(sandboxed=False)
class UploadWorkflow:
    """Workflow for uploading files to Gemini."""

    def __init__(self):
        """Initialize the upload workflow."""
        self.settings = Settings()

    @workflow.run
    async def run(self, file_path: str) -> UploadResult:
        """Upload a file and return the file ID.

        Args:
            file_path: Path to the file to upload

        Returns:
            UploadResult containing file ID and name
        """
        logger.info(f"Starting upload workflow for: {file_path}")

        result = await workflow.execute_activity(
            upload_file_activity,
            file_path,
            start_to_close_timeout=timedelta(
                minutes=self.settings.upload_timeout_minutes
            ),
            retry_policy=RetryPolicy(
                initial_interval=timedelta(seconds=1),
                maximum_interval=timedelta(seconds=30),
                maximum_attempts=self.settings.max_retry_attempts,
            ),
        )

        logger.info(f"Upload workflow completed: {result.file_id}")
        return result


@workflow.defn(sandboxed=False)
class AnalysisWorkflow:
    """Workflow for analyzing uploaded files."""

    def __init__(self):
        """Initialize the analysis workflow."""
        self.settings = Settings()

    @workflow.run
    async def run(self, file_id: str) -> AnalysisResult:
        """Analyze a file by ID and return the structured report.

        Args:
            file_id: The Gemini file ID to analyze

        Returns:
            AnalysisResult containing the analysis report
        """
        logger.info(f"Starting analysis workflow for: {file_id}")

        result = await workflow.execute_activity(
            analyze_file_activity,
            file_id,
            start_to_close_timeout=timedelta(
                minutes=self.settings.analysis_timeout_minutes
            ),
            retry_policy=RetryPolicy(
                initial_interval=timedelta(seconds=1),
                maximum_interval=timedelta(seconds=30),
                maximum_attempts=self.settings.max_retry_attempts,
            ),
        )

        logger.info(f"Analysis workflow completed: {file_id}")
        return result

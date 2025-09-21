"""Temporal activities for file operations."""

import logging
from temporalio import activity
from src.models.schemas import UploadResult, AnalysisResult
from src.services.gemini_service import GeminiService
from src.config.settings import Settings

logger = logging.getLogger(__name__)


@activity.defn
async def upload_file_activity(file_path: str) -> UploadResult:
    """Activity to upload a file to Gemini.

    Args:
        file_path: Path to the file to upload

    Returns:
        UploadResult containing file ID and name

    Raises:
        Exception: If upload fails
    """
    logger.info(f"Starting file upload activity for: {file_path}")

    try:
        settings = Settings()
        service = GeminiService(settings)
        result = service.upload_file(file_path)

        logger.info(f"File upload activity completed: {result.file_id}")
        return result

    except Exception as e:
        logger.error(f"File upload activity failed: {e}")
        raise


@activity.defn
async def analyze_file_activity(file_id: str) -> AnalysisResult:
    """Activity to analyze a file using Gemini.

    Args:
        file_id: The Gemini file ID to analyze

    Returns:
        AnalysisResult containing the analysis report

    Raises:
        Exception: If analysis fails
    """
    logger.info(f"Starting file analysis activity for: {file_id}")

    try:
        settings = Settings()
        service = GeminiService(settings)
        report = service.analyze_file(file_id)

        result = AnalysisResult(file_id=file_id, report=report)
        logger.info(f"File analysis activity completed: {file_id}")
        return result

    except Exception as e:
        logger.error(f"File analysis activity failed: {e}")
        raise

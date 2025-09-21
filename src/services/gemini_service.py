"""Service for handling Gemini API operations."""

import os
import time
import logging
from google import genai
from google.genai import types
from src.models.schemas import UploadResult, AccidentReport
from src.config.settings import Settings

logger = logging.getLogger(__name__)


class GeminiService:
    """Service for handling Gemini API operations."""

    def __init__(self, settings: Settings | None = None):
        """Initialize the Gemini service.

        Args:
            settings: Application settings. If None, will use default settings.
        """
        self.settings = settings or Settings()
        self.client = genai.Client()
        logger.info("Gemini service initialized")

    def upload_file(self, file_path: str) -> UploadResult:
        """Upload a file to Gemini and return the file ID.

        Args:
            file_path: Path to the file to upload

        Returns:
            UploadResult containing file ID and name

        Raises:
            FileNotFoundError: If the file doesn't exist
            Exception: If upload fails
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            logger.info(f"Uploading file: {file_path}")
            uploaded_file = self.client.files.upload(file=file_path)

            result = UploadResult(
                file_id=uploaded_file.name, file_name=os.path.basename(file_path)
            )

            logger.info(f"File uploaded successfully: {result.file_id}")
            return result

        except Exception as e:
            logger.error(f"Failed to upload file {file_path}: {e}")
            raise

    def analyze_file(self, file_id: str) -> AccidentReport:
        """Analyze a file using Gemini and return structured report.

        Args:
            file_id: The Gemini file ID to analyze

        Returns:
            AccidentReport containing the analysis results

        Raises:
            Exception: If analysis fails
        """
        try:
            logger.info(f"Analyzing file: {file_id}")

            # Get the file by ID and wait for it to be active
            file = self._wait_for_file_active(file_id)

            # Generate analysis
            response = self.client.models.generate_content(
                model=self.settings.gemini_model,
                contents=[
                    file,
                    self._get_analysis_prompt(),
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=AccidentReport,
                ),
            )

            result = AccidentReport.model_validate_json(response.text)
            logger.info(f"File analysis completed: {file_id}")
            return result

        except Exception as e:
            logger.error(f"Failed to analyze file {file_id}: {e}")
            raise

    def _wait_for_file_active(
        self, file_id: str, max_wait_time: int = 300, poll_interval: int = 5
    ):
        """Wait for a file to become active before analysis.

        Args:
            file_id: The Gemini file ID to wait for
            max_wait_time: Maximum time to wait in seconds (default 5 minutes)
            poll_interval: Time between polls in seconds (default 5 seconds)

        Returns:
            The active file object

        Raises:
            TimeoutError: If file doesn't become active within max_wait_time
            Exception: If file retrieval fails
        """
        logger.info(f"Waiting for file {file_id} to become active...")
        start_time = time.time()

        while time.time() - start_time < max_wait_time:
            try:
                file = self.client.files.get(name=file_id)

                # Check if file has state attribute and is active
                if hasattr(file, "state") and file.state == "ACTIVE":
                    logger.info(f"File {file_id} is now active")
                    return file
                elif hasattr(file, "state"):
                    logger.info(f"File {file_id} state: {file.state}, waiting...")
                else:
                    # If no state attribute, assume it's ready
                    logger.info(
                        f"File {file_id} retrieved (no state info), assuming ready"
                    )
                    return file

                time.sleep(poll_interval)

            except Exception as e:
                logger.warning(f"Error checking file {file_id}: {e}")
                time.sleep(poll_interval)

        raise TimeoutError(
            f"File {file_id} did not become active within {max_wait_time} seconds"
        )

    def _get_analysis_prompt(self) -> str:
        """Get the analysis prompt for video processing.

        Returns:
            The prompt string for analysis
        """
        return """Understand this video. Provide a detailed timestamped transcript description 
        of what visually happens on the screen. You are seeking to understand in an 
        objective way which vehicles are involved and which are responsible for the 
        accident. Your output will be used to draw and generate a visual representation, 
        therefore, more detail = better results. Be as clear as possible."""

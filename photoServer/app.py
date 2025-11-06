"""
FastAPI server for webcam photo capture.

This server provides a simple HTTP endpoint to capture photos from a webcam
and save them to disk. It's designed to work with the Dash Robot MCP server.
"""

import os
import logging
from pathlib import Path
from typing import Dict

import cv2
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Webcam Photo Capture Server",
    description="Simple HTTP server for capturing photos from a webcam",
    version="1.0.0"
)

# Define the directory to save photos (sibling directory to the server)
PHOTO_DIR = Path(__file__).parent.parent / "photo"

# Ensure the photo directory exists
PHOTO_DIR.mkdir(exist_ok=True)
logger.info(f"Photo directory: {PHOTO_DIR}")


@app.get("/")
async def root() -> Dict[str, str]:
    """Root endpoint with server information."""
    return {
        "message": "Photo capture server is running",
        "endpoints": {
            "/photo": "Capture a photo from the webcam",
            "/health": "Check server health"
        }
    }


@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/photo")
async def take_photo() -> JSONResponse:
    """
    Capture a photo from the webcam and save it to disk.

    Returns:
        JSONResponse with success message and filename, or error details

    Raises:
        HTTPException: If camera cannot be opened or photo capture fails
    """
    camera_device = 0
    photo_filename = "latest_photo.jpg"
    photo_path = PHOTO_DIR / photo_filename

    logger.info(f"Attempting to capture photo from camera {camera_device}")

    try:
        # Initialize the camera
        cap = cv2.VideoCapture(camera_device)

        # Check if camera opened successfully
        if not cap.isOpened():
            logger.error(f"Could not open camera device {camera_device}")
            raise HTTPException(
                status_code=500,
                detail=f"Could not open camera device {camera_device}. "
                       "Ensure a webcam is connected and accessible."
            )

        # Allow camera to warm up
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        # Capture a frame
        ret, frame = cap.read()

        # Release the camera immediately
        cap.release()

        if not ret or frame is None:
            logger.error("Failed to capture image from camera")
            raise HTTPException(
                status_code=500,
                detail="Failed to capture image from camera. "
                       "Camera may be in use by another application."
            )

        # Save the image, overwriting any existing file
        success = cv2.imwrite(str(photo_path), frame)

        if not success:
            logger.error(f"Failed to save image to {photo_path}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to save image to {photo_path}"
            )

        logger.info(f"Photo captured successfully: {photo_path}")

        return JSONResponse(
            status_code=200,
            content={
                "message": "Photo captured successfully",
                "filename": str(photo_path),
                "size": {
                    "width": frame.shape[1],
                    "height": frame.shape[0]
                }
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Unexpected error during photo capture")
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn

    # Run the server on port 5001
    logger.info("Starting photo capture server on http://0.0.0.0:5001")
    uvicorn.run(app, host="0.0.0.0", port=5001)

"""
Storage Service for Google Cloud Storage
"""

import os
import logging
from typing import Optional
from google.cloud import storage
from google.cloud.exceptions import GoogleCloudError

logger = logging.getLogger(__name__)

class StorageService:
    def __init__(self):
        self.bucket_name = os.getenv("GCS_BUCKET", "buildsafe-artifacts")
        self.client = storage.Client()
        self.bucket = self.client.bucket(self.bucket_name)
    
    async def upload_file(
        self,
        file_content: bytes,
        filename: str,
        content_type: str = "application/octet-stream"
    ) -> str:
        """Upload file to GCS and return public URL"""
        try:
            blob = self.bucket.blob(filename)
            blob.upload_from_string(file_content, content_type=content_type)
            
            # Make blob publicly readable
            blob.make_public()
            
            return blob.public_url
            
        except GoogleCloudError as e:
            logger.error(f"File upload error: {str(e)}")
            raise
    
    async def generate_signed_url(
        self,
        filename: str,
        expiration_minutes: int = 60
    ) -> str:
        """Generate signed URL for private access"""
        try:
            blob = self.bucket.blob(filename)
            
            url = blob.generate_signed_url(
                expiration=expiration_minutes * 60,
                method="GET"
            )
            
            return url
            
        except GoogleCloudError as e:
            logger.error(f"Signed URL generation error: {str(e)}")
            raise
    
    async def file_exists(self, filename: str) -> bool:
        """Check if file exists in bucket"""
        try:
            blob = self.bucket.blob(filename)
            return blob.exists()
        except GoogleCloudError:
            return False










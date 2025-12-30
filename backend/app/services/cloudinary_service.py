import cloudinary
import cloudinary.uploader
import cloudinary.api
from fastapi import UploadFile, HTTPException
from loguru import logger

class CloudinaryService:
    """Service for handling file operations with Cloudinary"""
    
    def __init__(self, cloud_name: str, api_key: str, api_secret: str):
        """Initialize Cloudinary configuration"""
        cloudinary.config(
            cloud_name=cloud_name,
            api_key=api_key,
            api_secret=api_secret
        )
        logger.info(f"Cloudinary initialized with cloud_name: {cloud_name}")
    
    async def upload_file(self, file: UploadFile) -> dict:
        """
        Upload a file to Cloudinary
        
        Args:
            file: UploadFile object from FastAPI
            
        Returns:
            dict: Upload result with public_id, url, format, and resource_type
            
        Raises:
            HTTPException: If file is too large or upload fails
        """
        try:
            # Check file size
            contents = await file.read()
            file_size = len(contents)
            
            # 10MB limit
            if file_size > 10 * 1024 * 1024:
                raise HTTPException(
                    status_code=400, 
                    detail=f"File too large ({file_size / (1024 * 1024):.2f}MB). Max size: 10MB"
                )
            
            # Reset file pointer
            await file.seek(0)
            
            # Determine resource type based on content
            if file.content_type.startswith("image/"):
                resource_type = "image"
            elif file.content_type.startswith("video/"):
                resource_type = "video"
            else:
                resource_type = "raw"  # For PDFs and other documents
            
            # Upload to Cloudinary
            result = cloudinary.uploader.upload(
                contents,
                folder="omniquery",
                resource_type=resource_type,
                public_id=None,  # Let Cloudinary generate a unique ID
                overwrite=False,
                access_mode="public"
            )
            
            logger.info(f"File uploaded to Cloudinary: {result['public_id']}")
            
            return {
                "public_id": result["public_id"],
                "url": result["secure_url"],
                "format": result.get("format", ""),
                "resource_type": resource_type
            }
        
        except HTTPException as e:
            logger.error(f"HTTP error during upload: {str(e)}")
            raise
        
        except Exception as e:
            logger.error(f"Error uploading to Cloudinary: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to upload file: {str(e)}"
            )
    
    async def delete_file(self, public_id: str, resource_type: str = "image") -> bool:
        """
        Delete a file from Cloudinary
        
        Args:
            public_id: Cloudinary public ID for the file
            resource_type: Type of resource (image, video, raw)
            
        Returns:
            bool: True if deletion was successful
            
        Raises:
            HTTPException: If deletion fails
        """
        try:
            result = cloudinary.uploader.destroy(
                public_id, 
                resource_type=resource_type
            )
            
            if result.get("result") == "ok":
                logger.info(f"File deleted from Cloudinary: {public_id}")
                return True
            else:
                logger.warning(f"Failed to delete from Cloudinary: {public_id}, Result: {result}")
                return False
        
        except Exception as e:
            logger.error(f"Error deleting from Cloudinary: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to delete file: {str(e)}"
            )
    
    async def get_file_info(self, public_id: str, resource_type: str = "image") -> dict:
        """
        Get information about a file from Cloudinary
        
        Args:
            public_id: Cloudinary public ID for the file
            resource_type: Type of resource (image, video, raw)
            
        Returns:
            dict: File information
            
        Raises:
            HTTPException: If retrieval fails
        """
        try:
            result = cloudinary.api.resource(
                public_id,
                resource_type=resource_type
            )
            
            return result
        
        except Exception as e:
            logger.error(f"Error getting file info from Cloudinary: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to get file information: {str(e)}"
            )
    
    def generate_transformation_url(self, public_id: str, transformations: dict) -> str:
        """
        Generate a URL with transformations for an image or video
        
        Args:
            public_id: Cloudinary public ID for the file
            transformations: Dict of transformations to apply
            
        Returns:
            str: Transformed URL
        """
        return cloudinary.CloudinaryImage(public_id).build_url(**transformations) 
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
import os
import json
from datetime import datetime
import shutil

from ..schemas.user import User
from ..auth.auth_bearer import JWTBearer
from ..auth.auth_handler import get_current_user
from ..middleware.admin_middleware import admin_required
from ..schemas.file import FileInfo, FileDelete

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(JWTBearer())]
)

@router.get("/files", response_model=List[FileInfo])
async def get_files(current_user: User = Depends(get_current_user)):
    """Get all files in the system"""
    admin_required(current_user)
    
    files = []
    upload_dir = os.path.join(os.getcwd(), "uploads")
    
    if not os.path.exists(upload_dir):
        return []
    
    for root, _, filenames in os.walk(upload_dir):
        for filename in filenames:
            file_path = os.path.join(root, filename)
            rel_path = os.path.relpath(file_path, upload_dir)
            
            # Get file stats
            stat = os.stat(file_path)
            created_at = datetime.fromtimestamp(stat.st_ctime).isoformat()
            modified_at = datetime.fromtimestamp(stat.st_mtime).isoformat()
            size = stat.st_size
            
            # Create file info object
            file_info = FileInfo(
                id=rel_path,
                name=filename,
                path=rel_path,
                size=size,
                created_at=created_at,
                updated_at=modified_at,
                type=os.path.splitext(filename)[1][1:] if os.path.splitext(filename)[1] else ""
            )
            
            files.append(file_info)
    
    return files

@router.delete("/files/{file_id}", response_model=FileDelete)
async def delete_file(file_id: str, current_user: User = Depends(get_current_user)):
    """Delete a file"""
    admin_required(current_user)
    
    # Decode file_id (could be URL encoded)
    from urllib.parse import unquote
    file_id = unquote(file_id)
    
    # Ensure file_id doesn't try to navigate outside uploads directory
    if ".." in file_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file path"
        )
    
    upload_dir = os.path.join(os.getcwd(), "uploads")
    file_path = os.path.join(upload_dir, file_id)
    
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    try:
        if os.path.isdir(file_path):
            shutil.rmtree(file_path)
        else:
            os.remove(file_path)
        return FileDelete(success=True, message=f"File {file_id} deleted successfully")
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete file: {str(e)}"
        ) 
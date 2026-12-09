import logging
from django.conf import settings
from supabase import create_client, Client

logger = logging.getLogger(__name__)

_supabase_client = None

def get_supabase_client() -> Client:
    """
    Initializes and returns a singleton Supabase Client.
    """
    global _supabase_client
    if _supabase_client is not None:
        return _supabase_client

    url = getattr(settings, 'SUPABASE_URL', None)
    key = getattr(settings, 'SUPABASE_KEY', None)

    if not url or not key:
        logger.error("SUPABASE: Configuration missing. Make sure SUPABASE_URL and SUPABASE_KEY are set in settings.")
        raise ValueError("Supabase configuration settings are missing.")

    try:
        _supabase_client = create_client(url, key)
        return _supabase_client
    except Exception as e:
        logger.error(f"SUPABASE: Failed to initialize client. Error: {e}")
        raise e

def upload_file_to_supabase(bucket: str, destination_path: str, file_obj) -> dict:
    """
    Uploads a file object to a Supabase storage bucket.
    """
    supabase = get_supabase_client()
    try:
        # If file_obj is a file path (string), open and read it
        if isinstance(file_obj, str):
            with open(file_obj, 'rb') as f:
                response = supabase.storage.from_(bucket).upload(
                    path=destination_path,
                    file=f,
                    file_options={"x-upsert": "true"}
                )
        else:
            # Otherwise assume it's a file-like object
            response = supabase.storage.from_(bucket).upload(
                path=destination_path,
                file=file_obj,
                file_options={"x-upsert": "true"}
            )
        return response
    except Exception as e:
        logger.error(f"SUPABASE STORAGE: Failed to upload file to bucket '{bucket}' path '{destination_path}'. Error: {e}")
        raise e

def get_supabase_file_url(bucket: str, file_path: str) -> str:
    """
    Retrieves the public URL of a file stored in a Supabase storage bucket.
    """
    supabase = get_supabase_client()
    try:
        response = supabase.storage.from_(bucket).get_public_url(file_path)
        return response
    except Exception as e:
        logger.error(f"SUPABASE STORAGE: Failed to get public URL for '{file_path}' in bucket '{bucket}'. Error: {e}")
        raise e

def delete_supabase_file(bucket: str, file_path: str) -> dict:
    """
    Deletes a file from a Supabase storage bucket.
    """
    supabase = get_supabase_client()
    try:
        response = supabase.storage.from_(bucket).remove([file_path])
        return response
    except Exception as e:
        logger.error(f"SUPABASE STORAGE: Failed to delete '{file_path}' from bucket '{bucket}'. Error: {e}")
        raise e

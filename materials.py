import os
import httpx
from fastapi import HTTPException, status

JAVA_BACKEND_URL = os.getenv("JAVA_BACKEND_URL")

async def get_material(course_id: int, doc_id: int, token)->dict:
    url = f"{JAVA_BACKEND_URL}/student/courses/{course_id}/materials"
    headers = {"Authorization": f"Bearer {token}"}

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url,headers=headers,timeout=10.0)
        except httpx.RequestError:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Could not reach the backend"
            )


    if response.status_code==404:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not enrolled in the course, or it doesnt exists"
        )

    if response.status_code == 401:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your session has expired. Please log in again."
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unexpected response from the course backend."
        )

    materials = response.json()["data"]

    material = next((m for m in materials if m["docId"]==doc_id), None)

    if material is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Material was not found for this course"
        )

    return material
    

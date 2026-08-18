import io
import httpx
import pymupdf
from fastapi import HTTPException, status

async def fetch_and_extract(doc_url: str,doc_title: str, java_backend_url: str, token: str)->str:
    full_url = f"{java_backend_url}{doc_url}"
    headers= {"Authorization":f"Bearer {token}"}

    async with httpx.AsyncClient() as client:
        try:
            response=await client.get(full_url, headers=headers, timeout=30.0)
        except httpx.RequestError:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="could not reach the file server"
            )


        if response.status_code!=200:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Could not download the file"
            )

        if not doc_title.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only pdf materials are supported by the chatbot"
            )

        file_bytes = response.content

        text = ""
        with pymupdf.open(stream=file_bytes, filetype="pdf") as pdf:
            for page in pdf:
                text += page.get_text() + "\n"

        if not text.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Could not extract readable text"
            )

        return text
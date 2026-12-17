from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.document import Document
from app.models.engagement import Engagement
from app.services.document_service import save_document

router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


@router.post("/upload/{engagement_id}", status_code=201)
async def upload_document(
    engagement_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    engagement = db.query(Engagement).filter(
        Engagement.id == engagement_id
    ).first()

    if not engagement:
        raise HTTPException(
            status_code=404,
            detail="Engagement not found"
        )

    saved_file = await save_document(file)

    document = Document(
        engagement_id=engagement_id,
        filename=saved_file["filename"],
        file_type=saved_file["file_type"],
        file_path=saved_file["file_path"]
    )

    try:
        db.add(document)
        db.commit()
        db.refresh(document)
    except Exception:
        db.rollback()
        raise

    return {
        "message": "Document uploaded successfully",
        "document_id": document.id,
        "filename": document.filename,
        "engagement_id": document.engagement_id
    }


@router.get("/engagement/{engagement_id}")
def get_engagement_documents(
    engagement_id: int,
    db: Session = Depends(get_db)
):

    engagement = db.query(Engagement).filter(
        Engagement.id == engagement_id
    ).first()

    if not engagement:
        raise HTTPException(
            status_code=404,
            detail="Engagement not found"
        )

    documents = db.query(Document).filter(
        Document.engagement_id == engagement_id
    ).all()

    return documents

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.client import Client
from app.models.engagement import Engagement
from app.schemas.engagement import (
    EngagementCreate,
    EngagementResponse,
    EngagementStatusUpdate
)

router = APIRouter(
    prefix="/api/engagements",
    tags=["Engagements"]
)

@router.post("", response_model=EngagementResponse, status_code=201)
def create_engagement(
    engagement_data: EngagementCreate,
    db: Session = Depends(get_db)
):
    client = db.query(Client).filter(
        Client.id == engagement_data.client_id
    ).first()

    if not client:
        raise HTTPException(
            status_code=404,
            detail="Client not found"
        )

    engagement = Engagement(
        client_id=engagement_data.client_id,
        name=engagement_data.name,
        period_start=engagement_data.period_start,
        period_end=engagement_data.period_end
    )

    db.add(engagement)
    db.commit()
    db.refresh(engagement)

    return engagement

@router.get("/{engagement_id}", response_model=EngagementResponse)
def get_engagement(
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

    return engagement

@router.patch("/{engagement_id}/status", response_model=EngagementResponse)
def update_engagement_status(
    engagement_id: int,
    status_data: EngagementStatusUpdate,
    db: Session = Depends(get_db)
):
    allowed_statuses = ["In Progress", "Completed", "On Hold"]

    if status_data.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid engagement status"
        )

    engagement = db.query(Engagement).filter(
        Engagement.id == engagement_id
    ).first()

    if not engagement:
        raise HTTPException(
            status_code=404,
            detail="Engagement not found"
        )

    engagement.status = status_data.status

    db.commit()
    db.refresh(engagement)

    return engagement
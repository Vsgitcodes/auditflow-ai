
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientResponse

router = APIRouter(prefix="/api/clients", tags=["Clients"])

@router.post("", response_model=ClientResponse, status_code=201)
def create_client(
    client_data: ClientCreate,
    db: Session = Depends(get_db)
):
    client = Client(
        name=client_data.name,
        industry=client_data.industry
    )

    db.add(client)
    db.commit()
    db.refresh(client)

    return client

@router.get("", response_model=list[ClientResponse])
def get_clients(db: Session = Depends(get_db)):
    return db.query(Client).order_by(Client.id.desc()).all()
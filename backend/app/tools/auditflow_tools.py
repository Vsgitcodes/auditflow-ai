
import json

from langchain.tools import tool

from app.database.connection import SessionLocal
from app.models.client import Client


@tool
def get_all_clients() -> str:
    """
    Retrieve all clients registered in AuditFlow AI.
    Use this tool when the user asks to list, show, or find all clients.
    """

    db = SessionLocal()

    try:
        clients = db.query(Client).order_by(Client.id).all()

        client_data = [
            {
                "id": client.id,
                "name": client.name,
                "industry": client.industry,
                "created_at": (
                    client.created_at.isoformat()
                    if client.created_at else None
                )
            }
            for client in clients
        ]

        return json.dumps({
            "total_clients": len(client_data),
            "clients": client_data
        })

    finally:
        db.close()

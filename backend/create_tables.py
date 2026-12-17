from app.database.connection import engine, Base

# Import models so SQLAlchemy registers them
from app.models import Client, Engagement, Document, Invoice

Base.metadata.create_all(bind=engine)

print("AuditFlow AI database tables created successfully!")
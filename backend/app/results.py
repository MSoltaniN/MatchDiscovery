from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import DiscoveryResult

def list_results(session: Session, limit: int = 100):
    statement = select(DiscoveryResult).order_by(DiscoveryResult.id.desc()).limit(limit)
    return list(session.scalars(statement))

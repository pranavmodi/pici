from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.app.core.database import get_db
from backend.app.models.firm import Firm
from backend.app.services.firm_service import FirmService

router = APIRouter()


@router.post("/", response_model=dict)
async def create_firm(
    firm_data: dict,
    db: Session = Depends(get_db)
):
    """Create a new PI firm"""
    try:
        firm_service = FirmService(db)
        firm = await firm_service.create_firm(firm_data)
        return {"message": "Firm created successfully", "firm_id": firm.id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{firm_id}")
async def get_firm(
    firm_id: int,
    db: Session = Depends(get_db)
):
    """Get firm by ID"""
    firm_service = FirmService(db)
    firm = await firm_service.get_firm(firm_id)
    if not firm:
        raise HTTPException(status_code=404, detail="Firm not found")
    return firm


@router.get("/")
async def list_firms(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all firms"""
    firm_service = FirmService(db)
    firms = await firm_service.list_firms(skip=skip, limit=limit)
    return firms
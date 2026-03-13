"""API routes for producers and award intervals."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ProducerIntervalsResponse, ProducerIntervalItem
from app.services import get_producer_win_intervals

router = APIRouter(prefix="/api/producers", tags=["producers"])


@router.get(
    "/intervals",
    response_model=ProducerIntervalsResponse,
    summary="Award intervals between producers",
)
def get_producer_intervals(db: Session = Depends(get_db)):
    """
    Return the producer with the longest interval between two consecutive wins (max)
    and the one who got two wins the fastest (min).
    """
    min_list, max_list = get_producer_win_intervals(db)
    return ProducerIntervalsResponse(
        min=[ProducerIntervalItem(**x) for x in min_list],
        max=[ProducerIntervalItem(**x) for x in max_list],
    )

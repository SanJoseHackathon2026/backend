from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from db.database import get_db, Analysis, User
from models.schemas import AnalysisResponse
from dependencies import get_current_user

router = APIRouter(prefix="/analyses", tags=["analyses"])


def _to_response(a: Analysis) -> AnalysisResponse:
    return AnalysisResponse(
        id=a.id,
        user_id=a.user_id,
        created_at=a.created_at.isoformat(),
        head_ratio=a.head_ratio,
        upper_ratio=a.upper_ratio,
        lower_ratio=a.lower_ratio,
        leg_ratio=a.leg_ratio,
        shoulder_hip_ratio=a.shoulder_hip_ratio,
        body_type=a.body_type,
        ai_result=a.ai_result,
    )


@router.get("", response_model=list[AnalysisResponse])
def get_analyses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Analysis)
        .filter(Analysis.user_id == current_user.id)
        .order_by(Analysis.created_at.desc())
        .all()
    )
    return [_to_response(r) for r in rows]


@router.get("/{analysis_id}", response_model=AnalysisResponse)
def get_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(Analysis)
        .filter(Analysis.id == analysis_id, Analysis.user_id == current_user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="분석 결과를 찾을 수 없습니다")
    return _to_response(row)

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ApplicationStatus, JobApplication, User
from app.schemas import ApplicationCreate, ApplicationOut, ApplicationUpdate, StatsOut
from app.security import get_current_user

router = APIRouter(prefix="/applications", tags=["applications"])


def _get_owned(db: Session, user: User, application_id: int) -> JobApplication:
    application = db.scalar(
        select(JobApplication).where(
            JobApplication.id == application_id,
            JobApplication.owner_id == user.id,
        )
    )
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return application


@router.post("", response_model=ApplicationOut, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = JobApplication(owner_id=current_user.id, **payload.model_dump())
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@router.get("", response_model=list[ApplicationOut])
def list_applications(
    status_filter: ApplicationStatus | None = Query(default=None, alias="status"),
    search: str | None = Query(default=None, description="Search company or role"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(JobApplication).where(JobApplication.owner_id == current_user.id)
    if status_filter is not None:
        query = query.where(JobApplication.status == status_filter)
    if search:
        pattern = f"%{search}%"
        query = query.where(
            or_(JobApplication.company.ilike(pattern), JobApplication.role.ilike(pattern))
        )
    query = query.order_by(JobApplication.date_applied.desc()).offset(skip).limit(limit)
    return db.scalars(query).all()


@router.get("/stats", response_model=StatsOut)
def application_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = db.execute(
        select(JobApplication.status, func.count())
        .where(JobApplication.owner_id == current_user.id)
        .group_by(JobApplication.status)
    ).all()
    by_status = {s.value: 0 for s in ApplicationStatus}
    for status_value, count in rows:
        by_status[status_value.value] = count

    total = sum(by_status.values())
    responded = total - by_status[ApplicationStatus.applied.value]
    return StatsOut(
        total_applications=total,
        by_status=by_status,
        response_rate_percent=round(responded / total * 100, 1) if total else 0.0,
        interviews=by_status[ApplicationStatus.interview.value]
        + by_status[ApplicationStatus.offer.value],
        offers=by_status[ApplicationStatus.offer.value],
    )


@router.get("/{application_id}", response_model=ApplicationOut)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return _get_owned(db, current_user, application_id)


@router.patch("/{application_id}", response_model=ApplicationOut)
def update_application(
    application_id: int,
    payload: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = _get_owned(db, current_user, application_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(application, field, value)
    db.commit()
    db.refresh(application)
    return application


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = _get_owned(db, current_user, application_id)
    db.delete(application)
    db.commit()

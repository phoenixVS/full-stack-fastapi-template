from typing import Annotated, Any

from fastapi import APIRouter, Depends
from sqlmodel import func, select

from app.api.deps import SessionDep, require_permission
from app.core.permissions import Permission
from app.models import Item, User

router = APIRouter(prefix="/metrics", tags=["metrics"])


class MetricsSummary:
    total_users: int
    active_users: int
    total_items: int


@router.get("/summary")
def get_metrics_summary(
    session: SessionDep,
    _: Annotated[Any, Depends(require_permission(Permission.VIEW_METRICS))],
) -> dict[str, int]:
    """
    Application usage summary. Accessible to admin and manager roles.
    """
    total_users = session.exec(select(func.count()).select_from(User)).one()
    active_users = session.exec(
        select(func.count()).select_from(User).where(User.is_active == True)  # noqa: E712
    ).one()
    total_items = session.exec(select(func.count()).select_from(Item)).one()

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_items": total_items,
    }

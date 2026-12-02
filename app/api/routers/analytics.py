from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import CurrentUser, get_analytics_service
from app.schemas.analytics import AnalyticsOut
from app.services.analytics import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics"])
Service = Annotated[AnalyticsService, Depends(get_analytics_service)]


@router.get(
    "",
    response_model=AnalyticsOut,
    summary="Get task productivity and delivery insights",
    description=(
        "Returns task totals, completion rate, daily completions, pending tasks "
        "by priority, average completion time, completions by weekday, and "
        "the percentage of completed tasks delivered on time."
    ),
)
def get_analytics(
    user: CurrentUser,
    service: Service,
    days: Annotated[int, Query(ge=1, le=90)] = 7,
) -> AnalyticsOut:
    return service.calculate(user.id, days=days)

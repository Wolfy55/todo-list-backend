from typing import Annotated
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.core.exceptions import NotAuthenticated
from app.core.security import BcryptHasher, JWTTokenService, PasswordHasher
from app.db.database import get_session
from app.models import User
from app.repositories import TaskRepository, UserRepository
from app.services import AnalyticsService, TaskService, UserService
_bearer_scheme = HTTPBearer(auto_error=False)
def get_hasher() -> PasswordHasher: return BcryptHasher()
def get_tokens() -> JWTTokenService:
    config = get_settings(); return JWTTokenService(config.jwt_secret(), config.JWT_EXPIRE_MINUTES)
def get_user_service(session: Session = Depends(get_session), hasher: PasswordHasher = Depends(get_hasher), tokens: JWTTokenService = Depends(get_tokens)) -> UserService:
    return UserService(UserRepository(session), hasher, tokens)
def get_task_service(session: Session = Depends(get_session)) -> TaskService:
    return TaskService(TaskRepository(session))
def get_analytics_service(session: Session = Depends(get_session)) -> AnalyticsService:
    return AnalyticsService(TaskRepository(session))
def get_current_user(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)], service: Annotated[UserService, Depends(get_user_service)]) -> User:
    if credentials is None: raise NotAuthenticated()
    return service.user_from_token(credentials.credentials)
CurrentUser = Annotated[User, Depends(get_current_user)]

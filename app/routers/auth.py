"""Authentication router — POST /auth/login, GET /auth/me."""
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.advisor import advisor_crud
from app.database import get_session
from app.models.advisor import AdvisorRead, LoginRequest, TokenResponse
from app.security import create_access_token, decode_access_token, verify_password

router = APIRouter(prefix="/auth", tags=["Auth"])

_bearer = HTTPBearer(auto_error=False)


async def get_current_advisor(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: AsyncSession = Depends(get_session),
):
    """Dependency that validates the Bearer JWT and verifies it is an advisor token."""
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    decoded = decode_access_token(credentials.credentials)
    if decoded is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    advisor_id, entity_type = decoded
    if entity_type != "advisor":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")
    try:
        uid = UUID(advisor_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject")
    advisor = await advisor_crud.get(session, uid)
    if advisor is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Advisor not found")
    return advisor


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    session: AsyncSession = Depends(get_session),
) -> TokenResponse:
    """Verify email + password and return a JWT access token."""
    invalid = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid email or password",
    )
    advisor = await advisor_crud.get_by_email(session, body.email)
    if advisor is None or not advisor.password_hash:
        raise invalid
    if not verify_password(body.password, advisor.password_hash):
        raise invalid

    token = create_access_token(str(advisor.id), "advisor")
    return TokenResponse(
        access_token=token,
        advisor=AdvisorRead.model_validate(advisor, from_attributes=True),
    )


@router.get("/me", response_model=AdvisorRead)
async def me(
    advisor=Depends(get_current_advisor),
) -> AdvisorRead:
    """Return the currently authenticated advisor's profile."""
    return AdvisorRead.model_validate(advisor, from_attributes=True)

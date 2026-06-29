"""Client authentication router — POST /client/auth/login, GET /client/auth/me."""
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.client import client_crud
from app.database import get_session
from app.models.client import ClientLoginRequest, ClientRead, ClientTokenResponse
from app.security import create_access_token, decode_access_token, verify_password

router = APIRouter(prefix="/client/auth", tags=["Client Auth"])

_bearer = HTTPBearer(auto_error=False)


async def get_current_client(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: AsyncSession = Depends(get_session),
):
    """Dependency that validates the Bearer JWT and verifies it is a client token."""
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    decoded = decode_access_token(credentials.credentials)
    if decoded is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    client_id, entity_type = decoded
    if entity_type != "client":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")
    try:
        uid = UUID(client_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject")
    client = await client_crud.get(session, uid)
    if client is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Client not found")
    return client


@router.post("/login", response_model=ClientTokenResponse)
async def login(
    body: ClientLoginRequest,
    session: AsyncSession = Depends(get_session),
) -> ClientTokenResponse:
    """Verify email + password and return a JWT access token."""
    invalid = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid email or password",
    )
    client = await client_crud.get_by_email(session, body.email)
    if client is None or not client.password_hash:
        raise invalid
    if not verify_password(body.password, client.password_hash):
        raise invalid

    token = create_access_token(str(client.id), "client")
    return ClientTokenResponse(
        access_token=token,
        client=ClientRead.model_validate(client, from_attributes=True),
    )


@router.get("/me", response_model=ClientRead)
async def me(
    client=Depends(get_current_client),
) -> ClientRead:
    """Return the currently authenticated client's profile."""
    return ClientRead.model_validate(client, from_attributes=True)

"""Fulgencio photo registration, caricatures and drawing API."""

import asyncio
import logging
import secrets
from contextlib import asynccontextmanager
from uuid import UUID
from fastapi import Depends, FastAPI, HTTPException, Header, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import database
import images
import photo_service
import robot_service
from robot_protocol import RobotBusyError
from settings import CORS_ORIGINS, CORS_ORIGIN_REGEX, ROBOT_API_KEY

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await asyncio.to_thread(robot_service.initialize_firebase_admin)
    await asyncio.to_thread(database.init_postgres_users_table)
    yield


app = FastAPI(title="Fulgencio Photo API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_origin_regex=CORS_ORIGIN_REGEX or None,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RegisterUserRequest(BaseModel):
    fullName: str = Field(min_length=1, max_length=500)
    email: str = Field(min_length=1, max_length=500)
    realName: str | None = Field(default=None, max_length=500)
    workName: str | None = Field(default=None, max_length=500)
    requestId: str | None = Field(default=None, max_length=64)


class CaricatureGenerationRequest(BaseModel):
    orderNumber: str
    photoBase64: str = Field(min_length=1)


class NumericUserRequest(BaseModel):
    user_id: str
    request_id: UUID | None = None


@app.get("/health")
async def health() -> dict:
    return {
        "status": "healthy",
        "image_model_configured": images.is_image_generation_configured(),
    }


def service_error(error: Exception) -> HTTPException:
    if isinstance(error, RobotBusyError):
        return HTTPException(
            409, "Robot ocupado o no disponible. Inténtalo cuando esté libre."
        )
    if isinstance(error, ValueError):
        return HTTPException(400, str(error))
    if isinstance(error, LookupError):
        return HTTPException(404, str(error))
    logger.error("Service failure (%s)", type(error).__name__)
    return HTTPException(
        503, "Servicio temporalmente no disponible. Inténtalo de nuevo."
    )


@app.post("/photo/register")
async def register_user(payload: RegisterUserRequest) -> dict:
    if not payload.fullName.strip() or not payload.email.strip():
        raise HTTPException(400, "El nombre y el email son obligatorios")
    try:
        order_number = await asyncio.to_thread(
            database.insert_user_postgres,
            payload.fullName,
            payload.email,
            (payload.realName or "").strip() or None,
            (payload.workName or "").strip() or None,
            (payload.requestId or "").strip() or None,
        )
        return {"orderNumber": str(order_number)}
    except Exception as error:
        raise service_error(error) from error


@app.post("/photo/generate-caricature")
async def generate_caricature(payload: CaricatureGenerationRequest) -> dict:
    if not payload.photoBase64.strip():
        raise HTTPException(400, "La foto es obligatoria")
    try:
        return await asyncio.to_thread(
            photo_service.generate_and_store, payload.orderNumber, payload.photoBase64
        )
    except Exception as error:
        raise service_error(error) from error


@app.post("/robot/submit-number")
async def submit_number(payload: NumericUserRequest) -> dict:
    try:
        return await asyncio.to_thread(
            robot_service.submit_user_number_to_firebase,
            payload.user_id,
            str(payload.request_id) if payload.request_id else None,
        )
    except Exception as error:
        raise service_error(error) from error


def require_robot_key(authorization: str | None = Header(default=None)) -> None:
    if not ROBOT_API_KEY:
        raise HTTPException(503, "API del robot no configurada")
    expected = "Bearer " + ROBOT_API_KEY
    if not authorization or not secrets.compare_digest(authorization.encode(), expected.encode()):
        raise HTTPException(401, "Acceso denegado", headers={"WWW-Authenticate": "Bearer"})


@app.get("/robot/access-check", dependencies=[Depends(require_robot_key)])
async def robot_access_check(response: Response) -> dict:
    response.headers["Cache-Control"] = "no-store"
    return {"ok": True}


@app.get("/robot/users/{user_id}", dependencies=[Depends(require_robot_key)])
async def robot_user(user_id: str, response: Response) -> dict:
    response.headers["Cache-Control"] = "no-store"
    try:
        from robot_protocol import numeric_user_id, firebase_value
        numeric_id = numeric_user_id(user_id)
        user = await asyncio.to_thread(database.get_user, numeric_id)
        if user is None:
            raise LookupError("Usuario no encontrado")
        return {key: firebase_value(value) for key, value in user.items()}
    except Exception as error:
        raise service_error(error) from error

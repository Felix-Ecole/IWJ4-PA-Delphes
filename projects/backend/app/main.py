from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from tortoise.contrib.fastapi import RegisterTortoise

from app.api.routes import admin, auth, campaigns, dossiers, health, telemetry
from app.core.config import get_settings
from app.core.observability import init_glitchtip
from app.db.database import get_tortoise_config


def create_app(database_url: str | None = None, generate_schemas: bool | None = None) -> FastAPI:
	"""Construit l'application FastAPI avec Tortoise ORM et les routeurs /api."""
	settings = get_settings()
	init_glitchtip(settings)
	resolved_db_url = database_url or settings.database_url
	resolved_generate = settings.generate_schemas if generate_schemas is None else generate_schemas

	@asynccontextmanager
	async def lifespan(app: FastAPI) -> AsyncIterator[None]:
		async with RegisterTortoise(
			app=app,
			config=get_tortoise_config(resolved_db_url),
			generate_schemas=resolved_generate,
		):
			yield

	application = FastAPI(title=settings.app_name, lifespan=lifespan)

	application.add_middleware(
		CORSMiddleware,
		allow_origins=settings.cors_origins,
		allow_credentials=True,
		allow_methods=["*"],
		allow_headers=["*"],
	)

	application.include_router(health.router, prefix="/api")
	application.include_router(auth.router, prefix="/api")
	application.include_router(campaigns.router, prefix="/api")
	application.include_router(dossiers.router, prefix="/api")
	application.include_router(admin.router, prefix="/api")
	application.include_router(telemetry.router, prefix="/api")

	return application


app = create_app()

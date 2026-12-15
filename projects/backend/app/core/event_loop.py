"""Wrapper winuvloop fournissant la boucle libuv (uvloop sous Linux/macOS, winloop sous Windows)."""

import asyncio

import winuvloop


def backend_name() -> str:
	"""Retourne le nom du moteur libuv actif pour la plateforme courante."""
	return winuvloop.backend_name()


def new_event_loop() -> asyncio.AbstractEventLoop:
	"""Crée une boucle événementielle libuv utilisable par Uvicorn (--loop)."""
	return winuvloop.new_event_loop()


__all__ = ["backend_name", "new_event_loop"]

import uvicorn

from app.core.event_loop import backend_name, new_event_loop


def test_uvicorn_resolves_winuvloop_factory() -> None:
	assert backend_name() in {"winloop", "uvloop"}
	config = uvicorn.Config("app.main:app", loop="app.core.event_loop:new_event_loop")
	factory = config.get_loop_factory()
	assert factory is not None
	assert factory is new_event_loop
	loop = factory()
	try:
		assert loop is not None
	finally:
		loop.close()

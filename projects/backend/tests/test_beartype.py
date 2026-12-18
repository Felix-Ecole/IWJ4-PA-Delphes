import pytest

from app.services.dossiers import compute_initials


def test_beartype_enforces_runtime_types_in_core_and_services() -> None:
	assert compute_initials("Sophie Martin") == "SM"

	with pytest.raises(TypeError):
		compute_initials(12345)  # pyright: ignore[reportArgumentType]

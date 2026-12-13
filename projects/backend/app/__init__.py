"""Active le contrôle de types runtime via beartype sur les couches core et services."""

from app.core.typing import beartype_packages

beartype_packages(("app.core", "app.services"))

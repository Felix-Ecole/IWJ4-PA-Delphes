"""Wrapper beartype préconfiguré pour le contrôle de types runtime du backend."""

import inspect
from functools import partial

from beartype import BeartypeConf, BeartypeViolationVerbosity
from beartype import beartype as _beartype
from beartype._data.typing.datatyping import BeartypeReturn
from beartype.claw import (
	beartype_all as _beartype_all,
)
from beartype.claw import (
	beartype_package as _beartype_package,
)
from beartype.claw import (
	beartype_packages as _beartype_packages,
)
from beartype.claw import (
	beartype_this_package as _beartype_this_package,
)

# Configuration par défaut : traces concises pour les logs/GlitchTip et TypeError standard
DEFAULT_CONF = BeartypeConf(
	violation_verbosity=BeartypeViolationVerbosity.MINIMAL,
	violation_param_type=TypeError,
)

# Décorateur unitaire préconfiguré pour les fonctions et classes isolées
beartype: BeartypeReturn = partial(_beartype, conf=DEFAULT_CONF)

# Hooks d'importation préconfigurés pour instrumenter des packages entiers au chargement
beartype_this_package = partial(_beartype_this_package, conf=DEFAULT_CONF)
beartype_packages = partial(_beartype_packages, conf=DEFAULT_CONF)
beartype_package = partial(_beartype_package, conf=DEFAULT_CONF)
beartype_all = partial(_beartype_all, conf=DEFAULT_CONF)


def beartype_this_module() -> None:
	"""Applique beartype aux classes et fonctions définies dans le module appelant."""
	frame = inspect.currentframe()
	if frame and frame.f_back:
		g = frame.f_back.f_globals
		mod_name = g.get("__name__")
		for k, v in list(g.items()):
			if (isinstance(v, type) or callable(v)) and getattr(v, "__module__", None) == mod_name:
				g[k] = beartype(v)


__all__ = [
	"beartype_this_package",
	"beartype_this_module",
	"beartype_packages",
	"beartype_package",
	"beartype_all",
	"beartype",
]

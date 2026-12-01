"""Nova OS 工业 Kiosk 运行时（分发名 nova-kiosk，import 名 novaos）。"""

from importlib.metadata import PackageNotFoundError, version

from novaos.constants import DISTRIBUTION_NAME, FALLBACK_VERSION

try:
    __version__ = version(DISTRIBUTION_NAME)
except PackageNotFoundError:
    __version__ = FALLBACK_VERSION

__all__ = ["__version__"]

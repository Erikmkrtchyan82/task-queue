import importlib
import logging
import pkgutil

from app.executors import jobs
from app.executors.registry import list_executors

logger = logging.getLogger(__name__)


def load_executors() -> None:
    for module_info in pkgutil.walk_packages(jobs.__path__, prefix=f"{jobs.__name__}."):
        if module_info.name.endswith(".models"):
            continue
        importlib.import_module(module_info.name)
        logger.debug("Loaded executor module %s", module_info.name)

    logger.info("Registered executors: %s", list_executors())


load_executors()

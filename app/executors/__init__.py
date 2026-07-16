import importlib
import pkgutil

from app.executors import jobs


def load_executors() -> None:
    for module_info in pkgutil.walk_packages(jobs.__path__, prefix=f"{jobs.__name__}."):
        if module_info.name.endswith(".models"):
            continue
        importlib.import_module(module_info.name)


load_executors()

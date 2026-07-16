from typing import Callable

type Executor = Callable[[dict], dict]

__EXECUTORS: dict[str, Executor] = {}


def executor(name_or_func: str | Executor | None = None):
    def register(fn: Executor, key: str):
        __EXECUTORS[key] = fn
        return fn

    if callable(name_or_func):
        return register(name_or_func, name_or_func.__name__)

    def decorator(fn: Executor):
        return register(fn, name_or_func or fn.__name__)

    return decorator


def get_executor(name: str) -> Executor:
    func = __EXECUTORS.get(name)
    if not func:
        raise KeyError(f"No executor registered for '{name}'")
    return func


def list_executors() -> list[str]:
    return sorted(__EXECUTORS.keys())

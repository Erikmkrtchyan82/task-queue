from typing import Callable

type function = Callable[[dict], dict]

__EXECUTORS: dict[str, function] = {}

def executor(name_or_func: str | function | None = None):
    def register(fn: function, key: str):
        __EXECUTORS[key] = fn
        return fn

    if callable(name_or_func):
        return register(name_or_func, name_or_func.__name__)

    def decorator(fn: function):
        return register(fn, name_or_func or fn.__name__)

    return decorator


def get_executor(name: str) -> function:
    func = __EXECUTORS.get(name)
    if not func:
        raise KeyError(f"No executor registered for '{name}'")
    return func
import functools
import inspect
import logging
import os
from collections.abc import AsyncGenerator, Awaitable, Callable
from typing import Any, TypeVar, cast

F = TypeVar("F", bound=Callable[..., Any])

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

logger = logging.getLogger("a2a-orchestrator")
SERVICE_NAME = "a2a-orchestrator"


def log_function(func: F) -> F:
    function_name = f"{SERVICE_NAME}.{func.__module__}.{func.__name__}"
    logger.info(
        "function.start function=%s target_function=%s",
        f"{__name__}.log_function",
        function_name,
    )

    if inspect.isasyncgenfunction(func):

        @functools.wraps(func)
        async def async_generator_wrapper(*args: Any, **kwargs: Any) -> AsyncGenerator[Any, None]:
            logger.info(
                "function.start function=%s target_function=%s",
                f"{__name__}.async_generator_wrapper",
                function_name,
            )
            logger.info("function.start function=%s", function_name)
            try:
                async for item in func(*args, **kwargs):
                    yield item
            except Exception:
                logger.exception("function.error function=%s", function_name)
                raise
            finally:
                logger.info("function.end function=%s", function_name)
                logger.info(
                    "function.end function=%s target_function=%s",
                    f"{__name__}.async_generator_wrapper",
                    function_name,
                )

        logger.info(
            "function.end function=%s target_function=%s",
            f"{__name__}.log_function",
            function_name,
        )
        return cast(F, async_generator_wrapper)

    if inspect.iscoroutinefunction(func):

        @functools.wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            logger.info(
                "function.start function=%s target_function=%s",
                f"{__name__}.async_wrapper",
                function_name,
            )
            logger.info("function.start function=%s", function_name)
            try:
                return await cast(Callable[..., Awaitable[Any]], func)(*args, **kwargs)
            except Exception:
                logger.exception("function.error function=%s", function_name)
                raise
            finally:
                logger.info("function.end function=%s", function_name)
                logger.info(
                    "function.end function=%s target_function=%s",
                    f"{__name__}.async_wrapper",
                    function_name,
                )

        logger.info(
            "function.end function=%s target_function=%s",
            f"{__name__}.log_function",
            function_name,
        )
        return cast(F, async_wrapper)

    @functools.wraps(func)
    def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.info(
            "function.start function=%s target_function=%s",
            f"{__name__}.sync_wrapper",
            function_name,
        )
        logger.info("function.start function=%s", function_name)
        try:
            return func(*args, **kwargs)
        except Exception:
            logger.exception("function.error function=%s", function_name)
            raise
        finally:
            logger.info("function.end function=%s", function_name)
            logger.info(
                "function.end function=%s target_function=%s",
                f"{__name__}.sync_wrapper",
                function_name,
            )

    logger.info(
        "function.end function=%s target_function=%s",
        f"{__name__}.log_function",
        function_name,
    )
    return cast(F, sync_wrapper)

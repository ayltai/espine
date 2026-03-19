from espinenode.configs import DEBUG_ENABLED


def log_debug(message: str) -> None:
    if DEBUG_ENABLED:
        print(f'[DEBUG] {message}')


def log_error(e: Exception) -> None:
    if DEBUG_ENABLED:
        print(f'[ERROR] {type(e).__name__}: {e}')

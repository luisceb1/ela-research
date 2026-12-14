"""Free-disk reserve guard, as repeated in several pilot scripts."""
import shutil


def require_free_space(path, reserve_bytes, additional_bytes=0):
    """Raise RuntimeError unless free space at ``path`` covers reserve + additional."""
    free = shutil.disk_usage(path).free
    if free - additional_bytes < reserve_bytes:
        raise RuntimeError(
            f"Free disk reserve: {free} bytes free, need {reserve_bytes} "
            f"plus {additional_bytes} requested")
    return free

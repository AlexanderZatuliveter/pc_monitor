import subprocess

from sender.config import GPU_QUERY_TIMEOUT_SEC


def get_gpu_load():
    """Получает % загрузки NVIDIA GPU."""
    try:
        out = subprocess.check_output(
            [
                'nvidia-smi',
                '--query-gpu=utilization.gpu',
                '--format=csv,noheader,nounits',
            ],
            stderr=subprocess.DEVNULL,
            timeout=GPU_QUERY_TIMEOUT_SEC,
        )
        return round(float(out.decode('utf-8').strip()))
    except Exception:
        return 0

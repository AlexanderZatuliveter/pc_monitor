import subprocess

from sender.config import GPU_QUERY_TIMEOUT_SEC


def get_gpu_stats():
    """Возвращает (utilization %, temperature °C). temp — None, если GPU недоступен."""
    try:
        out = subprocess.check_output(
            [
                'nvidia-smi',
                '--query-gpu=utilization.gpu,temperature.gpu',
                '--format=csv,noheader,nounits',
            ],
            stderr=subprocess.DEVNULL,
            timeout=GPU_QUERY_TIMEOUT_SEC,
        )
        load_s, temp_s = out.decode('utf-8').strip().split(',')
        return round(float(load_s.strip())), round(float(temp_s.strip()))
    except Exception:
        return 0, None

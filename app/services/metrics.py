from threading import Lock

# shortcut: counts are per process and reset on restart, move them to Redis for several workers
_lock = Lock()
_counts = {"cache": 0, "model": 0, "fallback": 0}
_total_ms = {"cache": 0, "model": 0, "fallback": 0}


def record(source: str, latency_ms: int) -> None:
    with _lock:
        _counts[source] += 1
        _total_ms[source] += latency_ms


def get_metrics() -> dict:
    """How many answers came from each source, and how long they took on average."""
    with _lock:
        total = sum(_counts.values())
        return {
            "requests": total,
            "cache_hit_rate": round(_counts["cache"] / total, 3) if total else 0.0,
            "sources": {
                source: {
                    "count": count,
                    "average_ms": round(_total_ms[source] / count) if count else 0,
                }
                for source, count in _counts.items()
            },
        }

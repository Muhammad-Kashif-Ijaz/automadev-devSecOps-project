from dataclasses import dataclass


@dataclass(frozen=True)
class CostInput:
    project_name: str
    replicas: int
    cpu_millicores: int
    memory_mib: int
    storage_gib: int
    database_size: str = "small"


DATABASE_MONTHLY_COST = {
    "none": 0.0,
    "small": 18.0,
    "medium": 65.0,
    "large": 180.0,
}


def estimate_monthly_cost(data: CostInput) -> dict:
    compute = data.replicas * ((data.cpu_millicores / 1000) * 20.0 + (data.memory_mib / 1024) * 8.0)
    storage = data.storage_gib * 0.12
    database = DATABASE_MONTHLY_COST.get(data.database_size, DATABASE_MONTHLY_COST["small"])
    monitoring = max(8.0, data.replicas * 2.5)
    network = max(5.0, data.replicas * 1.25)
    total = compute + storage + database + monitoring + network

    return {
        "project": data.project_name,
        "currency": "USD",
        "monthly_estimate": round(total, 2),
        "breakdown": {
            "compute": round(compute, 2),
            "storage": round(storage, 2),
            "database": round(database, 2),
            "monitoring": round(monitoring, 2),
            "network": round(network, 2),
        },
        "optimization_tips": [
            "Use autoscaling minimums only as high as business traffic requires.",
            "Right-size requests and limits from Prometheus usage data.",
            "Move non-production environments to scheduled scale-down windows.",
        ],
    }

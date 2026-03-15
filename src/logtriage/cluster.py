from typing import Dict, Iterable, List

from .model import Cluster, LogEvent


def update_cluster(cluster: Cluster, event: LogEvent, *, max_samples: int) -> None:
    cluster.count += 1
    cluster.levels[event.level] += 1

    if event.timestamp:
        if cluster.first_ts is None:
            cluster.first_ts = event.timestamp
        cluster.last_ts = event.timestamp

    if len(cluster.samples) < max_samples:
        cluster.samples.append(event.message)


def build_clusters(parsed_chunks: List[List[tuple[int, LogEvent]]], *, max_samples: int) -> Dict[tuple[str, str], Cluster]:
    clusters: Dict[tuple[str, str], Cluster] = {}
    for chunk_result in parsed_chunks:
        for _, event in chunk_result:
            key = (event.component, event.normalized)
            cluster = clusters.get(key)
            if cluster is None:
                cluster = Cluster(component=event.component, signature=event.normalized)
                clusters[key] = cluster
            update_cluster(cluster, event, max_samples=max_samples)
    return clusters


def select_top_clusters(clusters: Iterable[Cluster], *, top_n: int, min_count: int, min_severity: int) -> List[Cluster]:
    filtered = [c for c in clusters if c.count >= min_count and c.max_severity() >= min_severity]
    filtered.sort(key=lambda c: (c.max_severity(), c.count), reverse=True)
    return filtered[:top_n]

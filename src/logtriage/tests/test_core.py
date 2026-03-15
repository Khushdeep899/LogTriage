import unittest

from src.logtriage.cluster import build_clusters, select_top_clusters
from src.logtriage.model import Cluster, severity_score
from src.logtriage.parser import normalize_message, parse_line, parse_chunk


class _Tests(unittest.TestCase):
    def test_normalize_masks_uuid_ip_num(self):
        msg = "user=abc id=550e8400-e29b-41d4-a716-446655440000 ip=10.1.2.3 retries=12"
        norm = normalize_message(msg)
        self.assertIn("<UUID>", norm)
        self.assertIn("<IP>", norm)
        self.assertIn("<NUM>", norm)

    def test_parse_line_basic(self):
        line = "2026-01-25 12:34:56.789 INFO auth: login ok user=bob"
        evt = parse_line(line)
        self.assertIsNotNone(evt)
        assert evt is not None
        self.assertEqual(evt.level, "INFO")
        self.assertEqual(evt.component, "auth")
        self.assertIn("login ok", evt.message)

    def test_cluster_counts(self):
        lines = [
            "ERROR api: timeout contacting 10.0.0.1 after 100ms",
            "ERROR api: timeout contacting 10.0.0.2 after 120ms",
            "INFO api: healthy",
        ]
        chunks = [parse_chunk(lines, 1)]
        clusters = build_clusters(chunks, max_samples=2)
        timeout_keys = [k for k in clusters.keys() if k[0] == "api" and "timeout" in k[1]]
        self.assertEqual(len(timeout_keys), 1)
        self.assertEqual(clusters[timeout_keys[0]].count, 2)

    def test_select_top_filters_by_severity(self):
        c1 = Cluster(component="x", signature="a", count=5)
        c1.levels["INFO"] = 5
        c2 = Cluster(component="x", signature="b", count=3)
        c2.levels["ERROR"] = 3
        top = select_top_clusters([c1, c2], top_n=10, min_count=3, min_severity=severity_score("WARN"))
        self.assertEqual(len(top), 1)
        self.assertEqual(top[0].signature, "b")

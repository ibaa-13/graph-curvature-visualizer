import unittest

import networkx as nx

from curvatures import bakry_emery, ollivier
from main import app


class CurvatureTests(unittest.TestCase):
    def test_regular_graphs(self):
        for graph, edge, vertex in [
            (nx.cycle_graph(6), 0, 0),
            (nx.complete_graph(4), 2 / 3, 3),
            (nx.path_graph(2), 1, 2),
        ]:
            with self.subTest(graph=graph):
                edges = ollivier.compute(graph)
                nodes = bakry_emery.compute(graph)
                self.assertEqual(len(edges), graph.number_of_edges())
                self.assertEqual(set(nodes), set(graph))
                for value in edges.values():
                    self.assertAlmostEqual(value, edge)
                for value in nodes.values():
                    self.assertAlmostEqual(value, vertex)

    def test_bridge(self):
        graph = nx.barbell_graph(3, 0)
        values = ollivier.compute(graph)
        self.assertAlmostEqual(values[2, 3], -1 / 3)
        self.assertAlmostEqual(values[0, 1], 3 / 4)
        self.assertAlmostEqual(values[0, 2], 5 / 12)
        self.assertAlmostEqual(bakry_emery.compute(graph)[2], 1 - 3**0.5)

    def test_idleness_endpoints(self):
        graph = nx.path_graph(2)
        for alpha in (0, 1):
            self.assertAlmostEqual(ollivier.compute(graph, alpha=alpha)[0, 1], 0)

    def test_isolated_vertex_does_not_distort_range(self):
        response = app.test_client().post("/api/curvature", json={
            "curvature": "bakry-emery",
            "nodes": ["a", "b", "c"],
            "edges": [{"source": "b", "target": "a"}],
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual([v["id"] for v in response.json["values"]], ["a", "b"])
        self.assertAlmostEqual(response.json["stats"]["max"], 2)

    def test_bad_requests(self):
        edge = {"id": "e", "source": "a", "target": "b"}
        for payload in [
            [], [1], {"alpha": "nan"}, {"alpha": True}, {"alpha": 2},
            {"nodes": [None]}, {"nodes": ["a", "b", "e"], "edges": [edge]},
            {"nodes": ["a", "b", "c"], "edges": [edge, dict(edge, target="c")]},
            {"nodes": ["a", "b"], "edges": [edge, dict(edge, id="f")]},
            {"nodes": list(range(201))}, {"curvature": "vertex-template"},
        ]:
            with self.subTest(payload=payload):
                response = app.test_client().post("/api/curvature", json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.json)

    def test_editor_and_catalog(self):
        client = app.test_client()
        self.assertIn(b'id="compute"', client.get("/").data)
        methods = client.get("/api/curvatures").json["curvatures"]
        self.assertEqual({m["id"] for m in methods if m["available"]},
                         {"ollivier", "bakry-emery"})
        self.assertTrue(all("compute" not in m for m in methods))

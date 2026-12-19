"""Exercise the public planner and checker, including adverse audit inputs."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "check_performance_coverage.py"


def method(name):
    return (ROOT / "references" / (name + ".md")).read_text(encoding="utf-8")


class CoverageTests(unittest.TestCase):
    def call(self, action, data, code=0):
        raw = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
        proc = subprocess.run([sys.executable, "-X", "utf8", "-B", str(CLI), action],
                              input=raw.encode(), cwd=ROOT, capture_output=True, timeout=8)
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        return json.loads(proc.stdout)

    def scope(self, variants, checks=None):
        op = dict(entry="打开分轨预览", source="播放控制器", variants=variants, checks=checks or {})
        return dict(revision="r1", operations={"preview": op})

    def document(self, variants, checks=None):
        scope = self.scope(variants, checks)
        plan = self.call("plan", scope)
        return dict(scope=scope, fingerprint=plan["fingerprint"], evidence={
            key: dict(level="user", source="render trace " + key, run="R1", input="two tracks",
                      path="timeline > mix", result="both tracks audible", elapsed_ms=14,
                      work=dict(incremental=1, rebuild=0))
            for key in plan["scenarios"]
        })

    def test_combined_inventory_detects_an_omitted_cross_case(self):
        doc = self.document(["stream", "range", "combined", "switch", "repeat"])
        self.assertEqual({k.split("/")[1] for k in doc["evidence"]}, {
            "first", "repeat", "update", "burst", "settle", "hit", "overlap", "miss",
            "resize", "return", "switch", "resume", "combined", "update_while_away"})
        del doc["evidence"]["preview/update_while_away"]
        self.assertEqual(self.call("check", doc, 1)["missing"], ["preview/update_while_away"])

    def test_simple_scope_has_no_unrelated_requirements(self):
        result = self.call("check", self.document([]))
        self.assertEqual(result["expected"], 1)
        self.assertEqual(result["by_level"]["user"], ["preview/first"])
        self.assertEqual(result["scope"], "declared-scenarios-only")

    def test_different_evidence_planes_cannot_hide_missing_delivery(self):
        doc = self.document(["stream"])
        rows = doc["evidence"]
        for case, level in zip(("first", "update", "burst"), ("unknown", "static", "isolated")):
            rows["preview/" + case] = dict(level=level, source="module", next="play through mixer")
        row = rows["preview/settle"]
        del row["elapsed_ms"]
        row.update(level="entry", next="wait for actual output")
        result = self.call("check", doc, 1)
        self.assertEqual(set(result["unverified"]), set(rows))
        self.assertEqual(result["missing"], [])

    def test_bypassed_route_is_visible_even_with_fast_correct_output(self):
        doc = self.document(["stream"], {"update": {"incremental": [1, None], "rebuild": [0, 0]}})
        self.call("check", doc)
        row = doc["evidence"]["preview/update"]
        row["work"] = {"incremental": 0, "rebuild": 1}
        result = self.call("check", doc, 1)
        self.assertEqual(set(result["deviations"]["preview/update"]), {"incremental", "rebuild"})
        row["work"] = {"incremental": 1}
        result = self.call("check", doc, 1)
        self.assertEqual(result["unverified"]["preview/update"], ["unmeasured:rebuild"])

    def test_deleting_a_planned_operation_invalidates_the_fingerprint(self):
        doc = self.document(["repeat"])
        doc["scope"]["operations"]["preview"]["variants"] = []
        del doc["evidence"]["preview/repeat"]
        self.assertIn("scope changed", self.call("check", doc, 2)["error"])

    def test_empty_duplicate_unknown_and_invalid_fields_fail_closed(self):
        for bad in ({"revision": "r", "operations": {}}, self.scope(["fast"]),
                    self.scope(["stream", "stream"]), self.scope([], {"hit": {"fetch": [0, 1]}}),
                    self.scope([], {"first": {"read": [5, 2]}}), '{"x":1,"x":2}'):
            self.call("plan", bad, 2)
        doc = self.document([])
        row = doc["evidence"]["preview/first"]
        for value in (float("nan"), -1, True, "0", None):
            row["work"] = {"calls": value}
            self.call("check", doc, 2)
        row["work"] = {"calls": 2}
        row["path"] = "  "
        self.call("check", doc, 2)

    def test_audit_reaches_planning_then_reconciliation(self):
        audit = method("project-audit").split("## 8. 审计性能、资源与规模")[1].split("## 9.")[0]
        self.assertIn("先生成场景再取证", audit)
        performance = method("project-performance-governance")
        self.assertLess(performance.index("选取探针前"), performance.index("operation-cost-and-value.md"))
        cost = method("operation-cost-and-value").split("## 3. 从正式操作生成场景")[1]
        self.assertIn("scripts/check_performance_coverage.py plan", cost)
        self.assertIn("绕过上层选择逻辑", cost)
        self.assertIn("重新传输和重算", method("cache-media-and-network-performance"))
        self.assertIn("计划指纹", method("project-audit-release-and-evidence"))

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REVIEW = SKILL_ROOT / "scripts" / "production_storage_review.py"
TEMPLATES = SKILL_ROOT / "scripts" / "project_templates.py"


def write_storage_fixture(project: Path) -> dict:
    """Create static declarations, deliberately not a working storage system."""
    (project / "src").mkdir()
    (project / "tests").mkdir()
    (project / ".project-steward").mkdir()
    (project / "src" / "producer.py").write_text(
        "raise AssertionError('Static review must not execute project code')\n"
        "def require_storage_budget():\n    pass\n\n"
        "def list_storage_roots():\n    pass\n\n"
        "def allocated_bytes():\n    pass\n\n"
        "def file_identity():\n    pass\n\n"
        "def consume_artifact():\n    pass\n\n"
        "def write_storage_inventory():\n    pass\n",
        encoding="utf-8",
    )
    (project / "tests" / "test_storage.py").write_text(
        "raise AssertionError('Static review must not run project tests')\n"
        "def test_budget():\n    pass\n", encoding="utf-8"
    )
    contract = {
        "protocol": "project-steward-production-storage-contract",
        "version": 3,
        "project_id": "fixture",
        "policy": {
            "unknown_peak": "block",
            "outside_owned_roots": "block",
            "over_budget": "block",
            "cleanup_without_authorization": "report-only",
        },
        "producers": [{
            "id": "fixture-producer",
            "root_source": {
                "kind": "runtime-config",
                "value": "FIXTURE_STORAGE_ROOT",
                "ownership": {
                    "scope": "project-owned-external",
                    "project_namespace": "fixture",
                    "approved_root_source": "user-environment-policy:tools_root",
                    "fallback": "block",
                },
            },
            "artifact_classes": ["cache", "temporary", "evidence"],
            "peak_estimate": {
                "source": "src/producer.py:require_storage_budget", "unknown_behavior": "block"
            },
            "budget": {
                "maximum_managed_bytes_source": "runtime-config:max_bytes",
                "minimum_free_bytes_source": "runtime-config:min_free_bytes",
                "registered_roots_inventory_source": "src/producer.py:list_storage_roots",
                "filesystem_allocated_bytes_source": "src/producer.py:allocated_bytes",
                "managed_object_identity_source": "src/producer.py:file_identity",
            },
            "reuse": {"required": True, "identity": "content hash and producer version"},
            "lifecycle": {
                "preflight": "require_storage_budget",
                "finalization": "write_storage_inventory",
                "interruption": "retain owned manifest and report exact candidates",
            },
            "consumer_sources": ["src/producer.py:consume_artifact"],
            "manifest": {
                "source": "src/producer.py:write_storage_inventory",
                "terminal_states": ["succeeded", "failed", "interrupted"],
                "cleanup_authorization": "report-only",
            },
            "implementation_files": ["src/producer.py"],
            "test_files": ["tests/test_storage.py"],
            "enforcement": {
                "file": "src/producer.py",
                "tokens": ["require_storage_budget", "write_storage_inventory"],
            },
        }],
    }
    (project / ".project-steward" / "storage-contract.json").write_text(
        json.dumps(contract, indent=2), encoding="utf-8"
    )
    return contract


class ProductionStorageGovernanceTests(unittest.TestCase):
    def test_agent_file_permission_does_not_redefine_product_cleanup(self) -> None:
        method = (SKILL_ROOT / "references" / "production-storage-governance.md").read_text(
            encoding="utf-8"
        )
        scope = method.split("### Agent 文件操作授权与产品生命周期分开", 1)[1].split(
            "### 容量口径必须绑定对象身份", 1
        )[0]
        for item in (
            "repository-directory-governance.md", "产品合同决定",
            "分别记录两者的来源与作用范围", "只限制它实际执行的文件操作",
            "不能据此给产品新增确认页、归档功能或存储阻塞",
            "不能用归档替代用户要求的删除",
            "不证明产品的正式删除命令或既有自动清理策略缺少授权",
            "产品合同明确要求每次确认删除时", "产品已有用户明确启用的保留策略",
        ):
            with self.subTest(item=item):
                self.assertIn(item, scope)
        self.assertNotIn("用户或项目要求删除逐次授权时", method)
        contract = method.split("## 1.", 1)[1].split("## 2.", 1)[0]
        self.assertIn("本轮 Agent 文件操作权限另列", contract)
        self.assertIn("产品清理策略要求的权限不成立", contract)

    def test_template_plan_adopt_verify_and_upgrade_keep_runtime_pending(self) -> None:
        with tempfile.TemporaryDirectory(prefix="project-steward-storage-lifecycle-") as temporary:
            project = Path(temporary)
            contract = write_storage_fixture(project)
            contract_path = project / ".project-steward" / "storage-contract.json"
            profile_path = project / ".project-steward" / "project.json"

            def call(command: str) -> tuple[subprocess.CompletedProcess, dict]:
                args = [sys.executable, str(TEMPLATES), command, str(project), "--compact"]
                if command in {"plan", "adopt"}:
                    args += ["--template", "managed-runtime-artifacts"]
                completed = subprocess.run(
                    args, cwd=SKILL_ROOT, check=False, capture_output=True, text=True, encoding="utf-8"
                )
                self.assertTrue(completed.stdout, completed.stderr)
                return completed, json.loads(completed.stdout)

            def storage_check(verification: dict) -> dict:
                return next(
                    item for item in verification["checks"]
                    if item["id"] == "runtime-artifact-contract-present"
                )

            planned, plan = call("plan")
            self.assertEqual(0, planned.returncode)
            self.assertEqual("passed", plan["preflight"]["status"])
            self.assertFalse(profile_path.exists())
            adopted, result = call("adopt")
            self.assertEqual(0, adopted.returncode)
            self.assertEqual("adopted", result["status"])
            verified, result = call("verify")
            self.assertEqual(0, verified.returncode)
            verification = result["verification"]
            self.assertEqual("static", verification["verification_level"])
            evidence = storage_check(verification)["evidence"]
            self.assertEqual("static_checks_passed", evidence["status"])
            self.assertEqual("not_run", evidence["runtime_verification"]["status"])
            self.assertTrue(verification["manual_verification_required"])
            self.assertTrue({
                "runtime-artifact-real-producer-chain", "runtime-artifact-interruption-chain"
            }.issubset({item["id"] for item in verification["manual_verification"]}))

            profile = json.loads(profile_path.read_text(encoding="utf-8"))
            pin = next(item for item in profile["templates"] if item["id"] == "managed-runtime-artifacts")
            pin["version"] = "0.9.0"
            pin["sha256"] = "0" * 64
            profile_path.write_text(json.dumps(profile), encoding="utf-8")
            previous_profile = profile_path.read_bytes()
            contract["version"] = 2
            contract_path.write_text(json.dumps(contract), encoding="utf-8")
            previous_contract = contract_path.read_bytes()
            verified, result = call("verify")
            self.assertEqual(1, verified.returncode)
            self.assertIn("version", {item["kind"] for item in result["verification"]["drift"]})
            self.assertEqual(
                "contract_version_mismatch",
                storage_check(result["verification"])["evidence"]["error_code"],
            )
            _, plan = call("plan")
            self.assertEqual("failed", plan["preflight"]["status"])
            blocked, result = call("upgrade")
            self.assertEqual(1, blocked.returncode)
            self.assertEqual("blocked", result["status"])
            self.assertEqual(previous_profile, profile_path.read_bytes())
            self.assertEqual(previous_contract, contract_path.read_bytes())

            contract["version"] = 3
            contract_path.write_text(json.dumps(contract), encoding="utf-8")
            _, plan = call("plan")
            self.assertEqual("passed", plan["preflight"]["status"])
            upgraded, result = call("upgrade")
            self.assertEqual(0, upgraded.returncode)
            self.assertEqual("upgraded", result["status"])
            self.assertTrue(result["verification"]["manual_verification_required"])
            self.assertEqual(
                "not_run",
                storage_check(result["verification"])["evidence"]["runtime_verification"]["status"],
            )
            verified, result = call("verify")
            self.assertEqual(0, verified.returncode)
            self.assertEqual([], result["verification"]["drift"])

    def test_skill_routes_storage_prevention_to_one_method(self) -> None:
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        reference = (SKILL_ROOT / "references" / "production-storage-governance.md").read_text(
            encoding="utf-8"
        )

        self.assertIn("生产存储预防与审查", skill)
        self.assertGreaterEqual(skill.count("references/production-storage-governance.md"), 2)
        directory_route = skill.split("## 项目目录治理", 1)[1].split("## 项目基线与模板", 1)[0]
        self.assertIn("references/production-storage-governance.md", directory_route)
        for phrase in (
            "产物归位门槛唯一决定",
            "项目拥有的外部工作根",
            "批准根和稳定项目命名空间下",
            "项目外无所有者的任务产物为零",
            "旧 v2 又缺少外部根所有权、正式消费者与终态清单来源",
            "事先预防必须发生在首个大文件之前",
            "获准实施时必须写进生产项目",
            ".project-steward/storage-contract.json",
            "scripts/production_storage_review.py",
            "不能让 Project Steward 的脚本成为运行时代理",
            "候选归属体积不等于可回收体积",
            "文件系统分配体积",
            "受管唯一对象体积",
            "实际回收结果",
            "最后一个写入同一登记根的生产者",
            "枚举结果不是事务快照",
            "精确返回 not-found",
            "权限、损坏、身份漂移和其它 I/O 错误继续失败",
            "不能统一忽略成临时文件消失",
            "只有新鲜稳定重扫与生产者终态清单一致时才能宣告成功",
        ):
            self.assertIn(phrase, reference)

    def test_storage_estimates_actual_representation_and_overlapping_peaks(self) -> None:
        method = (SKILL_ROOT / "references" / "production-storage-governance.md").read_text(encoding="utf-8")
        contract = method.split("### 按实际落盘表示与同时峰值准入", 1)[1].split("## 3.", 1)[0]
        for detail in (
            "实际写出的表示、选中媒体流、码率与单位、时长、并发数及临时文件",
            "按所在卷计算同时存在的分配峰值",
            "流式压缩输出不能按全片未压缩帧总量预留磁盘",
            "实际落盘的原始帧仍须计入", "复制、封装、替换或跨卷发布",
            "不能机械相加互不重叠阶段", "运行时实际采用的参数与表示",
        ):
            with self.subTest(detail=detail):
                self.assertIn(detail, contract)

    def test_unknown_output_has_enforceable_incremental_limits_and_two_sided_cases(self) -> None:
        method = (SKILL_ROOT / "references" / "production-storage-governance.md").read_text(encoding="utf-8")
        preflight = method.split("## 2.", 1)[1].split("## 3.", 1)[0]
        self.assertIn("预计峰值没有可执行上界", method.split("## 2.", 1)[0])
        for detail in (
            "单文件与整轮硬上限、预留块和最大写入突发量",
            "在每次扩大前原子核对并发预留", "越界写入之前停止",
            "不能只靠事后轮询", "分块也不能绕过整轮容量上限",
            "合法的压缩或流式任务应在足够空间下通过",
            "真正不足、并发争用或预留增长触顶", "实际分配峰值、拒绝原因及失败保留",
            "不以消除误报为由关闭容量闸门",
        ):
            with self.subTest(detail=detail):
                self.assertIn(detail, preflight)

    def test_small_write_admission_cost_routes_to_one_storage_owner(self) -> None:
        references = SKILL_ROOT / "references"
        owner = references / "production-storage-governance.md"
        heading = "### 容量准入的成本与精确重扫"
        method = owner.read_text(encoding="utf-8")
        owners = [path for path in references.glob("*.md")
                  if heading in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, [owner])
        admission = method.split("## 2.", 1)[1].split("## 3.", 1)[0]
        self.assertEqual(admission.count(heading), 1)
        cost = admission.split(heading, 1)[1]
        media = (references / "cache-media-and-network-performance.md").read_text(encoding="utf-8")
        route = media.split("### 命中复用与实际写入分开准入", 1)[1].split("## 2.", 1)[0]
        self.assertIn("即使目标工件很小，也读取 `production-storage-governance.md`", route)
        self.assertIn("准入算法、保守上界和精确计量由该方法唯一拥有", route)
        for clause in (
            "准入到结算的总成本",
            "不等于每次小额写入都递归遍历全部登记根",
            "没有相关准入成本时，不为优化新增账本或后台扫描设施",
        ):
            with self.subTest(clause=clause):
                self.assertIn(clause, cost)

    def test_admission_reuse_keeps_conservative_and_exact_capacity_cases(self) -> None:
        method = (SKILL_ROOT / "references" / "production-storage-governance.md").read_text(
            encoding="utf-8"
        )
        cost = method.split("### 容量准入的成本与精确重扫", 1)[1].split("## 3.", 1)[0]
        for clause in (
            "全部相关生产者受同一计量协议约束",
            "已实现写入与在途预留在原子边界内计入或结算",
            "实际写入前仍核对目标卷剩余空间和新增峰值",
            "只会高估、不会低估",
            "硬链接存在本身不要求每次全局精确重扫",
            "根集合变化、身份失效、记录缺失或损坏",
            "中断后未结算的预留",
            "先按稳定文件身份精确去重，再作容量判定",
            "无法取得可靠计量时仍拒绝，真正不足时仍在越界前停止",
            "只增加无关项目数与共享对象分布",
            "共享重复计数误拒绝、真实超限、并发预留与中断未结算",
        ):
            with self.subTest(clause=clause):
                self.assertIn(clause, cost)
        self.assertLess(cost.index("只会高估、不会低估"), cost.index("再作容量判定"))
        self.assertIn("不能为了提速关闭容量保护", cost)

    def test_explicit_template_writes_storage_decisions_into_project(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(TEMPLATES), "list", "--compact"],
            cwd=SKILL_ROOT,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        listed = json.loads(completed.stdout)
        template = next(item for item in listed["templates"] if item["id"] == "managed-runtime-artifacts")
        self.assertEqual("explicit-only", template["selection"])

        with tempfile.TemporaryDirectory(prefix="project-steward-storage-template-") as temporary:
            project = Path(temporary)
            write_storage_fixture(project)
            adopted = subprocess.run(
                [
                    sys.executable,
                    str(TEMPLATES),
                    "adopt",
                    str(project),
                    "--template",
                    "managed-runtime-artifacts",
                    "--compact",
                ],
                cwd=SKILL_ROOT,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(0, adopted.returncode, adopted.stderr)
            profile = json.loads(
                (project / ".project-steward" / "project.json").read_text(encoding="utf-8")
            )
            selected = {item["id"]: item["version"] for item in profile["templates"]}
            self.assertEqual("1.3.0", selected["managed-runtime-artifacts"])
            self.assertEqual("2.6.0", profile["catalog_version"])
            self.assertEqual(
                "required-and-blocking",
                profile["decisions"]["runtime_artifact_preflight"],
            )

    def test_review_reports_static_references_without_running_project(self) -> None:
        with tempfile.TemporaryDirectory(prefix="project-steward-storage-") as temporary:
            project = Path(temporary)
            contract = write_storage_fixture(project)
            contract_path = project / ".project-steward" / "storage-contract.json"
            contract_path.write_text(json.dumps(contract, indent=2), encoding="utf-8")

            passed = subprocess.run(
                [sys.executable, str(REVIEW), str(project), "--compact"],
                cwd=SKILL_ROOT,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(0, passed.returncode, passed.stderr)
            payload = json.loads(passed.stdout)
            self.assertEqual("project-steward-production-storage-review/v3", payload["schema"])
            self.assertEqual("static_checks_passed", payload["status"])
            self.assertEqual("static", payload["verification_level"])
            self.assertEqual("not_run", payload["runtime_verification"]["status"])
            self.assertEqual(
                {
                    "first-production",
                    "same-input-reuse",
                    "budget-rejection",
                    "interruption-recovery",
                    "external-root-ownership",
                    "manifest-consumer-closure",
                },
                set(payload["runtime_verification"]["required_checks"]),
            )
            self.assertEqual(
                hashlib.sha256(contract_path.read_bytes()).hexdigest(),
                payload["contract_identity"]["sha256"],
            )
            self.assertEqual(
                "src/producer.py:allocated_bytes",
                payload["producers"][0]["capacity_references"]["filesystem_allocated_bytes_source"],
            )
            self.assertEqual(
                "project-owned-external",
                payload["producers"][0]["root_source"]["scope"],
            )
            self.assertEqual(
                "user-environment-policy:tools_root",
                payload["producers"][0]["root_source"]["approved_root_source"],
            )
            self.assertEqual(
                ["src/producer.py:consume_artifact"],
                payload["producers"][0]["consumer_sources"],
            )

            contract["version"] = 2
            contract_path.write_text(json.dumps(contract, indent=2), encoding="utf-8")
            legacy = subprocess.run(
                [sys.executable, str(REVIEW), str(project), "--compact"],
                cwd=SKILL_ROOT,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(2, legacy.returncode)
            legacy_result = json.loads(legacy.stderr)
            self.assertEqual("contract_version_mismatch", legacy_result["error_code"])
            self.assertEqual(2, legacy_result["actual_contract"]["version"])
            self.assertEqual(3, legacy_result["supported_contract"]["version"])
            self.assertEqual(2, json.loads(contract_path.read_text(encoding="utf-8"))["version"])

            contract["version"] = 3
            del contract["producers"][0]["budget"]["filesystem_allocated_bytes_source"]
            contract_path.write_text(json.dumps(contract, indent=2), encoding="utf-8")
            missing_allocation = subprocess.run(
                [sys.executable, str(REVIEW), str(project), "--compact"],
                cwd=SKILL_ROOT,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(2, missing_allocation.returncode)
            self.assertIn("filesystem_allocated_bytes_source", missing_allocation.stderr)

            contract["producers"][0]["budget"]["filesystem_allocated_bytes_source"] = (
                "src/producer.py:allocated_bytes"
            )
            contract["producers"][0]["budget"]["managed_object_identity_source"] = (
                "src/producer.py:missing_identity"
            )
            contract_path.write_text(json.dumps(contract, indent=2), encoding="utf-8")
            missing_identity = subprocess.run(
                [sys.executable, str(REVIEW), str(project), "--compact"],
                cwd=SKILL_ROOT,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(2, missing_identity.returncode)
            self.assertIn("implementation token is absent", missing_identity.stderr)

            contract["producers"][0]["budget"]["managed_object_identity_source"] = (
                "src/producer.py:file_identity"
            )
            contract["producers"][0]["root_source"]["value"] = "D:/unowned"
            contract_path.write_text(json.dumps(contract, indent=2), encoding="utf-8")
            blocked = subprocess.run(
                [sys.executable, str(REVIEW), str(project), "--compact"],
                cwd=SKILL_ROOT,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(2, blocked.returncode)
            self.assertIn("stable config token", blocked.stderr)


if __name__ == "__main__":
    unittest.main()

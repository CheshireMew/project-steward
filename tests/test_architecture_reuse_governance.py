from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"
ARCHITECTURE_NAME = "architecture-cohesion-governance.md"
VERIFICATION_NAME = "architecture-cohesion-verification.md"
STATE_NAME = "active-state-projection-governance.md"
ARCHITECTURE = (REFERENCES / ARCHITECTURE_NAME).read_text(encoding="utf-8")
VERIFICATION = (REFERENCES / VERIFICATION_NAME).read_text(encoding="utf-8")
MAIN = (ROOT / "SKILL.md").read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


class ArchitectureReuseGovernanceTests(unittest.TestCase):
    def assert_details(self, text: str, *details: str) -> None:
        for detail in details:
            with self.subTest(detail=detail):
                self.assertIn(detail, text)

    def test_runtime_capabilities_are_reviewed_before_import_graph_projections(self) -> None:
        responsibility = section(ARCHITECTURE, "## 2. 建立职责与依赖图")
        runtime = responsibility.split("### 依赖图先核对输入与解析覆盖", 1)[0]
        self.assert_details(runtime,
            "构造注入、对象持有、闭包捕获和回调绑定",
            "比较实际使用与可到达能力",
            "组合根的合法装配单列",
            "无导入环不能证明宽对象依赖已经收窄")
        verification = section(VERIFICATION, "## 7. 真实验证")
        self.assert_details(verification,
            "正式组合根产生业务消费者",
            "注入依赖的实际能力与最终接口")

    def test_semantic_candidates_include_partial_flows_and_preserve_distinct_versions(self) -> None:
        comparison = section(ARCHITECTURE, "## 4. 识别真正的重复").split("### 转换合并", 1)[0]
        self.assert_details(comparison,
            "按决定、状态转换和调用形态生成",
            "不限变量名或整函数",
            "请求序号、错误回退和读写状态合并",
            "业务版本、草稿修订与请求代次按各自语义独立")
        self.assert_details(section(VERIFICATION, "## 7. 真实验证"),
            "不同命名和局部实现",
            "独立业务版本保留明确排除依据")

    def test_pure_reuse_closes_transitive_activation_and_routes_async_state(self) -> None:
        comparison = section(ARCHITECTURE, "## 4. 识别真正的重复").split("### 转换合并", 1)[0]
        self.assert_details(comparison,
            "传递依赖与构造副作用",
            "不得经包装器引入工作台、认证会话或资源启动",
            "应用政策留在适配器",
            f"异步查询复用读取 `{STATE_NAME}`")
        verification = section(VERIFICATION, "## 7. 真实验证")
        self.assert_details(verification,
            "共用 helper 经过真实包装链",
            "未激活无关会话或资源",
            f"`{STATE_NAME}` 唯一维护")

    def test_registration_rejection_is_atomic_within_its_namespace(self) -> None:
        registration = ARCHITECTURE.split("### 多入口操作共享一份绑定与请求收口", 1)[1].split("### 让异步工作流", 1)[0]
        self.assert_details(registration,
            "命名空间、存量绑定冲突与同批内部重复",
            "全部通过才提交",
            "拒绝时原表不变",
            "合法独立命名空间不合并")
        verification = section(VERIFICATION, "## 7. 真实验证")
        self.assert_details(verification,
            "已有绑定冲突与批内重复",
            "比较拒绝前后原表",
            "合法命名空间和成功注册",
            "预先构造的最终映射不算入口证据")

    def test_projection_and_unconfirmed_submission_checks_reach_unique_owners(self) -> None:
        methods = {path.name: path.read_text(encoding="utf-8") for path in REFERENCES.glob("*.md")}
        for anchor, owner, heading in (
            ("### Repository 边界按聚合所有权验收", "database-transaction-governance.md",
             "### 查询投影与局部写入命令"),
            ("### 多入口操作共享一份绑定与请求收口", "durable-operation-governance.md",
             "### 客户端未确认提交与服务端接受分开"),
        ):
            with self.subTest(owner=owner):
                boundary = ARCHITECTURE.split(anchor, 1)[1].split("\n### ", 1)[0]
                self.assertIn(f"`{owner}`", boundary)
                self.assertIn(heading.removeprefix("### "), boundary)
                self.assertEqual(
                    [name for name, text in methods.items() if heading in text.splitlines()],
                    [owner],
                )
                self.assertNotIn(heading, MAIN)

    def test_approved_mechanisms_have_reachable_unique_method_owners(self) -> None:
        route = MAIN.split("## 根因治理", 1)[1].split("## 外部工具兼容性", 1)[0]
        binding = next(line for line in route.splitlines() if "内聚、耦合、语义重复或上帝模块" in line)
        self.assertLess(binding.index(ARCHITECTURE_NAME), binding.index(VERIFICATION_NAME))
        self.assertIn("门槛未满足不得写入", binding)
        methods = {path.name: path.read_text(encoding="utf-8") for path in REFERENCES.glob("*.md")}
        for anchor in (
            "构造注入、对象持有、闭包捕获和回调绑定",
            "不限变量名或整函数",
            "应用政策留在适配器",
            "拒绝时原表不变",
        ):
            with self.subTest(anchor=anchor):
                self.assertEqual([name for name, text in methods.items() if anchor in text], [ARCHITECTURE_NAME])
        heading = "### 异步请求的全部副作用共享当前身份"
        self.assertEqual([name for name, text in methods.items() if heading in text.splitlines()], [STATE_NAME])


if __name__ == "__main__":
    unittest.main()

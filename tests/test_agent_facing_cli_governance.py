from __future__ import annotations

import unittest
from pathlib import Path

from test_project_audit_checklist import method_references, section


ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "SKILL.md"
METHOD = ROOT / "references" / "agent-facing-cli-governance.md"
CLI_TEXT = METHOD.read_text(encoding="utf-8")


class AgentFacingCLIGovernanceTests(unittest.TestCase):
    def test_cold_command_lifecycle_reaches_data_readiness_and_preserves_observers(self) -> None:
        body = section(METHOD, "### 独立命令先建立所需运行资源")
        self.assertIn("服务构造不等于已经启动", body)
        self.assertIn("命令自有资源与借用的常驻资源", body)
        self.assertIn("观察或帮助命令继续保持既有无启动边界", body)
        self.assertIn("没有预热内存或活动 Web 服务的新进程", body)
        self.assertEqual(method_references(body), ["data-consumption-contracts.md"])

    def test_external_agent_cli_has_one_prevention_route(self) -> None:
        router = section(MAIN, "## 角色与路由")
        route = next(line for line in router.splitlines() if line.endswith("改动前预防。"))
        self.assertIn("外部 Agent", route)
        target = METHOD.relative_to(ROOT).as_posix()
        self.assertEqual(MAIN.read_text(encoding="utf-8").count(target), 1)
        prevention = section(MAIN, "## 改动前预防")
        rule = next(line for line in prevention.splitlines() if target in line)
        trigger = rule.split(target, 1)[0]
        self.assertIn("面向外部 Agent 的项目 CLI", trigger)
        for action in ("新建", "扩展", "统一", "验收"):
            self.assertIn(action, trigger)
            self.assertIn(action, CLI_TEXT.split("## 1.", 1)[0])
        self.assertIn("references/structured-data-boundary.md", method_references(prevention))
        for heading in ("## 外部工具兼容性", "## 项目研究与讲解"):
            self.assertNotIn(target, method_references(section(MAIN, heading)))

    def test_operation_scope_reaches_discovery_execution_and_verification(self) -> None:
        scope = "### 按操作确定状态归属"
        instance = "### 操作获准的活动实例"
        for path in METHOD.parent.glob("*.md"):
            if path != METHOD:
                headings = path.read_text(encoding="utf-8").splitlines()
                self.assertFalse({scope, instance}.intersection(headings), path)

        entry = section(METHOD, "## 1. 先冻结外部消费者和入口边界")
        self.assertIn("现有命令、别名和脚本调用方", entry)
        ownership = section(METHOD, scope)
        self.assertIn(ownership, entry)
        for state in ("共享服务或可独立处理的数据", "个人持久化数据", "活动实例中的当前状态"):
            self.assertIn(f"| {state} |", ownership)

        contract = section(METHOD, "## 2. 一份命令合同拥有全部公开语义")
        row = next(line for line in contract.splitlines() if line.startswith("| 目标范围 |"))
        for field in ("数据归属", "是否需要活动实例", "授权范围", "结果回读入口"):
            self.assertIn(field, row)
        discovery = section(METHOD, "## 3. 注册表和能力发现是可执行真源")
        self.assertIn("目标范围", discovery)
        self.assertIn("查询能力目录本身不连接实例", discovery)

        actions = section(METHOD, instance)
        self.assertIn(actions, section(METHOD, "## 5. 只读、写入和长操作分别成立"))
        acceptance = section(METHOD, "## 6. 用确认计划逐项验收 CLI 边界")
        for rule, evidence in (
            ("未连接", "独立命令仍可用"),
            ("授权失效", "旧绑定不能继续使用"),
            ("不能改投", "只有获准实例执行"),
            ("预览保持只读", "旧计划不能覆盖新内容"),
            ("已发送但结果未知", "恢复时无重复写入"),
            ("保护后续人工编辑", "正常撤销及后续编辑保护"),
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, actions)
                self.assertIn(evidence, acceptance)
        self.assertIn("两个应隔离的用户或工作区", acceptance)
        self.assertIn("承诺保存时重新打开核对", acceptance)

    def test_method_keeps_external_agent_and_embedded_agent_separate(self) -> None:
        for fragment in (
            "Codex、Claude Code 等外部 Agent",
            "不把 Agent、模型调用、聊天界面或 Agent 编排层内置进产品",
            "项目调用第三方 CLI、SDK 或外部服务的兼容关系",
            "CLI 是应用边界外侧的薄适配器",
            "不直接实例化 repository",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, CLI_TEXT)

    def test_command_registry_owns_a_concrete_machine_contract(self) -> None:
        for fragment in (
            "稳定身份",
            "结构化输入模型",
            "正常结果的具体 JSON Schema",
            "数据库状态、worker、外部服务、凭据",
            "调用者提供的幂等身份",
            "稳定退出码与错误类型",
            "注册表和能力发现是可执行真源",
            "不能作为尚未完成输出建模的占位",
            "用其公开 Schema 校验",
            "不能用通用 `str(value)`",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, CLI_TEXT)

    def test_read_only_process_and_durable_boundaries_are_preserved(self) -> None:
        for fragment in (
            "stdout 一次调用只包含一个版本化结果文档",
            "业务日志、进度、调试堆栈和第三方库的 `print` 进入 stderr",
            "原样转发参数、标准流和退出码",
            "观察入口在创建目录、打开会隐式创建文件的数据库连接",
            "只有项目点名的初始化命令拥有这项状态改变",
            "等待业务任务或实际生产进入项目定义的终态",
            "超时只结束本次等待并返回准确状态",
            "人工处理终态",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, CLI_TEXT)

    def test_completion_claim_consumes_the_original_plan_and_cli_evidence(self) -> None:
        for fragment in (
            "实施计划或用户确认的命令面必须转换成完成账本",
            "计划承诺与稳定发现 ID",
            "CLI 边界测试的实际唯一身份",
            "让实际输出通过对应公开 Schema",
            "service 单元测试只证明下层",
            "替身通过不能写成真实服务已经可用",
            "总测试数、完整套件名称或相邻 service 测试通过",
            "只有每项计划承诺都有合法终态，才能回答“都做完了”",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, CLI_TEXT)


if __name__ == "__main__":
    unittest.main()

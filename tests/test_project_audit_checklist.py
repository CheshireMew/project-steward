from __future__ import annotations

import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
AUDIT = SKILL_ROOT / "references" / "project-audit.md"
RELEASE = SKILL_ROOT / "references" / "project-audit-release-and-evidence.md"


def section(path: Path, heading: str) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines.count(heading) != 1:
        raise AssertionError(f"Expected one section {heading!r} in {path.name}")
    start = lines.index(heading)
    level = len(heading) - len(heading.lstrip("#"))
    for end in range(start + 1, len(lines)):
        line = lines[end]
        depth = len(line) - len(line.lstrip("#"))
        if depth and line[depth:].startswith(" ") and depth <= level:
            return "\n".join(lines[start:end])
    return "\n".join(lines[start:])


def method_references(text: str) -> list[str]:
    return [
        value
        for value in text.split(chr(96))[1::2]
        if value.endswith(".md") and len(value.split()) == 1
    ]


class ProjectAuditChecklistTests(unittest.TestCase):
    def test_main_audit_entry_loads_both_owners_in_order(self) -> None:
        entry = section(SKILL_ROOT / "SKILL.md", "## 项目综合审计")
        owners = method_references(entry)[:2]
        self.assertEqual(
            owners,
            [
                "references/project-audit.md",
                "references/project-audit-release-and-evidence.md",
            ],
        )
        self.assertEqual(
            [(SKILL_ROOT / owner).resolve() for owner in owners],
            [AUDIT.resolve(), RELEASE.resolve()],
        )
        for owner in owners:
            self.assertTrue((SKILL_ROOT / owner).is_file(), owner)

    def test_checklist_topics_have_one_owner_under_their_audit_dimension(self) -> None:
        topics = (
            (AUDIT, "## 6. 审计数据与生命周期", "### 重复操作与请求重放"),
            (
                RELEASE,
                "### 公开验证器必须实际进入保证链",
                "#### 验证目标、副作用与恢复",
            ),
            (
                RELEASE,
                "## 11. 审计 README、许可证和日志",
                "### 派生清单与操作说明的一致性",
            ),
        )
        reference_lines = {
            path: path.read_text(encoding="utf-8").splitlines()
            for path in (SKILL_ROOT / "references").glob("*.md")
        }
        for owner, parent, topic in topics:
            with self.subTest(topic=topic):
                actual_owners = [
                    path for path, lines in reference_lines.items() if topic in lines
                ]
                self.assertEqual(actual_owners, [owner])
                self.assertIn(topic, section(owner, parent).splitlines())
                self.assertGreater(len(section(owner, topic).splitlines()), 2)

    def test_repeat_operation_check_separates_four_request_lifecycles(self) -> None:
        topic = section(AUDIT, "### 重复操作与请求重放")
        cases = [
            line[2:].split("：", 1)[0]
            for line in topic.splitlines()
            if line.startswith("- ")
        ]
        self.assertCountEqual(
            cases,
            [
                "活动中重复提交",
                "完成后再次发起",
                "取消或撤销后再次发起",
                "同一显式幂等键重放",
            ],
        )
        self.assertEqual(
            method_references(section(AUDIT, "## 6. 审计数据与生命周期")).count(
                "durable-operation-governance.md"
            ),
            1,
        )

    def test_restore_check_covers_absent_and_existing_targets_under_data_audit(self) -> None:
        topic = "### 备份与恢复的目标状态"
        lifecycle = section(AUDIT, "## 6. 审计数据与生命周期")
        self.assertIn(topic, lifecycle)
        owners = [path for path in (SKILL_ROOT / "references").glob("*.md")
                  if topic in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, [AUDIT])
        restore = section(AUDIT, topic)
        cases = [line.split("|")[1].strip() for line in restore.splitlines()
                 if line.startswith("| ")][2:]
        self.assertEqual(cases, [
            "目标父目录不存在", "目录存在、目标数据库缺失", "已有可用目标数据库",
            "备份损坏或不属于受支持的数据格式", "恢复中断或最终提交失败",
        ])
        self.assertIn("正式备份生产者、恢复 CLI/API、真实存储及当前业务消费者", restore)
        self.assertIn("没有备份或恢复承诺的项目不因此新增该能力", restore)

    def test_maintenance_and_model_capture_reach_their_existing_method_owners(self) -> None:
        lifecycle = section(AUDIT, "## 6. 审计数据与生命周期")
        self.assertIn("多个独立维护职责共用调度循环", lifecycle)
        self.assertEqual(method_references(lifecycle).count(
            "durable-operation-governance.md"), 1)
        logs = section(RELEASE, "## 11. 审计 README、许可证和日志")
        self.assertIn("本次判断涉及完整请求或响应留存", logs)
        self.assertIn("完整报文采集策略", logs)
        self.assertIn("log-audit-standard.md", method_references(logs))

    def test_existing_specialist_methods_are_reached_from_matching_dimensions(self) -> None:
        routes = (
            (
                AUDIT,
                "## 9. 审计兼容性、安装与外部边界",
                "user-environment-governance.md",
            ),
            (
                RELEASE,
                "## 10. 审计构建、测试和发布",
                "derived-artifact-governance.md",
            ),
            (
                RELEASE,
                "## 11. 审计 README、许可证和日志",
                "log-audit-standard.md",
            ),
            (
                RELEASE,
                "## 11. 审计 README、许可证和日志",
                "durable-operation-governance.md",
            ),
        )
        for owner, parent, target in routes:
            with self.subTest(parent=parent, target=target):
                references = method_references(section(owner, parent))
                self.assertIn(target, references)
                self.assertEqual(references.count(target), 1)
                resolved = (owner.parent / target).resolve()
                self.assertTrue(resolved.is_relative_to(SKILL_ROOT.resolve()))
                self.assertTrue(resolved.is_file(), target)

    def test_waiting_and_shared_limits_reach_the_existing_specialist_owners(self) -> None:
        lifecycle = section(AUDIT, "## 6. 审计数据与生命周期")
        for trigger in ("共享限制及等待状态说明", "存在周期读取、附属网络提示"):
            with self.subTest(trigger=trigger):
                self.assertIn(trigger, lifecycle)
        for target in (
            "active-state-projection-governance.md",
            "cache-media-and-network-performance.md",
        ):
            self.assertEqual(method_references(lifecycle).count(target), 1)
            self.assertTrue((AUDIT.parent / target).is_file())
        self.assertIn("不因没有缓存而跳过", lifecycle)


if __name__ == "__main__":
    unittest.main()

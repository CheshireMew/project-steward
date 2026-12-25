from __future__ import annotations

import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
AUDIT = SKILL_ROOT / "references" / "project-audit.md"
LIFECYCLE = AUDIT.parent / "project-audit-data-and-lifecycle.md"
RELEASE = SKILL_ROOT / "references" / "project-audit-release-and-evidence.md"
PREVENTION = SKILL_ROOT / "references" / "change-prevention.md"
DELIVERY = SKILL_ROOT / "references" / "change-prevention-delivery-boundaries.md"
DURABLE = SKILL_ROOT / "references" / "durable-operation-governance.md"
VERIFICATION = SKILL_ROOT / "references" / "durable-operation-verification.md"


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
            (LIFECYCLE, "## 6. 审计数据与生命周期", "### 重复操作与请求重放"),
            (LIFECYCLE, "## 6. 审计数据与生命周期", "### 外部数据的能力与结果覆盖"),
            (LIFECYCLE, "## 6. 审计数据与生命周期", "### 请求取消后的资源与容量"),
            (RELEASE, "## 10. 审计构建、测试和发布", "### 运行依赖按实际启用能力核对"),
            (RELEASE, "## 10. 审计构建、测试和发布", "### 网站部署核对完整访问链与检查目的"),
            (
                RELEASE,
                "### 网站部署核对完整访问链与检查目的",
                "#### 切换、已有客户端与观察窗口",
            ),
            (RELEASE, "## 10. 审计构建、测试和发布", "### 制品复用核对物理共享与迁移后的依赖"),
            (
                RELEASE,
                "### 公开验证器必须实际进入保证链",
                "#### 验证器先证明选中对象与完成条件",
            ),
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
        topic = section(LIFECYCLE, "### 重复操作与请求重放")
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
            method_references(section(LIFECYCLE, "## 6. 审计数据与生命周期")).count(
                "durable-operation-governance.md"
            ),
            1,
        )

    def test_restore_check_covers_absent_and_existing_targets_under_data_audit(self) -> None:
        topic = "### 备份与恢复的目标状态"
        lifecycle = section(LIFECYCLE, "## 6. 审计数据与生命周期")
        self.assertIn(topic, lifecycle)
        owners = [path for path in (SKILL_ROOT / "references").glob("*.md")
                  if topic in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, [LIFECYCLE])
        restore = section(LIFECYCLE, topic)
        cases = [line.split("|")[1].strip() for line in restore.splitlines()
                 if line.startswith("| ")][2:]
        self.assertEqual(cases, [
            "目标父目录不存在", "目录存在、目标数据库缺失", "已有可用目标数据库",
            "已有目标包含关联身份冲突",
            "备份损坏或不属于受支持的数据格式", "恢复中断或最终提交失败",
        ])
        self.assertIn("正式备份生产者、恢复 CLI/API、真实存储及当前业务消费者", restore)
        self.assertIn("没有备份或恢复承诺的项目不因此新增该能力", restore)

    def test_maintenance_and_model_capture_reach_their_existing_method_owners(self) -> None:
        lifecycle = section(LIFECYCLE, "## 6. 审计数据与生命周期")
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
                "### 网站部署核对完整访问链与检查目的",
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
                direct_route = section(owner, parent).split("\n### ", 1)[0]
                references = method_references(direct_route)
                self.assertIn(target, references)
                self.assertEqual(references.count(target), 1)
                resolved = (owner.parent / target).resolve()
                self.assertTrue(resolved.is_relative_to(SKILL_ROOT.resolve()))
                self.assertTrue(resolved.is_file(), target)

    def test_waiting_and_shared_limits_reach_the_existing_specialist_owners(self) -> None:
        lifecycle = section(LIFECYCLE, "## 6. 审计数据与生命周期")
        for trigger in ("共享限制及等待状态说明", "周期读取、附属网络提示",
                        "历史分页与来源回看窗口"):
            with self.subTest(trigger=trigger):
                self.assertIn(trigger, lifecycle)
        for target in (
            "active-state-projection-governance.md",
            "cache-media-and-network-performance.md",
        ):
            self.assertEqual(method_references(lifecycle).count(target), 1)
            self.assertTrue((AUDIT.parent / target).is_file())
        self.assertIn("不因没有缓存而跳过", lifecycle)

    def test_function_prerequisites_follow_actual_artifacts_across_entries(self) -> None:
        audit = section(AUDIT, "## 4. 审计功能与缺陷")
        self.assertIn("输入类型、处理后实际工件类型、动作必需数据：", audit)
        for clause in (
            "保存、转换和自动流水线按实际产物与动作必需数据判断",
            "核对界面、CLI/API 和自动入口一致",
            "不能只沿用来源声明或依赖无关对象",
        ):
            self.assertIn(clause, audit)
        owner = AUDIT.parent / "change-prevention-state-and-capability.md"
        self.assertEqual(method_references(audit).count(owner.name), 1)
        self.assertIn("“核心路径与可选能力”", audit)
        capability = section(owner, "## 核心路径与可选能力")
        self.assertIn("不能成为创建、打开、读取或完成主要任务的隐含前提", capability)

    def test_calculation_and_progress_checks_are_conditional_function_routes(self) -> None:
        function_audit = section(AUDIT, "## 4. 审计功能与缺陷")
        for trigger, owner in (
            ("涉及业务数值或期间计算时", PREVENTION),
            ("存在任务状态或进度输出时", AUDIT.parent / "task-progress-governance.md"),
        ):
            with self.subTest(trigger=trigger):
                clause = next(value for value in function_audit.split("。")
                              if trigger in value)
                self.assertEqual(method_references(clause), [owner.name])
                self.assertTrue(owner.is_file())
                self.assertEqual(method_references(function_audit).count(owner.name), 1)
        for heading in ("### 数值计算先明确业务口径", "### 周期计算先明确业务日历"):
            self.assertIn(f"“{heading[4:]}”", function_audit)
        self.assertIn("按实际运算选择检查，不展开无关组合", function_audit)
        self.assertIn("没有任务表面时不新增进度设施", function_audit)

    def test_new_method_topics_have_one_owner_and_keep_their_parent_scope(self) -> None:
        topics = (
            (AUDIT.parent / "cache-media-and-network-performance.md",
             "## 1. 内容复用与信任边界", "### 命中复用与实际写入分开准入"),
            (PREVENTION, "## 1. 先写行为差异", "### 数值计算先明确业务口径"),
            (PREVENTION, "## 1. 先写行为差异", "### 周期计算先明确业务日历"),
            (DELIVERY, "## 2. 找到真实边界", "### 关联数据合并先确定身份映射"),
            (DURABLE, "### 有界批次必须证明积压能够排空", "#### 通知扫描、投递与业务确认"),
            (DURABLE, "## 1. 先定义操作接受点", "### 批量回执与结果查询"),
            (DURABLE, "## 2. 身份、命名空间和输出分配", "### 同一对象的新一轮业务"),
            (DURABLE, "## 3. 物理事实先于账本声明", "### 多步外部操作与补偿"),
            (VERIFICATION, "## 9. 业务轮次、分步执行与批量结果", "### 同一对象再次发起"),
            (VERIFICATION, "## 9. 业务轮次、分步执行与批量结果", "### 逐步改变外部执行条件"),
            (VERIFICATION, "## 9. 业务轮次、分步执行与批量结果", "### 从批量受理追到最后一项"),
        )
        sources = {path: path.read_text(encoding="utf-8").splitlines()
                   for path in (SKILL_ROOT / "references").glob("*.md")}
        for owner, parent, heading in topics:
            with self.subTest(topic=heading):
                self.assertEqual([path for path, lines in sources.items()
                                  if heading in lines], [owner])
                self.assertIn(heading, section(owner, parent).splitlines())
                self.assertTrue(section(owner, heading).partition("\n")[2].strip())

    def test_restore_conflict_route_reaches_the_record_mapping_owner(self) -> None:
        restore = section(LIFECYCLE, "### 备份与恢复的目标状态")
        row = next(line for line in restore.splitlines()
                   if line.startswith("| 已有目标包含关联身份冲突 |"))
        self.assertEqual(method_references(row), [DELIVERY.name])
        self.assertIn("“关联数据合并先确定身份映射”", row)
        self.assertEqual(method_references(restore).count(DELIVERY.name), 1)

    def test_notification_scan_reaches_batch_owner_and_formal_verification(self) -> None:
        lifecycle = section(LIFECYCLE, "## 6. 审计数据与生命周期")
        scan = next(line for line in lifecycle.splitlines() if "恢复或通知扫描" in line)
        self.assertIn("有界批次与积压排空合同", scan)
        self.assertIn("投递回执与用户确认", scan)
        self.assertEqual(method_references(lifecycle).count(DURABLE.name), 1)
        entry = section(DURABLE, "## 6. 验收入口")
        self.assertEqual(method_references(entry), [VERIFICATION.name])
        evidence_heading = "## 5. 通知投递与用户确认"
        self.assertIn(evidence_heading,
                      section(VERIFICATION, "# 持久操作的真实验收").splitlines())
        self.assertTrue(section(VERIFICATION, evidence_heading).partition("\n")[2].strip())

    def test_resumed_architecture_review_uses_scope_and_evidence_before_dispatch(self) -> None:
        root = section(SKILL_ROOT / "SKILL.md", "## 根因治理")
        routes = [line for line in root.splitlines() if "审计架构链" in line]
        self.assertEqual(len(routes), 1)
        self.assertEqual(method_references(routes[0]), ["references/" + AUDIT.name])
        chain = section(AUDIT, "## 5. 审计架构链")
        common, sep, _ = chain.partition("### 运行时边界按实际表面加载")
        self.assertTrue(sep)
        for rule in ("业务轮次、等待期间的变更和恢复顺序", "只选能改变结果的条件",
                     "不应受影响的对照", "只读审计不触发写入", "未执行的交错列为待验证"):
            self.assertIn(rule, common)
        resume = next(line for line in common.splitlines() if line.startswith("中断后续查"))
        for check in ("原范围、当前版本和逐条证据", "遗漏入口", "仅有静态证据",
                      "修复影响的相邻路径", "复用有效证据", "重查因变更失效的结论",
                      "影响、复现条件和仍缺的证据"):
            self.assertIn(check, resume)

    def test_architecture_review_pairs_durable_decisions_with_real_observations(self) -> None:
        matrix = section(AUDIT, "### 运行时边界按实际表面加载")
        rows = [line for line in matrix.splitlines() if DURABLE.name in method_references(line)]
        self.assertEqual(len(rows), 1)
        self.assertEqual(method_references(rows[0]), [DURABLE.name])
        entry = section(DURABLE, "## 6. 验收入口")
        self.assertEqual(method_references(entry), [VERIFICATION.name])
        cases = (
            ("新一轮业务", "同一对象的新一轮业务", "同一对象再次发起",
             ("原请求重放、同轮重试", "隔离任务去重", "保留跨轮限制", "本轮可推进的任务"),
             ("成功、失败和取消", "同一对象和相同参数", "交错释放旧回调",
              "不得创建新轮次", "缺少本轮任务", "不得因此重复执行")),
            ("多步外部操作", "多步外部操作与补偿", "逐步改变外部执行条件",
             ("最后一次等待后", "启停、授权和目标归属", "自身操作引发的事件",
              "只影响本次结果的补偿", "保持未决"),
             ("最后一次外部读取", "失效步骤未发出", "资格不变的成功对照",
              "先让前一步实际生效", "新决定未被旧补偿撤销", "不能靠重发")),
            ("批量回执", "批量回执与结果查询", "从批量受理追到最后一项",
             ("实际受理集合", "持续查询的总请求量", "保留原回执", "未确认项保持未知"),
             ("提交次数及各轮查询次数", "限流或缺页", "提交次数不增加",
              "按子项身份核对", "查询失败不能计入业务失败", "不能虚构已受理批次")),
        )
        for trigger, rule, check, decisions, observations in cases:
            with self.subTest(trigger=trigger):
                surface, question = rows[0].split("|")[1:3]
                self.assertIn(trigger, surface + question)
                method = section(DURABLE, "### " + rule)
                evidence = section(VERIFICATION, "### " + check)
                for clause in decisions:
                    self.assertIn(clause, method)
                for clause in observations:
                    self.assertIn(clause, evidence)

    def test_runtime_audit_routes_receipt_state_and_global_refresh_gaps(self) -> None:
        matrix = section(AUDIT, "### 运行时边界按实际表面加载")
        for label, owner, details in (
            ("| 持久任务、队列", DURABLE.name, ("回执关联", "重试资格")),
            ("| 异步查询或保存反馈", "active-state-projection-governance.md",
             ("实际生效状态", "全局刷新")),
        ):
            row = next(line for line in matrix.splitlines() if line.startswith(label))
            self.assertEqual(method_references(row), [owner])
            for detail in details:
                self.assertIn(detail, row)
        lifecycle = section(LIFECYCLE, "## 6. 审计数据与生命周期")
        clause = next(line for line in lifecycle.splitlines() if "共享限制及等待状态说明" in line)
        self.assertIn("单项能力实际状态", clause)
        self.assertIn("全局刷新", clause)
        self.assertEqual(method_references(clause).count("active-state-projection-governance.md"), 1)


    def test_data_audit_entry_reaches_the_complete_lifecycle_owner(self) -> None:
        route = section(AUDIT, "## 6. 审计数据与生命周期")
        self.assertEqual(method_references(route), [LIFECYCLE.name])
        self.assertIn("完整读取该清单后", route)
        self.assertNotIn("### ", route)
        self.assertTrue(LIFECYCLE.is_file())
        checklist = section(LIFECYCLE, "## 6. 审计数据与生命周期")
        for heading in (
            "### 外部数据的能力与结果覆盖",
            "### 请求取消后的资源与容量",
            "### 备份与恢复的目标状态",
            "### 重复操作与请求重放",
            "### 恢复、编辑与终止的后续动作",
        ):
            with self.subTest(heading=heading):
                owners = [
                    path for path in LIFECYCLE.parent.glob("*.md")
                    if heading in path.read_text(encoding="utf-8").splitlines()
                ]
                self.assertEqual(owners, [LIFECYCLE])
                self.assertIn(heading, checklist.splitlines())

    def test_external_data_and_runtime_checks_consume_existing_contracts(self) -> None:
        routes = (
            (LIFECYCLE, "### 外部数据的能力与结果覆盖",
             ["data-consumption-contracts.md", PREVENTION.name]),
            (RELEASE, "### 运行依赖按实际启用能力核对",
             ["external-tool-compatibility.md"]),
        )
        for owner, heading, expected in routes:
            with self.subTest(heading=heading):
                references = method_references(section(owner, heading))
                self.assertEqual(references, expected)
                for target in references:
                    resolved = (owner.parent / target).resolve()
                    self.assertTrue(resolved.is_relative_to(SKILL_ROOT.resolve()))
                    self.assertTrue(resolved.is_file())

    def test_cancellation_check_reaches_the_shared_release_order_owner(self) -> None:
        checklist = section(LIFECYCLE, "## 6. 审计数据与生命周期")
        self.assertEqual(method_references(checklist).count(DURABLE.name), 1)
        cancellation = section(LIFECYCLE, "### 请求取消后的资源与容量")
        topic = "### 重复取消下的释放顺序"
        self.assertIn(f"“{topic[4:]}”", cancellation)
        self.assertIn(topic, section(DURABLE, "## 5. 并发和唯一所有权").splitlines())
        self.assertEqual(method_references(section(DURABLE, "## 6. 验收入口")),
                         [VERIFICATION.name])

    def test_follow_up_checks_bind_each_surface_to_failure_and_consumption(self) -> None:
        topic = section(LIFECYCLE, "### 恢复、编辑与终止的后续动作")
        rows = [
            [value.strip() for value in line.split("|")[1:-1]]
            for line in topic.splitlines() if line.startswith("| ")
        ][2:]
        expected = (
            ("追加日志与快照恢复", ("下一次正式保存或追加", "误报保存成功"),
             ("正式写入口", "新消费者重开", "已确认的新内容")),
            ("全量替换、日志重放与压缩", ("复活", "提交后的维护失败"),
             ("跨文件换版", "压缩", "原状态可恢复", "结果与回执一致")),
            ("撤销、重做与异步编辑", ("保存基线", "旧异步许可", "请求失效代次"),
             ("正式编辑入口", "成功、失败与收尾", "脏状态", "新操作")),
            ("批量取消、删除或清空", ("新任务", "目标集合", "运行所有者"),
             ("受控屏障", "拒绝或新任务被保留", "控制入口")),
            ("带版本的删除事件", ("最后更新", "旧版本", "迟到更新"),
             ("另一正式消费者", "不替它预先移除", "权威版本", "后续操作")),
            ("分阶段启动的服务或资源", ("所有权", "失败与取消"),
             ("正式启动入口", "实际取得资源", "释放", "重试")),
        )
        self.assertEqual(len(rows), len(expected))
        self.assertEqual(len({row[0] for row in rows}), len(rows))
        for row, (surface, failures, evidence) in zip(rows, expected, strict=True):
            with self.subTest(surface=surface):
                self.assertEqual(len(row), 3)
                self.assertEqual(row[0], surface)
                for fragment in failures:
                    self.assertIn(fragment, row[1])
                for fragment in evidence:
                    self.assertIn(fragment, row[2])

    def test_follow_up_checks_keep_absent_features_and_execution_out_of_scope(self) -> None:
        topic = section(LIFECYCLE, "### 恢复、编辑与终止的后续动作")
        guard = topic.split("| 已有表面 |", 1)[0]
        self.assertIn("只检查项目已有的数据表示、操作和状态合同", guard)
        self.assertIn("对应项不适用，不为验收补造这些能力", guard)
        self.assertIn("继续由本节已加载的专项方法拥有", guard)
        boundary = topic.rsplit("|", 1)[1]
        self.assertIn("分别保留静态链、受控交错和真实持久化或消费证据", boundary)
        self.assertIn("不因清单列出场景就取得执行或删除权限", boundary)

    def test_negative_verification_requires_a_real_trigger_before_rejection(self) -> None:
        heading = "### 负向验收先证明操作能够被触发"
        owners = [
            path for path in RELEASE.parent.glob("*.md")
            if heading in path.read_text(encoding="utf-8").splitlines()
        ]
        self.assertEqual(owners, [RELEASE])
        self.assertIn(heading, section(RELEASE, "## 10. 审计构建、测试和发布"))
        topic = section(RELEASE, heading)
        for fragment in (
            "同一输入和正常有效身份下确实会发生被验证的操作",
            "再加入撤销、过期、冲突或取消条件",
            "原输入本来就是空操作",
            "未观察到副作用不能证明拒绝边界有效",
            "相同生产者、输入语义和边界",
            "不为每个旧测试新增成套实验",
            "夹具或前置改变时保留差异",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, topic)

    def test_external_readiness_audit_routes_to_the_existing_functional_contract(self) -> None:
        compatibility = section(AUDIT, "## 9. 审计兼容性、安装与外部边界")
        clause = next(
            line for line in compatibility.splitlines()
            if line.startswith("存在 GPU、编码器、外部运行时或工具安装入口时")
        )
        owner = AUDIT.parent / "external-tool-compatibility.md"
        self.assertEqual(method_references(clause), [owner.name])
        self.assertTrue(owner.is_file())
        self.assertIn("候选及最终安装根的实际调用与配置生效时点", clause)
        self.assertIn("没有声明回退能力时不据此新增回退要求", clause)
        contract = section(owner, "### 安装成功必须由能力就绪闭环定义")
        self.assertIn("功能冒烟必须执行候选被采用的核心操作并读取结构化结果", contract)

    def test_comprehensive_audit_keeps_fifteen_dimensions(self) -> None:
        coverage = section(AUDIT, "## 0. 先建立维度覆盖账本")
        rows = [line for line in coverage.splitlines() if line.startswith("| ")]
        dimensions = [line.split("|")[1].strip() for line in rows[2:]]
        self.assertEqual(len(dimensions), 15)
        self.assertEqual(len(set(dimensions)), 15)

    def test_keyboard_audit_is_reachable_with_one_handoff_owner(self) -> None:
        entry = section(SKILL_ROOT / "SKILL.md", "## 项目综合审计")
        self.assertIn("references/project-audit.md", method_references(entry))
        heading = "### 常用快捷键完整性与冲突"
        interface = section(AUDIT, "## 7. 审计用户界面与完整体验")
        self.assertIn(heading, interface.splitlines())
        owners = [
            path for path in AUDIT.parent.glob("*.md")
            if heading in path.read_text(encoding="utf-8").splitlines()
        ]
        self.assertEqual(owners, [AUDIT])
        self.assertIn("具体交互方法仍由 `$ui-craft` 负责", section(AUDIT, heading))
        coverage = section(AUDIT, "## 0. 先建立维度覆盖账本")
        row = next(line for line in coverage.splitlines()
                   if line.startswith("| 无障碍、键盘与国际化 |"))
        self.assertIn("常用快捷键完整性与冲突", row)
        self.assertIn("输入保护", row)

    def test_keyboard_handoff_covers_operations_ownership_and_state(self) -> None:
        topic = section(AUDIT, "### 常用快捷键完整性与冲突")
        checks = {
            line.split("**", 2)[1]: line
            for line in topic.splitlines() if line.startswith("- **")
        }
        expected = {
            "操作覆盖与声明": ("方向键前后跳转", "实际按键绑定", "另存为"),
            "输入和焦点保护": ("中文输入法组合状态", "文字撤销与剪切", "Esc"),
            "事件归属与冲突": ("全局监听", "只执行一次", "进度条或音量滑块"),
            "按键与状态边界": ("修饰组合", "不同键盘布局", "长按重复", "不能越界"),
            "结果同步与监听生命周期": ("真实按键分派", "时间轴、字幕", "旧监听"),
        }
        self.assertEqual(set(checks), set(expected))
        for label, details in expected.items():
            with self.subTest(check=label):
                for detail in details:
                    self.assertIn(detail, checks[label])

    def test_keyboard_audit_keeps_product_scope_and_evidence_boundaries(self) -> None:
        topic = section(AUDIT, "### 常用快捷键完整性与冲突")
        applicability = topic.split("- **", 1)[0]
        self.assertIn("已有功能、产品承诺及同类控件的常规操作", applicability)
        self.assertIn("没有对应表面或有明确产品决定的省略项记录不适用", applicability)
        self.assertIn("不强制统一键位、跳转秒数或倍速档位", applicability)
        self.assertIn("不为清单补造产品能力", applicability)
        evidence = topic.rsplit("\n\n", 1)[-1]
        self.assertIn("焦点及输入状态 → 处理归属 → 可观察结果和证据", evidence)
        self.assertIn("只运行获准的本机目标检查", evidence)
        self.assertIn("不能替代实际事件分派证据", evidence)
        self.assertIn("尚未验证的项保留准确缺口", evidence)


if __name__ == "__main__":
    unittest.main()

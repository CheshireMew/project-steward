from __future__ import annotations

import unittest
from pathlib import Path

from test_project_audit_checklist import method_references, section


ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "SKILL.md"
AUDIT = ROOT / "references/project-audit.md"
DATABASE = ROOT / "references/database-transaction-governance.md"
DURABLE = ROOT / "references/durable-operation-governance.md"
VERIFY = ROOT / "references/durable-operation-verification.md"
ACTIVE = ROOT / "references/active-state-projection-governance.md"
DELIVERY = ROOT / "references/change-prevention-delivery-boundaries.md"
DATA = ROOT / "references/data-consumption-contracts.md"
DESKTOP = ROOT / "references/desktop-window-lifecycle-and-verification.md"
TRANSPORT = ROOT / "references/runtime-message-transport-governance.md"
STRUCTURED = ROOT / "references/structured-data-boundary.md"


class RuntimeArchitectureChecklistTests(unittest.TestCase):
    def require(self, path: Path, heading: str, *fragments: str) -> str:
        body = section(path, heading)
        for fragment in fragments:
            with self.subTest(owner=path.name, heading=heading, fragment=fragment):
                self.assertIn(fragment, body)
        return body

    def test_architecture_review_and_explanation_keep_distinct_routes(self) -> None:
        routes = section(MAIN, "## 角色与路由").splitlines()
        review = next(line for line in routes if line.startswith("3. "))
        explanation = next(line for line in routes if line.startswith("5. "))
        self.assertIn("架构正确性、前后端边界", review)
        self.assertIn("根因治理", review)
        self.assertIn("项目研究与讲解", explanation)
        self.require(
            MAIN, "## 根因治理",
            "限定架构范围，不扩成综合审计",
            "只要求讲解架构仍走项目研究与讲解",
        )
        self.assertNotIn(
            "references/database-transaction-governance.md",
            method_references(section(MAIN, "## 项目研究与讲解")),
        )

    def test_applicable_write_routes_reach_database_owner(self) -> None:
        target = "references/database-transaction-governance.md"
        for heading in ("## 改动前预防", "## 根因治理"):
            with self.subTest(route=heading):
                self.assertEqual(method_references(section(MAIN, heading)).count(target), 1)
        self.assertTrue((ROOT / target).is_file())
        self.require(
            DATABASE, "# 数据库事务边界",
            "普通短事务也适用，不要求为它建立持久任务账本",
            "不增加写入、迁移或真实数据运行权限",
        )

    def test_audit_surface_matrix_reaches_each_unique_owner(self) -> None:
        body = self.require(
            AUDIT, "## 5. 审计架构链",
            "讲解不启动本节", "不从已有发现或测试名称反推对象范围",
            "固定正式入口、输入基线和最终消费者", "只改变一个条件",
            "不应受影响的对照", "只读审计不触发写入",
            "不为清单补造数据库、队列或协议",
        )
        expected = {
            "database-transaction-governance.md",
            "durable-operation-governance.md",
            "change-prevention-delivery-boundaries.md",
            "active-state-projection-governance.md",
            "project-performance-governance.md",
            "data-consumption-contracts.md",
            "agent-facing-cli-governance.md",
            "cache-media-and-network-performance.md",
            "runtime-message-transport-governance.md",
            "desktop-window-lifecycle-and-verification.md",
        }
        matrix = section(AUDIT, "### 运行时边界按实际表面加载")
        self.assertEqual(set(method_references(matrix)), expected)
        for name in expected:
            with self.subTest(owner=name):
                self.assertEqual(method_references(matrix).count(name), 1)
                self.assertTrue((AUDIT.parent / name).is_file())
        self.assertIn("原发现继续进入既有修复交接账本", body)

    def test_new_topics_have_exactly_one_method_owner(self) -> None:
        topics = {
            "# 数据库事务边界": DATABASE,
            "### 多对象共享的写入约束": DATABASE,
            "### 同步缺席与删除证据": DATABASE,
            "### 历史裁剪与恢复依赖": DATABASE,
            "### 独立进度与到期观察的恢复": VERIFY,
            "### 同步提交与本地确认之间的中断": VERIFY,
            "### 共享订阅的容量与恢复": TRANSPORT,
            "### 运行时边界按实际表面加载": AUDIT,
            "### 排队顺序按实际冲突定义": DURABLE,
            "### 外部游标先核对比较域": DURABLE,
            "### 正式发布与同意图重试": DURABLE,
            "### 任务领取跨越提交与交接": DURABLE,
            "### 异步请求的全部副作用共享当前身份": ACTIVE,
            "### 公开操作的响应合同必须完整可消费": DELIVERY,
            "### 初始化恢复不授予可写资格": ACTIVE,
            "### 延迟编辑提交与撤销分组": ACTIVE,
            "### 活动操作复用核对当前输入与状态": DURABLE,
            "### 提交后的附属维护不改写业务终态": DURABLE,
            "### 恢复、就绪与可写状态分开": DESKTOP,
            "### 失效连接必须结束真实传输": TRANSPORT,
            "### 数值类型之后还要满足领域不变量": STRUCTURED,
            "### 派生文件按真实格式与用途交付": DELIVERY,
            "### 验证运行证据的保留生命周期": VERIFY,
            "### 证据消费绑定明确运行身份": VERIFY,
            "### 运行时资源发现与自动解析": DATA,
            "### 正式存储归属与单向迁入": DATABASE,
            "### 持久草稿保留原始基线": ACTIVE,
            "### 缓存记录的最终性与新鲜度分别证明": DATA,
            "### 外部计价规则与预算判断": DATA,
            "### 可修订历史保持同一计算口径": DATA,
            "### 后台业务不依赖界面回写": DATA,
            "### 覆盖缺口与有效观察区间": DATA,
            "### 内部计算结果也有明确消费合同": DELIVERY,
        }
        sources = {
            path: path.read_text(encoding="utf-8").splitlines()
            for path in (ROOT / "references").glob("*.md")
        }
        for heading, owner in topics.items():
            with self.subTest(topic=heading):
                owners = [path for path, lines in sources.items() if heading in lines]
                self.assertEqual(owners, [owner])
                self.assertTrue(section(owner, heading).partition("\n")[2].strip())
        self.assertIn(
            "durable-operation-verification.md",
            method_references(section(DURABLE, "## 6. 验收入口")),
        )

    def test_query_projections_and_partial_commands_keep_one_write_owner(self) -> None:
        body = self.require(
            DATABASE, "### 查询投影与局部写入命令",
            "脱离存储会话的数据", "依赖懒加载或携带持久写入能力的 ORM 实体",
            "领域内部的 ORM 使用", "普通只读查询不因此变成长任务",
            "明确变更字段、冲突基线", "未修改、显式清空与恢复继承",
            "不得把读取投影转换为整行后重新保存", "在同一事务内读取当前记录",
            "未修改字段及其配置来源保持", "先识别既有结果，再判断新提交资格",
            "整体替换的命令按自身完整输入合同", "两个正式入口",
            "后来的修改不被覆盖", "存储会话结束后仍可被正式消费者使用",
        )
        self.assertEqual(method_references(body), [DURABLE.name])

    def test_unconfirmed_submission_reuses_original_intent_and_formal_receipt(self) -> None:
        body = self.require(
            DURABLE, "### 客户端未确认提交与服务端接受分开",
            "承诺断线或刷新恢复", "在传输前按账号、工作区保存",
            "原请求身份、目标、参数及版本基线",
            "客户端待确认、服务端接受、执行批次和结果回执分别关联",
            "重发原请求只确认同一意图，不授权重跑生产者",
            "在途调用合并", "新草稿不能改写原提交",
            "适配器验证的确定回执", "未知结果保留原意图，新决定另取身份",
            "只接受当前归属的意图", "拒绝或明确降为内存恢复",
            "协议与回执校验、合法失败差异归适配器", "业务去重由服务端保证",
        )
        self.assertEqual(set(method_references(body)), {ACTIVE.name, VERIFY.name})
        self.require(
            VERIFY, "## 6. 客户端未确认提交",
            "正式客户端动作", "暂停传输并读取真实待确认存储",
            "服务端真实提交后丢失响应", "改变当前草稿，再刷新",
            "发送的仍是原提交，服务端业务只执行一次",
            "同一意图加入同一在途请求", "同键不同参数",
            "各适配器分别验证", "成功、失败和清理路径",
            "恢复入口不能在新账号下重发旧意图", "正式存储边界写入失败",
            "普通瞬时操作保持原流程", "内存记录代替",
        )

    def test_dynamic_eligibility_is_checked_at_protected_write(self) -> None:
        self.require(
            DATABASE, "## 2. 会变化的资格在受保护写入点复核",
            "实际受保护的写入边界重新取得",
            "冻结的用户意图与持续有效的执行资格分开",
            "另一真实事务提交资格撤销或对象变化",
            "合法并发请求仍能完成",
        )

    def test_data_contract_is_reached_only_by_applicable_governance_routes(self) -> None:
        target = "references/data-consumption-contracts.md"
        for heading in ("## 改动前预防", "## 根因治理"):
            route = section(MAIN, heading)
            self.assertEqual(method_references(route).count(target), 1)
            row = next(line for line in route.splitlines() if target in method_references(line))
            self.assertIn("外部计价规则与预算判断", row)
        self.assertNotIn(target, method_references(section(MAIN, "## 项目研究与讲解")))
        matrix = section(AUDIT, "### 运行时边界按实际表面加载")
        self.assertEqual(method_references(matrix).count(DATA.name), 1)
        for heading in (
            "## 1. 目录范围与资源身份分别核对",
            "## 2. 时间在进入权威边界前保留语义",
            "## 3. 历史恢复与实时动作使用不同消费资格",
            "## 4. 展示快照不能替代业务就绪",
            "## 5. 时间窗口不能用记录数量代替",
            "## 6. 计算入口的传递副作用",
        ):
            owners = [path for path in (ROOT / "references").glob("*.md")
                      if heading in path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(owners, [DATA])
            self.assertTrue(section(DATA, heading).partition("\n")[2].strip())

    def test_data_method_delegates_existing_decisions_and_preserves_scope(self) -> None:
        body = DATA.read_text(encoding="utf-8")
        for owner in method_references(body):
            self.assertTrue((DATA.parent / owner).is_file(), owner)
        self.assertIn("普通静态内容不增加实时系统", body)
        self.assertIn("没有期间承诺的纯样本统计保持原义", body)
        self.assertIn("不能为了一个业务入口把所有展示接口改成等待全部来源", body)
        self.assertIn("周期计算先明确业务日历", body)

    def test_pricing_updates_reach_the_budget_decision(self) -> None:
        heading = "### 外部计价规则与预算判断"
        self.require(
            DATA, heading,
            "本地折算费用与服务方账单", "核对时间不能代替生效时间",
            "不拼接新旧价格", "不覆盖上次有效版本", "同值手动配置及已有任务",
            "不追改已记费用", "失败不改变上次成功时间", "上限设在两者之间",
            "下一次请求是否实际发出", "达到和超过上限", "只更新静态说明",
        )

    def test_revisable_history_preserves_basis_and_immutable_evidence(self) -> None:
        heading = "### 可修订历史保持同一计算口径"
        self.assertIn(heading, section(DATA, "## 2. 时间在进入权威边界前保留语义").splitlines())
        body = self.require(DATA, heading,
            "来源身份、修订版本、计算口径与受影响范围",
            "新修订可以合法更正较早记录", "可验证重叠区识别修订",
            "重叠区相同不能独立证明区间外未变",
            "不能只拼接固定长度尾段后宣称完整",
            "不可变的历史快照继续保留原始内容与身份",
            "同一生产者发布会改变已有区间的新修订",
            "增量更新、真实存储及计算消费者", "原不可变快照保持",
            "没有修订时仍能正常增量读取", "不会发布混合结果",
            "来源保证历史不可变且没有重算分支时不增加修订设施")
        self.assertEqual(method_references(body), ["derived-artifact-governance.md"])

    def test_runtime_surfaces_reach_their_specific_recovery_and_data_contracts(self) -> None:
        matrix = section(AUDIT, "### 运行时边界按实际表面加载")
        cases = (
            ("| 数据库写入", "共享额度、同步删除与历史裁剪", DATABASE,
             "## 2. 会变化的资格在受保护写入点复核", "### 多对象共享的写入约束"),
            ("| 数据目录、时序", "跨入口来源、有效条数、连续进度、缺失条件、缓存结果与联合截止", DATA,
             "## 4. 展示快照不能替代业务就绪", "### 多条件筛选的缺失值"),
            ("| 持久任务、队列", "独立职责与后续观察", DURABLE,
             "# 持久操作治理", "## 6. 验收入口"),
            ("| 消息或持续事件连接", "共享订阅容量", TRANSPORT,
             "## 3. ACK、背压与释放必须表达真实事实", "### 共享订阅的容量与恢复"),
            ("| 异步查询或保存反馈", "持久草稿", ACTIVE,
             "# 活动状态与派生反馈", "### 持久草稿保留原始基线"),
            ("| 数据目录、时序", "最终值、新鲜度", DATA,
             "## 3. 历史恢复与实时动作使用不同消费资格", "### 缓存记录的最终性与新鲜度分别证明"),
            ("| 数据目录、时序", "后台业务", DATA,
             "## 4. 展示快照不能替代业务就绪", "### 后台业务不依赖界面回写"),
            ("| 数据目录、时序", "覆盖与有效区间", DATA,
             "## 5. 时间窗口不能用记录数量代替", "### 覆盖缺口与有效观察区间"),
            ("| 前后端共享 HTTP", "跨模块计算结果", DELIVERY,
             "## 2. 找到真实边界", "### 内部计算结果也有明确消费合同"),
        )
        for prefix, trigger, owner, parent, topic in cases:
            with self.subTest(topic=topic):
                rows = [line for line in matrix.splitlines() if line.startswith(prefix)]
                self.assertEqual(len(rows), 1)
                self.assertIn(trigger, rows[0])
                self.assertEqual(method_references(rows[0]), [owner.name])
                self.assertIn(topic, section(owner, parent).splitlines())

    def test_persisted_drafts_do_not_borrow_a_new_authoritative_version(self) -> None:
        self.require(
            ACTIVE, "### 持久草稿保留原始基线",
            "原始基准版本或可验证的基准内容", "不能给旧草稿换绑基准",
            "干净旧副本服从当前权威内容", "无基线或冲突草稿保留内容",
            "合法同基线修改仍能保存", "正式编辑和草稿保存入口",
            "没有持久草稿的编辑不增加恢复设施",
        )

    def test_data_eligibility_keeps_finality_authority_and_window_boundaries(self) -> None:
        cases = (
            ("### 缓存记录的最终性与新鲜度分别证明", (
                "不能按较晚落盘时间把临时值升级为最终值",
                "迟到临时值不能覆盖已确认结果", "重新缓存不延长有效期",
                "真实存储及消费者读回", "普通不可变静态缓存不增加")),
            ("### 后台业务不依赖界面回写", (
                "从权威记录与有效数据推导结果", "不因刷新进入配置变更或推进配置版本",
                "保持页面关闭且不执行客户端回写", "真实配置修改仍正常保存",
                "纯客户端计算不增加后台服务")),
            ("### 覆盖缺口与有效观察区间", (
                "存在合法前值", "补出的日期不改变原值的观察时间",
                "先验证必要起点到判定点的覆盖", "所需尾段已经覆盖",
                "到期后的记录与未闭合记录不参与", "不能 mock 掉覆盖生产者",
                "没有完整期间或有效窗口承诺的样本计算不增加这些限制")),
        )
        for topic, details in cases:
            with self.subTest(topic=topic):
                self.require(DATA, topic, *details)

    def test_internal_result_checks_follow_the_producer_instead_of_http_types(self) -> None:
        self.require(
            DELIVERY, "### 内部计算结果也有明确消费合同",
            "即使没有 HTTP 或生成类型", "对象或序列形状", "不按真值把零当缺失",
            "正式计算生产者产生", "实际内部调用", "空结果也不能冒充成功",
            "普通局部函数不为形式增加 DTO 或序列化层",
        )

    def test_automatic_resource_resolution_uses_discovery_instead_of_manual_samples(self) -> None:
        body = self.require(
            DATA, "### 运行时资源发现与自动解析",
            "区分本轮人工补齐与产品运行时能力",
            "稳定资源身份、来源身份、元数据版本与实际资源地址",
            "同一解析边界", "静态且有意固定的资产不因此增加在线目录服务",
            "实际分页与覆盖", "不能把失败写成长效的“不存在”",
            "不在固定名单且没有本地文件", "元数据地址更新",
            "正式消费者", "目录读取失败后的恢复",
            "mock 掉待验证的解析器", "明确受限或不受支持的资源仍准确拒绝",
        )
        self.assertEqual(method_references(body), ["cache-media-and-network-performance.md"])
        for heading in ("## 改动前预防", "## 根因治理"):
            row = next(line for line in section(MAIN, heading).splitlines()
                       if line.startswith("- ") and DATA.name in line)
            self.assertIn("资源目录与自动解析", row)

    def test_storage_migration_preserves_authority_references_and_real_commit(self) -> None:
        body = self.require(
            DATABASE, "### 正式存储归属与单向迁入",
            "浏览器草稿不等于浏览器正式保存", "唯一正式存储",
            "普通保存不触发存储架构迁移",
            "源版本、目标命名空间与稳定对象身份", "保留记录间引用",
            "迁入内容与完成标记在真实目标提交边界共同成立",
            "不能覆盖用户已经在目标产生的新修改", "不继续作为普通读写回退",
            "容量不足或不可用时保留输入", "没有迁移或备份要求时不增设",
            "真实旧保存路径", "重复迁入后新修改仍在",
            "需保留的源记录身份与内容不变", "来源读取失败、迁入中断及目标提交失败",
            "不能暗中另建旧记录", "未受影响的任务不增加验收",
        )
        self.assertIn("清除网站数据后的恢复是不同承诺", body)
        for heading in ("## 改动前预防", "## 根因治理"):
            row = next(line for line in section(MAIN, heading).splitlines()
                       if line.startswith("- ") and DATABASE.name in line)
            self.assertIn("正式存储归属与迁入", row)

    def test_browser_and_server_constraints_keep_one_transaction_owner(self) -> None:
        self.require(
            DATABASE, "### 同一领域的多种存储实现",
            "服务端数据库、浏览器本地存储", "更新造成重复",
            "创建、更新、恢复和导入", "明确合法平台差异",
        )
        self.require(
            DATABASE, "### 跨存储业务操作先确定提交边界",
            "真实存储实例", "单个 request 成功不等于 transaction 已提交",
            "存储关系与事务终态", "独立读取或关闭重开",
        )

    def test_caught_business_errors_and_outer_commit_have_distinct_scopes(self) -> None:
        self.require(
            DATABASE, "## 3. 异常捕获不等于业务回滚",
            "异常发生前的修改不会因此自动撤销",
            "预期业务冲突只回滚该项的修改",
            "连接、存储、提交或检查点持久化失败仍中止",
            "已有真实外层事务", "独立连接回读",
            "失败记录和检查点共同回滚",
        )

    def test_prepared_results_require_fresh_complete_dependencies(self) -> None:
        self.require(
            DATABASE, "## 4. 锁外准备后只接受新鲜输入",
            "尚未宣告业务完成且能够恢复",
            "ORM 身份缓存、已有对象引用和本地快照不等于新鲜数据库读取",
            "被修改、被删除以及查询成员变化",
            "不得丢失依赖闭包", "逐行重读或全库刷新",
            "未变化的输入仍能提交",
        )

    def test_config_baseline_keeps_provenance_even_when_values_match(self) -> None:
        self.require(
            DATABASE, "## 5. 配置冲突同时比较值与语义来源",
            "保存版本、字段来源、显式覆盖状态及相关父配置版本",
            "各保存和确认入口携带同一基线",
            "只改变来源或覆盖关系而保持有效值相同",
            "允许合并互不冲突字段",
        )

    def test_claim_cleanup_and_orphan_recovery_preserve_current_owner(self) -> None:
        self.require(
            DURABLE, "### 任务领取跨越提交与交接",
            "不可复用的领取代次", "同键的新领取",
            "提交成功但调用者未取得任务",
            "活动所有者、共享上游工作流或结果不确定",
        )
        self.require(
            VERIFY, "## 3. 领取、排序与外部游标",
            "领取提交失败、提交成功后的交接失败和取消",
            "旧领取释放、同键新领取和旧失败清理",
            "直接调用 release helper",
        )

    def test_queue_ordering_preserves_real_conflicts_without_false_blocking(self) -> None:
        self.require(
            DURABLE, "### 排队顺序按实际冲突定义",
            "从副作用和业务顺序定义冲突域",
            "身份相同不自动表示必须等待同一队列",
            "确实要求先后的业务仍保留前方空洞",
        )
        self.require(
            VERIFY, "## 3. 领取、排序与外部游标",
            "同一对象的一项延期后台工作",
            "无冲突即时命令和确有顺序依赖的命令",
            "不能只证明两个不同对象互不阻塞",
        )

    def test_external_checkpoint_comparison_keeps_source_generation(self) -> None:
        self.require(
            DURABLE, "### 外部游标先核对比较域",
            "来源合同保证的命名空间和代次内比较",
            "与检查点一起持久化", "不能跨代直接取最大编号",
            "不能仅凭本地时间流逝猜测来源已经重置",
        )
        self.require(
            VERIFY, "## 3. 领取、排序与外部游标",
            "同代重复、乱序", "编号可低于旧值",
            "提交、重启再读取检查点", "普通同代输入仍正确推进",
        )

    def test_published_result_and_replay_precede_perishable_input_validation(self) -> None:
        self.require(
            DURABLE, "### 正式发布与同意图重试",
            "已有有效目标不得覆盖", "必要访问资格",
            "先按稳定操作身份和规范意图查询既有回执",
            "再做易失输入重校验", "同键不同意图拒绝",
            "先持久化替代关系再启动生产",
            "归属或物理状态未知时维持冲突",
            "只恢复结果交付",
        )
        self.require(
            VERIFY, "## 4. 正式发布与同意图恢复",
            "未知归属的占位目标保持冲突且不被改写",
            "原易失输入不可用", "生产者执行次数不增加",
            "当前访问资格仍校验", "结果交付能恢复且业务不重复",
        )

    def test_async_identity_covers_failure_cleanup_and_session_side_effects(self) -> None:
        self.require(
            ACTIVE, "### 异步请求的全部副作用共享当前身份",
            "成功、错误、`finally` 中的 busy、缓存、提示、草稿清理和鉴权处理",
            "不能注销已经建立的新会话",
            "当前会话的真实鉴权失败仍执行正式过期处理",
            "后台查询成功不能顺手清除另一项保存错误",
            "关闭或卸载后释放在途结果",
        )

    def test_http_contract_covers_registered_responses_and_actual_transport(self) -> None:
        self.require(
            DELIVERY, "### 公开操作的响应合同必须完整可消费",
            "实际注册入口取得操作全集",
            "状态码与媒体类型", "不能只比较总数",
            "合法空回执、无正文状态、动态字段及流式响应分别声明",
            "同一权威合同生成或受一致性核对",
            "正式 handler 和序列化器产生真实返回",
            "实际 HTTP 或对应传输边界",
            "mock 掉后端响应", "structured-data-boundary.md",
        )

    def test_runtime_surface_routes_include_drafts_connections_and_file_delivery(self) -> None:
        matrix = section(AUDIT, "### 运行时边界按实际表面加载")
        for label, owner in (
            ("| 异步查询或保存反馈、命令或延迟草稿", ACTIVE),
            ("| 消息或持续事件连接", TRANSPORT),
            ("| 桌面恢复与退出", DESKTOP),
            ("| 前后端共享 HTTP 或其它公开操作、文件交付", DELIVERY),
        ):
            row = next(line for line in matrix.splitlines() if line.startswith(label))
            self.assertEqual(method_references(row), [owner.name])
        self.assertIn("不扩成界面改版、发布或全仓测试", section(AUDIT, "## 5. 审计架构链"))

    def test_recovery_failure_preserves_storage_and_current_edits(self) -> None:
        self.require(
            ACTIVE, "### 初始化恢复不授予可写资格",
            "成功无记录", "空的内存初值不能证明磁盘没有旧数据",
            "不能把初始化标为完成并启动自动保存",
            "同一初始化所有者合并并发读取", "本代写回资格",
            "待合并变更", "旧状态与等待期间的合法修改",
        )
        self.require(
            ACTIVE, "### 多来源保存状态",
            "按正式写入口的回执语义判断", "`false`、拒绝对象或类型化失败",
            "Promise 正常结束或没有抛异常不等于成功",
            "保存期间产生的新修改不能被旧成功清空",
            "原文件、内存内容与反馈",
        )

    def test_deferred_commits_and_edit_history_use_content_identity(self) -> None:
        self.require(
            ACTIVE, "### 延迟编辑提交与撤销分组",
            "防抖、失焦、行复用或卸载清理", "编辑会话代次",
            "段落或记录身份及基线版本", "不能只保存行号、路径、文本或当前回调",
            "同一路径重开", "在真正写入边界复核绑定",
            "当前文档的正常失焦与卸载仍按原合同提交",
            "相邻编辑版本", "时间间隔只是条件之一",
            "新分支并使旧重做失效", "输入 → 撤销或重做 → 立即输入",
        )

    def test_activity_reuse_preserves_replay_and_original_execution_plan(self) -> None:
        self.require(
            DURABLE, "### 活动操作复用核对当前输入与状态",
            "显式幂等键重放与新的用户提交", "请求 JSON 相同不证明",
            "原始来源内容身份", "影响结果的配置指纹",
            "旧任务的输入副本或快照未变", "不能替当前原始来源背书",
            "显式恢复仍使用旧计划", "取消、删除或替代",
            "存在性、状态、版本和当前归属", "不因上述比较重跑业务",
        )
        self.require(
            DURABLE, "### 提交后的附属维护不改写业务终态",
            "不能在失败后把必需成员改成可选", "业务终态已经持久提交后",
            "不合法的终态转换", "不持续占住已完成业务的执行名额",
            "业务副作用只发生一次", "通过同一执行器完成下一项合法操作",
        )
        self.require(
            VERIFY, "## 8. 活动复用与提交后维护",
            "未变输入", "改变原始输入内容、有效配置或生产者身份",
            "交错复用校验与取消、删除或替代", "执行器能完成下一项任务",
            "必需结果成员失败仍按原完成合同处理",
        )

    def test_startup_recovery_and_independent_teardown_preserve_real_gates(self) -> None:
        self.require(
            DESKTOP, "### 恢复、就绪与可写状态分开",
            "真实依赖", "尚被就绪门槛禁用", "已经存活的生命周期所有者",
            "不可恢复错误仍形成准确失败", "不额外调用业务 API",
            "未恢复时不能发布可调用状态", ACTIVE.name,
        )
        self.require(
            DESKTOP, "## 1. 关闭语义",
            "按依赖关系区分", "继续尝试不依赖它的其它释放",
            "最后汇总全部失败和仍占用的资源",
            "不绕过上面的保存门槛", "生产者尚未排空",
        )

    def test_failed_subscription_ends_transport_before_reconnection(self) -> None:
        self.require(
            TRANSPORT, "### 失效连接必须结束真实传输",
            "广播发送失败或超时", "移出订阅登记和结束真实传输是两个动作",
            "不能只从广播名单移除", "不重放结果不确定的业务操作",
            "正式发布和真实通道", "从正常入口重新订阅",
            "新状态到达重连消费者", "健康订阅者仍可继续接收",
        )

    def test_numeric_conversion_keeps_domain_constraints_after_rounding(self) -> None:
        self.require(
            STRUCTURED, "### 数值类型之后还要满足领域不变量",
            "由领域 schema 或唯一转换器声明", "通用解析器不另建业务规则",
            "按领域合同", "单位转换和舍入之后再次核对",
            "合法的小权重不能被舍成零或反向区间",
            "当前粒度无法表达全部必需结果时明确拒绝",
            "结构与类型均合法但违反领域关系",
            "没有业务数值语义的普通 JSON 不增加这组规则",
        )

    def test_derived_files_keep_codec_capability_and_writeback_role(self) -> None:
        self.require(
            DELIVERY, "### 派生文件按真实格式与用途交付",
            "实际格式与编码", "产物用途及允许的写回目标",
            "不能代替真实内容探测与消费", "容器、流编码",
            "只换容器不证明编码可播放", "复制流、转码或明确不支持",
            "来源或编辑产物、预览代理与导出副本",
            "用途和格式均匹配", "选择导出格式不授权后续入口悄悄改写",
            "同扩展名不同编码", "原导出文件仍保持所选格式",
        )

    def test_relocated_run_evidence_remains_reachable_before_production(self) -> None:
        body = section(DURABLE, "## 3. 物理事实先于账本声明")
        self.assertIn("先完整读取 `durable-operation-verification.md`", body)
        for heading in (
            "### 验证运行证据的保留生命周期",
            "### 证据消费绑定明确运行身份",
        ):
            self.assertNotIn(heading, DURABLE.read_text(encoding="utf-8").splitlines())
            self.assertTrue(section(VERIFY, heading).partition("\n")[2].strip())
        self.require(
            VERIFY, "### 验证运行证据的保留生命周期",
            "运行开始前", "保留全部失败与中断运行",
            "不得触碰仍在运行、状态未知、缺少工具所有权标记",
            "不能把原测试终态改成失败",
        )
        self.require(
            VERIFY, "### 证据消费绑定明确运行身份",
            "当前调用显式传入的运行身份集合",
            "不能用未匹配的旧运行补位", "完整输入运行身份集合",
        )


    def test_storage_payload_and_deletion_rules_reach_their_unique_owner(self) -> None:
        for heading in ('### 写入载荷遵守真实存储协议', '### 删除范围与重新创建资格'):
            owners = [
                path.name for path in (ROOT / 'references').glob('*.md')
                if heading in path.read_text(encoding='utf-8').splitlines()
            ]
            self.assertEqual(owners, [DATABASE.name])
        for heading in ('## 改动前预防', '## 根因治理'):
            route = section(MAIN, heading)
            self.assertIn('删除范围或存储载荷', route)
            self.assertEqual(method_references(route).count('references/database-transaction-governance.md'), 1)
        self.require(DATABASE, '### 写入载荷遵守真实存储协议',
                     '结构化克隆', '不能盲目用 JSON 往返处理所有类型',
                     '经正式适配器写入真实存储')
        self.require(DATABASE, '### 删除范围与重新创建资格',
                     '共享对象、独立用户成果', '旧更新不得因目标缺失自动转成创建',
                     '合法恢复不能被旧删除状态永久拦住')
        audit = ROOT / 'references/project-audit-data-and-lifecycle.md'
        self.require(audit, '## 6. 审计数据与生命周期', 'database-transaction-governance.md',
                     '删除范围与重新创建资格', '写入载荷遵守真实存储协议')
        self.require(ACTIVE, '### 自动保存先取得当前编辑事实',
                     'database-transaction-governance.md', '删除范围与重新创建资格')


if __name__ == "__main__":
    unittest.main()

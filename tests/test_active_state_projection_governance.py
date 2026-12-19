from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"
STATE_NAME = "active-state-projection-governance.md"
STATE = (REFERENCES / STATE_NAME).read_text(encoding="utf-8")
MAIN = (ROOT / "SKILL.md").read_text(encoding="utf-8")
CACHE = (REFERENCES / "cache-media-and-network-performance.md").read_text(encoding="utf-8")
DATA_AUDIT = (REFERENCES / "project-audit-data-and-lifecycle.md").read_text(encoding="utf-8")
DELIVERY = (REFERENCES / "change-prevention-delivery-boundaries.md").read_text(encoding="utf-8")
REMEDIATION = (REFERENCES / "root-cause-remediation.md").read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]


class ActiveStateProjectionGovernanceTests(unittest.TestCase):
    def test_recovery_and_early_interaction_survive_delayed_delivery(self) -> None:
        query = section(STATE, "### 查询结果与派生位置")
        self.assert_details(query, "故障未解除期间可达", "同文案去重、队列挤出与切页返回",
                            "不同对象", "已有独立入口或已自动恢复", "重试并读取正确结果")
        self.assert_details(STATE, "从首次可操作起检查", "实际编辑后分别放行成功、失败再重试",
                            "未改字段正常恢复", "保存后重开仍一致", "未编辑路径")

    def test_local_page_facts_have_one_owner_and_preserve_user_state(self) -> None:
        heading = "### 局部结果不改写全局能力与用户选择"
        owners = [p.name for p in REFERENCES.glob("*.md")
                  if heading in p.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, [STATE_NAME])
        contract = section(STATE, heading)
        self.assert_details(contract,
            "记录、区间、查询及版本", "负责该能力的权威生产者明确声明实体级更新",
            "数据到达本身不取得偏好写入资格", "响应式观察器",
            "完整、不完整及再次完整", "另一消费者也保持正确能力", "正式实体级补丁",
            "没有局部结果与共享状态的交接时不增加协调层")
        self.assertIn("分页或区间质量影响共享状态", DATA_AUDIT)
        self.assertIn(heading[4:], section(DATA_AUDIT, "### 外部数据的能力与结果覆盖"))

    def test_preferences_restore_has_one_owner_and_cold_persistence_evidence(self) -> None:
        heading = "### 个人偏好与对象状态按归属恢复"
        owners = [p.name for p in REFERENCES.glob("*.md")
                  if heading in p.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, [STATE_NAME])
        self.assertIn(heading[4:], DATA_AUDIT)
        contract = section(STATE, heading)
        self.assert_details(contract,
            "新默认只影响以后新建，还是同步已有实例，由产品合同决定",
            "读取旧布局、打开面板、预览或取消不取得偏好写入资格",
            "文档身份、内容修订与渲染器的局部实例编号不能互换",
            "临时窗口命名空间不能使长期状态失联",
            "真实持久化完成", "在防抖到期前关闭", "新进程或新会话",
            "不能替代冷恢复证据")

    def test_edit_apply_handoff_retains_document_revision_and_instance(self) -> None:
        contract = section(STATE, "### 状态提交必须到达当前活动投影")
        self.assert_details(contract,
            "稳定文档身份、内容修订、目标实例与当前已生效修订",
            "不能按标题或代码哈希合并独立文档",
            "失败或取消不能先丢失原可用结果",
            "首次应用、编辑改名后的重复应用、同名独立文档",
            "真实应用失败后重试", "仅绑定字段正确不能证明消费者已经更新")
        self.assertIn("编辑后应用到独立实例", DATA_AUDIT)

    def test_progressive_computation_preserves_history_and_live_state(self) -> None:
        contract = section(CACHE, "### 读取范围、粒度与预热按结果决定")
        self.assert_details(contract,
            "可见输出范围、依赖预热范围与完整业务结果范围",
            "不能把某个项目的固定天数或条数当成通用标准",
            "递归状态、持仓和累计统计", "合法起点或可验证检查点",
            "历史浏览与实时消费者分别保持有效上下文",
            "向前补算、直接跳转、返回已算范围及改变周期",
            "未闭合记录反复修订、跨周期定稿及离开期间多条缺口",
            "没有回退、遗漏或重复累计", "只运行本轮获准的必要范围")
        self.assertIn("存在渐进计算时", DATA_AUDIT)

    def test_window_reuse_and_recovery_are_checked_at_their_own_boundaries(self) -> None:
        warmup = section(CACHE, "### 读取范围、粒度与预热按结果决定")
        deadline = section(CACHE, "### 请求全过程的截止与恢复")
        self.assert_details(warmup, "后台消费者", "工作进程重建", "新增量与实际处理量",
                            "暂时失败", "历史终点", "原实例")
        self.assert_details(deadline, "状态码先于正文解析", "Retry-After", "秒数和日期")
        self.assertNotIn("Retry-After", warmup)
        self.assertNotIn("工作进程重建", deadline)

    def assert_details(self, text: str, *details: str) -> None:
        for detail in details:
            with self.subTest(detail=detail):
                self.assertIn(detail, text)

    def test_state_contract_has_one_owner_and_all_active_routes(self) -> None:
        texts = {p.name: p.read_text(encoding="utf-8") for p in REFERENCES.glob("*.md")}
        for heading in (
            "### 代表性规模、消费者扩散与编辑状态",
            "### 状态提交必须到达当前活动投影",
            "### 缓存快照保留内容来源版本",
            "### 编辑表示切换与策略边界",
            "### 查询结果与派生位置",
            "### 异步请求的全部副作用共享当前身份",
            "### 多来源保存状态",
            "### 自动保存先取得当前编辑事实",
            "### 共享限制与等待状态",
            "### 当前未解决状态与尝试历史",
            "### 可见集合与运行依赖分开",
        ):
            with self.subTest(heading=heading):
                self.assertEqual([name for name, text in texts.items() if heading in text.splitlines()], [STATE_NAME])
        prevention = MAIN.split("## 改动前预防", 1)[1].split("## 根因治理", 1)[0]
        remediation = MAIN.split("## 根因治理", 1)[1].split("## 外部工具兼容性", 1)[0]
        lifecycle = DATA_AUDIT.split("## 6. 审计数据与生命周期", 1)[1].split("## 7.", 1)[0]
        for route in (prevention, remediation, lifecycle, REMEDIATION, section(DELIVERY, "### 活动状态与消费者")):
            self.assertIn(STATE_NAME, route)
        query = CACHE.split("## 2. 后台切换与请求缓存", 1)[1].split("## 3.", 1)[0]
        self.assertIn(STATE_NAME, query)
        self.assert_details(DELIVERY, "没有这些表面或状态时不增加专项", "本方法继续负责公共边界和时间过程")

    def test_cached_snapshots_keep_content_provenance_before_request_identity(self) -> None:
        contract = section(STATE, "### 缓存快照保留内容来源版本")
        network = (ROOT / "references/cache-media-and-network-performance.md").read_text(
            encoding="utf-8")
        self.assertEqual(section(network, "## 2. 后台切换与请求缓存").count(STATE_NAME), 1)
        self.assert_details(contract,
            "内容生成时的来源版本或增量边界", "不能把读取时的当前代次借给旧缓存",
            "由既有活动聚合所有者协调", "较新的可变尾部与增量继续保留",
            "缺少可验证的来源版本", "data-consumption-contracts.md",
            "先经正式快照生产者留下可命中的旧结果",
            "再让实时生产者更新当前消费者", "随后才发起同一查询并实际命中缓存",
            "没有新增传输和请求期间的新事件", "合法历史仍可复用",
            "只暂停一个未命中网络请求不足以证明该分支",
            "普通不可变静态缓存不增加实时合并机制")

    def test_current_alerts_resolve_only_matching_attempts_and_keep_history(self) -> None:
        contract = section(STATE, "### 当前未解决状态与尝试历史")
        self.assert_details(contract,
            "业务意图、输入与参数身份、执行尝试和替代关系",
            "不可把历史失败数量直接当作当前失败数量",
            "同一范围的合法重试成功后", "保留原失败、诊断和尝试关系",
            "无关操作的成功不能清除未解决失败", "累计失败历史时保留该语义",
            "经正式入口失败后成功重试", "重开后原诊断仍可查",
            "保留一项无关失败", "旧尝试的迟到结果")

    def test_visibility_filter_preserves_dependencies_and_user_imports(self) -> None:
        contract = section(STATE, "### 可见集合与运行依赖分开")
        self.assert_details(contract,
            "正式来源、角色或内部标记", "不能仅凭文件名、扩展名或尺寸识别",
            "不能删除文件、解除时间线或文档引用", "同名用户导入项同时存在",
            "列表、搜索、筛选和计数消费者", "前者按合同隐藏、后者仍可见",
            "预览、保存重开及本次受影响的导出消费者",
            "没有隐藏要求时", "未受影响的完整链路不因此追加")

    def test_retained_editor_checks_both_content_branches_and_real_handoff(self) -> None:
        contract = section(STATE, "### 编辑表示切换与策略边界")
        self.assert_details(contract,
            "仅初始化一次的参数", "策略插件退出", "排空尚未提交的输入",
            "内容未改变时", "内容已经改变时", "当前本地版本",
            "当前输入的大小、先前实例的创建条件和切换后的处理策略",
            "策略边界两侧及跨界往返", "保留实例的真实生命周期",
            "切回后立即继续输入", "正式保存和重开消费者", "未改分支另核对撤销历史",
            "只有一种表示且不切换策略的普通编辑，不增加重建机制")

    def test_query_state_requires_success_before_empty_and_fresh_position_recovery(self) -> None:
        contract = section(STATE, "### 查询结果与派生位置")
        self.assert_details(contract,
            "是否已有成功结果", "初次加载或后台刷新", "只有成功结果才能证明零条",
            "当前查询的新鲜权威结果", "页码、游标和选中身份", "协调目标缓存",
            "读取失败保持未知", "迟到的校正不得接管", "初次读取失败",
            "带旧结果的刷新失败", "从产品的重试入口取得新结果",
            "没有分页、游标或选择时只检查实际存在的查询状态")

    def test_autosave_captures_edits_before_delayed_notifications_and_old_receipts(self) -> None:
        contract = section(STATE, "### 自动保存先取得当前编辑事实")
        self.assert_details(contract,
            "通知只负责传播，不能充当当前内容真源",
            "对象身份、编辑会话代次与内容修订",
            "正式导出或已同步的状态所有者", "不增加固定等待",
            "一次保存只确认它实际捕获的修订", "关闭、移除、清空",
            "不能把整份旧布局或文档重新恢复进活动实例",
            "暂停正式变更通知", "编辑已经生效而通知尚未发出",
            "暂停正式写入", "释放旧回执及迟到通知",
            "最终持久状态、活动画面和重开结果", "应有撤销能力保留",
            "没有延迟镜像或异步回执的简单状态不增加协调层")
        for heading in ("## 改动前预防", "## 根因治理"):
            route = MAIN.split(heading, 1)[1].split("\n## ", 1)[0]
            row = next(line for line in route.splitlines()
                       if line.startswith("- ") and STATE_NAME in line)
            self.assertIn("自动保存快照与回执", row)

    def test_composite_save_feedback_keeps_operation_scope_and_required_receipts(self) -> None:
        contract = section(STATE, "### 多来源保存状态")
        self.assert_details(contract,
            "操作身份、修订和必要完成回执", "由一个状态所有者派生总体反馈",
            "已保存在本地、已同步和已应用是不同事实",
            "脏修订、离线、重试、失败或未完成", "不让无关操作的错误接管当前表面",
            "返回旧修订", "只有这时才允许总体投影为已完成",
            "durable-operation-governance.md", "hard-to-reproduce-diagnostics.md")

    def test_request_scope_rejects_new_work_after_disposal_and_allows_reopen(self) -> None:
        contract = section(STATE, "### 异步请求的全部副作用共享当前身份")
        self.assert_details(contract,
            "可恢复的查询取消与作用域销毁分开",
            "关闭弹窗后重开按新代次读取",
            "在启动生产者前拒绝新查询",
            "异步续链也不能重新启动",
            "互不取代的独立查询各自保留身份",
            "改回原值也不恢复旧资格",
            "正式读取函数记录调用次数",
            "续链再次尝试读取应为零",
            "预览覆盖输入改变再还原",
            "独立查询互不取消")

    def test_request_reuse_preserves_error_and_editing_contracts(self) -> None:
        contract = section(STATE, "### 异步请求的全部副作用共享当前身份")
        self.assert_details(contract,
            "错误传播、鉴权回调、等待和禁用合同",
            "当前错误需要回传时保留原始原因",
            "辅助查询不属于编辑前提时",
            "不得合并 busy 后阻塞编辑",
            "属于必要前提的查询仍保留禁用",
            "辅助查询等待时仍可编辑")

    def test_failed_query_preserves_the_accepted_descriptor_and_rejects_old_rollback(self) -> None:
        contract = section(STATE, "### 查询结果与派生位置")
        self.assert_details(contract,
            "尚未完成的请求参数与最后成功应用的查询描述分开",
            "页码、游标、筛选范围、数据和总数",
            "同一份已接受结果",
            "选择、导出或批量操作只在实际存在时核对",
            "不能把旧数据标为新页已加载",
            "恢复最后成功位置",
            "旧结果的实际查询范围",
            "回退也必须核对查询身份与请求代次",
            "旧失败不能回退已经成功的新查询",
            "从正式翻页或筛选入口发起失败查询",
            "交错旧失败和新查询成功",
            "不能由测试直接设置页码")

    def test_shared_limits_and_waiting_feedback_consume_current_runtime_facts(self) -> None:
        contract = section(STATE, "### 共享限制与等待状态")
        self.assert_details(contract,
            "从当前配置和实际运行时条件",
            "受影响的正式消费者",
            "哪些继续执行、哪些降级或等待",
            "准确阻塞原因和恢复条件",
            "没有共享限制时，不建立跨功能矩阵",
            "计数范围与单位、资格成熟时点和实际执行或结算时点",
            "取得处理资格不等于结果已提交",
            "待处理数量不能冒充已确认收益",
            "读取失败不能当成零",
            "change-prevention-state-and-capability.md",
            "正式配置和查询入口",
            "未配置、额度耗尽、恢复和延期等待",
            "未受影响能力的反馈",
            "分别经过资格判断和正式执行生产者",
            "不能只改界面文字或由消费端手写原因与计数",
            "不因存在限制新增设置、统计面板或业务规则")

    def test_one_capability_exposes_effective_state_to_its_authorized_consumer(self) -> None:
        contract = section(STATE, "### 共享限制与等待状态")
        self.assert_details(contract,
            "单项能力也区分配置意图与实际生效状态",
            "读取正式执行使用的同一资格条件",
            "有权查看该业务范围的用户",
            "相应正式 API 或查询投影",
            "不能只在全局诊断或高权限后台可见",
            "无新增业务输入时也能通过正式重查观察恢复",
            "不另建状态存储",
            "实际执行被暂停而配置仍启用")

    def test_global_refresh_reaches_current_query_without_applying_drafts(self) -> None:
        contract = section(STATE, "### 查询结果与派生位置")
        self.assert_details(contract,
            "全局刷新 → 当前合格消费者 → 正式查询 → 当前结果",
            "刷新与提交筛选草稿分开",
            "已应用的查询描述、页码和未提交草稿",
            "复用当前身份与请求代次门槛",
            "不为手动查询合同新增事件总线或轮询",
            "不刷新无关或隐藏消费者",
            "从正式全局刷新入口",
            "源数据变化并交错旧响应",
            "不能仅调用页面查询函数证明全局入口已接通")

    def test_request_deadline_is_owned_by_network_method_and_audit_does_not_require_cache(self) -> None:
        heading = "### 请求全过程的截止与恢复"
        owners = [p.name for p in REFERENCES.glob("*.md") if heading in p.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, ["cache-media-and-network-performance.md"])
        lifecycle = DATA_AUDIT.split("## 6. 审计数据与生命周期", 1)[1].split("## 7.", 1)[0]
        self.assert_details(lifecycle, "cache-media-and-network-performance.md", "不因没有缓存而跳过")
        contract = section(CACHE, heading)
        self.assert_details(contract,
            "初始化、排队或连接到响应头、响应体读取和必要解析",
            "不能每经过一个阶段就重新获得完整预算", "持续流式操作按自身",
            "清理计时器、流、订阅及在途标记", "迟到完成不能覆盖新尝试",
            "服务端初始状态曾禁用控件", "重试重新取得真实前置能力",
            "客户端等待超时不能证明服务端写入没有发生",
            "保留原操作身份和输入", "只读请求不增加持久任务或恢复设施",
            "分别暂停响应头、响应体", "服务端已提交但确认丢失")

    def test_semantic_cache_route_reuses_existing_dependency_owner(self) -> None:
        reuse = CACHE.split("## 1. 内容复用与信任边界", 1)[1].split("## 2.", 1)[0]
        self.assertEqual(reuse.count("`derived-artifact-governance.md`"), 1)
        self.assert_details(reuse, "独立于主对象版本变化", "不可变历史或准备与提交分离", "对象引用未变不免除该专项")
        derived = (REFERENCES / "derived-artifact-governance.md").read_text(encoding="utf-8")
        self.assertIn("### 活动读取缓存必须覆盖它实际返回的全部事实", derived)
        self.assertNotIn("### 活动读取缓存必须覆盖它实际返回的全部事实", CACHE)


if __name__ == "__main__":
    unittest.main()

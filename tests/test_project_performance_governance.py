from __future__ import annotations

import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
MAIN_TEXT = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
AUDIT_TEXT = (SKILL_ROOT / "references" / "project-audit.md").read_text(
    encoding="utf-8"
)
PERFORMANCE_TEXT = (
    SKILL_ROOT / "references" / "project-performance-governance.md"
).read_text(encoding="utf-8")

CACHE_MEDIA_TEXT = (
    SKILL_ROOT / "references" / "cache-media-and-network-performance.md"
).read_text(encoding="utf-8")


class ProjectPerformanceGovernanceTests(unittest.TestCase):

    def test_hit_cost_filters_candidates_and_separates_write_admission(self) -> None:
        cost = CACHE_MEDIA_TEXT.split("### 缓存命中仍有计算与调度成本", 1)[1].split("### 元数据读取", 1)[0]
        self.assertIn("先用状态、对象身份等便宜字段排除无资格记录", cost)
        self.assertIn("对一次请求不变的规范化输入和比较键只计算一次", cost)
        heading = "### 命中复用与实际写入分开准入"
        reuse = CACHE_MEDIA_TEXT.split(heading, 1)[1].split("## 2.", 1)[0]
        self.assertNotIn(heading, PERFORMANCE_TEXT)
        for clause in (
            "只检查目标工件、直接依赖和必要内容证明",
            "回执数量不能随无变化的读取次数无界增长",
            "读命中不承担未来写入的磁盘容量准入",
            "实际下载、转换或写入发生前仍检查目标卷余量和新增峰值",
        ):
            self.assertIn(clause, reuse)

    def test_metadata_queries_preserve_lazy_content_and_public_identity(self) -> None:
        section = CACHE_MEDIA_TEXT.split("### 元数据读取与惰性内容分开计量", 1)[1].split(
            "## 2. 后台切换与请求缓存", 1
        )[0]
        for fragment in (
            "`structured-data-boundary.md` 唯一负责",
            "惰性 getter、按需正文或关系展开",
            "遍历、属性展开、复制、递归冻结、只读代理和序列化",
            "不能为建立包装而读取全部正文",
            "共享对象身份及现有公共消费合同",
            "固定目标对象和查询，只增加无关对象数量",
            "正文或块读取次数与跨边界字节",
            "命中、无结果和未触发分支",
            "零读取或明确上限",
            "只迁移它拥有的派生状态",
            "保持源内容、不可变历史与既有内容身份原义",
            "没有惰性内容或相关元数据消费者时不增加投影系统",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)
        self.assertNotIn("### 元数据读取与惰性内容分开计量", PERFORMANCE_TEXT)

    def test_file_responses_measure_transient_reads_and_close_cancelled_streams(self) -> None:
        section = CACHE_MEDIA_TEXT.split("## 5. HTTP 缓存与网络分层", 1)[1].split(
            "## 6. 专项结果", 1
        )[0]
        for fragment in (
            "保留缓存与单次请求的瞬时成本",
            "冷缓存 HEAD",
            "在正文读取前结束",
            "Range 按合同读取所需范围",
            "流式传输遵守背压",
            "取消或失败后关闭流与句柄",
            "缓存总量有上限，不能证明一次未命中",
            "实际读取字节、瞬时分配和句柄释放",
            "只断言没有响应正文或 Content-Length 正确不足以证明成本成立",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_database_preparation_keeps_short_commits_and_rechecks_sources(self) -> None:
        section = PERFORMANCE_TEXT.split("### 批处理、数据库和后台循环", 1)[1].split(
            "### ", 1
        )[0]
        for fragment in (
            "检查事务实际持锁区间",
            "复制、哈希、全历史扫描和聚合准备是否占住写锁",
            "短提交事务内复核会改变结果的来源版本或变化集合",
            "拒绝过期准备结果",
            "独立连接占锁并从正式请求进入",
            "等待上限、取消与重试反馈",
            "同步等待没有拖住无关请求",
            "业务确需锁内工作的，保留明确边界和成本证据",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_cache_media_route_has_one_owner_and_preserves_reuse_boundaries(self) -> None:
        prevention = MAIN_TEXT.split("## 改动前预防", 1)[1].split("## 根因治理", 1)[0]
        self.assertIn("包括后台切换、缓存与图片加载", prevention)
        surface = PERFORMANCE_TEXT.split("### 数据、缓存、媒体和网络", 1)[1].split(
            "### 资源趋势和关闭", 1
        )[0]
        self.assertEqual(surface.count("`cache-media-and-network-performance.md`"), 1)
        self.assertIn("固定读取", surface)
        self.assertIn("惰性内容读取", surface)
        self.assertIn("本方法继续负责性能范围、测量及二次复审", surface)
        reuse = CACHE_MEDIA_TEXT.split("## 1. 内容复用与信任边界", 1)[1].split(
            "## 2. 后台切换与请求缓存", 1
        )[0]
        for fragment in (
            "为哈希、探测、解码、转换、序列化、上传和下载记录内容身份",
            "缓存优化先冻结信任边界",
            "不能在元数据可伪造或粒度不足时冒充内容证明",
            "网络连接池、服务发现缓存和批量请求",
            "过期端点、跨账号连接或吞掉失败",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, reuse)
                self.assertNotIn(fragment, PERFORMANCE_TEXT)

    def test_query_cache_covers_navigation_identity_invalidation_and_late_results(self) -> None:
        query = CACHE_MEDIA_TEXT.split("## 2. 后台切换与请求缓存", 1)[1].split(
            "## 3. 图片生产到实际下载", 1
        )[0]
        ordered = (
            "点击 → 目标页面显示 → 可用数据出现",
            "首次进入、返回已访问页面、过期后返回和显式刷新",
            "复用项目已有查询或状态所有者",
            "全部保存、发布、删除、设置更新及异步任务完成入口",
            "旧在途响应不能重新填入过期数据或接管当前页面",
            "由正式写入口和实际消费者证明结果",
        )
        self.assertEqual([query.index(part) for part in ordered], sorted(query.index(part) for part in ordered))
        for fragment in (
            "站点、账号／权限、完整查询参数和数据类别",
            "合并同键在途请求",
            "有界保留",
            "编辑正文、凭据及要求实时权威性的操作不能直接套用展示缓存",
            "未保存编辑和上传的离开条件",
            "不同筛选／分页／内容类别不串数据",
            "保存失败时仍保留原编辑状态",
            "单元测试只证明工具层",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, query)

        heading = "### 事务缓存与读取一致性"
        transaction = query.split(heading, 1)[1]
        self.assertNotIn(heading, PERFORMANCE_TEXT)
        for fragment in (
            "数据、已加载标记和匹配结果", "同一提交与回滚边界",
            "外层事务", "相同身份重复查询", "交替读取新旧版本",
            "`change-prevention-state-and-capability.md`",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, transaction)

    def test_image_performance_proves_final_download_without_rewriting_source_identity(self) -> None:
        images = CACHE_MEDIA_TEXT.split("## 3. 图片生产到实际下载", 1)[1].split(
            "## 4. 音视频读取、清晰度与实时播放", 1
        )[0]
        for fragment in (
            "图标、头像、列表封面、正文图片和预览",
            "CSS 显示尺寸、设备像素比",
            "currentSrc、自然尺寸、实际格式与响应字节",
            "先查派生物是否已经生成而没有被使用",
            "显示尺寸与源图自然尺寸分开表达",
            "属性展开、模板生成或后续渲染覆盖尺寸和 sizes",
            "不能把展示优化静默写回原始封面或正文",
            "最终浏览器元素和真实网络响应",
            "首屏关键图、普通正文图和屏外图片分别决定",
            "实际清晰度、比例、裁切与布局",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, images)

    def test_http_cache_keeps_access_contract_and_instance_comparison_separate(self) -> None:
        network = CACHE_MEDIA_TEXT.split("## 5. HTTP 缓存与网络分层", 1)[1].split(
            "## 6. 专项结果", 1
        )[0]
        for fragment in (
            "匿名与已登录请求检查公开媒体",
            "未授权与已授权请求检查私有媒体",
            "路由、中间件和 CDN",
            "不能因为请求带登录 Cookie 就把公开资源统一改成 no-store",
            "不能为了公开缓存而放开私有资源",
            "不能对权限或内容仍可变化的地址盲目使用永久 immutable",
            "应用内数据缓存、浏览器内存／磁盘缓存、HTTP 重验证、CDN 命中和回源",
            "Cache-Control、Vary、ETag／条件请求、HEAD 和 Range",
            "304 不等于重新下载完整内容",
            "不同实例或版本的本机与公网数据只能说明各自环境",
            "用户排除的公网范围不成为本机结项前提",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, network)

    def test_performance_remediation_consumes_owner_before_candidate_freeze(
        self,
    ) -> None:
        section = MAIN_TEXT.split("## 根因治理", 1)[1].split(
            "## 外部工具兼容性", 1
        )[0]
        self.assertEqual(
            section.count("`references/project-performance-governance.md`"), 1
        )
        self.assertIn("性能、资源或规模项", section)
        self.assertIn("再按下文生成适用矩阵", PERFORMANCE_TEXT)
        closure = PERFORMANCE_TEXT.split("## 6. 修复交接与二次性能复审", 1)[1]
        ordered = (
            "直接因果检查",
            "二次性能复审",
            "冻结准确候选",
        )
        start = closure.index("先完成直接因果检查")
        positions = [closure.index(fragment, start) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("同一正式入口、代表性输入和当前目标平台上的用户链证据", closure)

    def test_proactive_performance_changes_route_before_writing_without_scope_growth(
        self,
    ) -> None:
        prevention = MAIN_TEXT.split("## 改动前预防", 1)[1].split(
            "## 根因治理", 1
        )[0]
        route = "性能计划或提速：`references/project-performance-governance.md`"
        self.assertEqual(prevention.count(route), 1)
        self.assertLess(prevention.index(route), prevention.index("实施授权才修改"))
        contract = PERFORMANCE_TEXT.split("## 1. 先冻结性能合同和动作边界", 1)[1].split(
            "## 2. 建立阶段、规模和生命周期覆盖矩阵", 1
        )[0]
        for fragment in (
            "性能计划写入前先冻结基线、适用范围、正确性合同与收益判据",
            "缓存、预热、并行、增量处理或加速后端",
            "即使尚无缺陷也执行这一步",
            "局部改动只覆盖获准结果，不自动扩成全仓性能审计",
            "普通解释或只读计划在证据与方案交付后停止，不实施优化",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, contract)

    def test_performance_runs_keep_identity_and_separate_evidence_statuses(
        self,
    ) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        start = "每次性能运行都分配稳定运行身份"
        self.assertEqual(PERFORMANCE_TEXT.count(start), 1)
        contract = measurement.split(start, 1)[1].split(
            "准备宣称硬件加速、指定设备或零拷贝时", 1
        )[0]
        ordered = (
            "基线、候选和比较结果分别保存为不可变记录",
            "比较记录回指参与比较的两轮身份",
            "采集执行终态、预算判定、正确性和环境适用性分开记录",
            "没有权威预算时明确写“未判定”",
            "每项性能与协议主张分别绑定能够直接证明它的同轮证据",
            "传输量和资源量保留原始字节值",
        )
        positions = [contract.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))
        for fragment in (
            "基线读取器、依赖和缓存均绑定自身版本",
            "差分比较只规范化无语义表示，保留业务顺序",
            "不得反复覆盖同一个报告文件",
            "不能用“性能通过”代替“采集完成”",
            "Brotli 与 Gzip 分别执行对应的内容协商探针",
            "其余项保持未执行或未知",
            "十进制 MB 还是二进制 MiB",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, contract)

        output = PERFORMANCE_TEXT.split("## 7. 输出与停止", 1)[1]
        self.assertIn("性能运行身份、基线/候选/比较记录", output)
        self.assertIn("采集终态、预算判定、正确性与环境适用性", output)

    def test_acceleration_claims_have_three_independent_evidence_layers(self) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        start = "准备宣称硬件加速、指定设备或零拷贝时"
        self.assertEqual(PERFORMANCE_TEXT.count(start), 1)
        evidence = measurement.split(start, 1)[1].split("验收门槛与性能评价分开记录", 1)[0]
        ordered = (
            "请求策略、实际后端和数据路径",
            "配置接受、能力协商成功或偏好硬件参数",
            "同一次操作的运行时回执、追踪或正式诊断接口",
            "数据路径从正式生产者追到消费者",
            "三层证据分别输出已证明、已否定或未知",
        )
        positions = [evidence.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))
        for fragment in (
            "框架或加速接口名称不能替物理编码器、设备型号或厂商背书",
            "CPU 回读、上传、跨进程搬运",
            "硬件执行与零拷贝相互独立",
            "减少一次复制也不能证明全链零拷贝",
            "计划后端或早期硬件初始化替后续软件执行背书",
            "没有相关主张时不强制底层追踪",
            "不自行重编运行时、增加原生桥接或扩大验收",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, evidence)
        output = PERFORMANCE_TEXT.split("## 7. 输出与停止", 1)[1]
        self.assertIn("请求策略、实际后端与数据路径各自的证据和未知项", output)

    def test_comprehensive_audit_routes_one_performance_owner(self) -> None:
        section = AUDIT_TEXT.split("## 8. 审计性能、资源与规模", 1)[1].split(
            "## 9. 审计兼容性、安装与外部边界", 1
        )[0]
        self.assertIn("固定读取 `project-performance-governance.md`", section)
        self.assertIn("唯一负责性能覆盖矩阵", section)
        self.assertIn("hard-to-reproduce-diagnostics.md", section)
        self.assertIn("唯一负责阶段、竞争解释、工作放大和资源趋势", section)

    def test_performance_matrix_covers_stage_scale_and_lifecycle(self) -> None:
        for fragment in (
            "新鲜进程、冷缓存、首次可用、惰性初始化或预热、后续热运行",
            "空闲、正常活动、持续活动、突发输入、过载、解除压力后的恢复",
            "普通输入、代表性大输入、大量对象或事件、长项目、长时间运行",
            "成功、失败、取消、重试、模型或配置切换、页面离开、关闭、重启恢复",
            "静态审查可以完成清单和风险分析",
            "不得声称速度、吞吐、泄漏或真实硬件表现已经成立",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PERFORMANCE_TEXT)

    def test_one_cheap_operation_cannot_represent_distinct_cost_topologies(self) -> None:
        for fragment in (
            "按会改变成本拓扑的操作形状拆分",
            "属性原地修改、集合成员增加或删除、拆分或合并",
            "重排或涟漪更新、关系变化和二级投影更新",
            "各选择至少一个代表性操作",
            "一个廉价操作通过不能代表这些结构操作",
            "同一闭合变更集并产生同一种工作放大",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PERFORMANCE_TEXT)

    def test_amplification_and_all_queue_layers_are_audited(self) -> None:
        for fragment in (
            "代表性单次成本 × 实际次数",
            "每条进度写数据库",
            "每个事件重新读取完整任务",
            "操作系统或原生事件队列",
            "线程池或执行器内部等待队列",
            "按键合并映射",
            "不可丢终态",
            "最终权威状态能通过快照或协调扫描恢复",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PERFORMANCE_TEXT)

    def test_stream_shape_and_observability_sinks_are_first_class_work(self) -> None:
        amplification = PERFORMANCE_TEXT.split("## 3. 沿完整用户链计算工作放大", 1)[
            1
        ].split("## 4. 按真实表面检查性能所有权", 1)[0]
        ordered = (
            "总字节量",
            "分片数量与分布",
            "未消费尾部",
            "累计复制和扫描字节",
            "代表性重复分片",
            "一个会跨越协议或 token 边界的对抗切分",
        )
        positions = [amplification.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "一个短前缀加一个剩余大块",
            "日志、追踪、审计、持久重放、缓存和调试导出",
            "正式下游消费者",
            "权威无损记录和有界诊断投影分别核算",
            "二级消费者仍无必要地完整物化并持久化同一大对象",
            "不能为了更快静默降低可诊断性",
            "一次性处理已有权威小上限的内存值",
            "不触发流式工作形状与观测副本闭包",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, amplification)

        closure = PERFORMANCE_TEXT.split("## 6. 修复交接与二次性能复审", 1)[1]
        self.assertIn("真实重复分片下产生累计复制或扫描放大", closure)
        self.assertIn("无必要地完整物化同一大对象", closure)

    def test_runtime_surfaces_have_specific_performance_contracts(self) -> None:
        for fragment in (
            "不可见不等于未实例化",
            "实际查询计划",
            "索引存在但未被使用不算修复",
            "逐项输入重新启动同一进程或加载同一模型",
            "旧代结果不得进入新代任务",
            "实时回调只承担有明确上界的搬运与状态更新",
            "分别测量回调占用时间、排队等待、模型或处理耗时",
            "关闭顺序从停止生产者开始",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PERFORMANCE_TEXT)

    def test_resource_accounting_uses_the_owned_process_tree_and_lifecycle(self) -> None:
        for fragment in (
            "完整进程树核算根进程、子进程和全部后代",
            "不能用父进程工作集、配置的 worker 数或单进程估算替代",
            "共享池或常驻服务基线、单任务增量",
            "任务执行峰值、任务结束后的保留量、空闲回收后的稳定水平",
            "正式关闭后的释放",
            "共享进程只在一个所有者下计入一次",
            "资源总量保持未知",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PERFORMANCE_TEXT)

    def test_execution_context_memory_budget_separates_stack_from_process_total(
        self,
    ) -> None:
        resources = PERFORMANCE_TEXT.split("### 资源趋势和关闭", 1)[1].split(
            "## 5. 建立可比较的测量证据", 1
        )[0]
        ordered = (
            "单个执行上下文的分配账本",
            "线程栈、堆或对象池、共享映射还是设备内存",
            "单实例大小、最大同时实例数",
            "当前目标平台的线程栈预算",
            "最坏调用链 + 框架保留",
            "有界堆对象、复用池或分块处理",
        )
        positions = [resources.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))
        for fragment in (
            "每线程限制独立生效",
            "不能用进程总内存、低并发或正常短跑替它背书",
            "改到堆上只退出栈耗尽风险",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, resources)

    def test_retained_resource_closure_bounds_items_aggregate_and_transient_peak(
        self,
    ) -> None:
        resources = PERFORMANCE_TEXT.split("### 资源趋势和关闭", 1)[1].split(
            "## 5. 建立可比较的测量证据", 1
        )[0]
        ordered = (
            "从正式内容身份展开完整保留闭包",
            "活动工作副本",
            "预览、索引、DOM 或设备投影",
            "单对象成本和当前最外层正式所有者内的累计成本",
            "正常路径与最坏生命周期的同时峰值",
        )
        positions = [resources.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "单对象大小、活动对象数量",
            "操作过程中的瞬时峰值",
            "单文件、单请求或单标签有限，不能证明",
            "硬上界",
            "拒绝、回收、卸载或降级语义",
            "不会因此自动触发无关的全仓容量治理",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, resources)

    def test_read_only_measurement_cannot_mutate_user_state(self) -> None:
        for fragment in (
            "只读性能审计不能借“需要测量”改变项目状态",
            "自动迁移 schema、写运行缓存",
            "不得把它直接指向用户真实数据根",
            "数据库只读连接、隔离数据根或经过内容身份核对的副本",
            "不能把它造成的结果归到产品",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, PERFORMANCE_TEXT)

    def test_each_optimization_remeasures_its_direct_work_before_broad_regression(self) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        ordered = (
            "根因假设连接到一个能够直接观察的工作量",
            "同一正式入口、输入身份和冷、热或命中状态",
            "再运行宽泛回归",
            "停止叠加优化",
            "重新取得 profile 或查询计划并更新根因",
        )
        positions = [measurement.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

    def test_suite_time_is_not_compared_when_collected_workload_changes(self) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        for fragment in (
            "实际收集到的测试身份、参数化展开、夹具、并行方式",
            "测试新增、删除、改名、改变选择范围或迁移执行路径后",
            "只作为对应身份的正确性回归证据",
            "不能据此声称产品或测试套件获得了性能提升",
            "冻结共同测试身份或建立独立代表性 benchmark",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, measurement)

    def test_smaller_workload_cannot_close_the_original_performance_contract(self) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        for fragment in (
            "性能优化和容量合同变化必须分账",
            "正式入口继续接受相同的代表性输入",
            "缩小允许输入规模、降低原有容量上限",
            "拒绝此前合法输入",
            "不能被记为性能优化",
            "由产品合同的权威来源确认",
            "原性能发现仍然开放",
            "较小工作负载下的更快数字只证明较小边界",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, measurement)

    def test_approximation_cannot_masquerade_as_exact_optimization(self) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        for fragment in (
            "近似捷径不能伪装成等价优化",
            "候选数量上限、采样、代表项或锚点比较、近似搜索",
            "质量、完整性或产品合同变化",
            "未优化的参考实现或其它结果预言",
            "代表性与对抗性输入",
            "输出集合、排序、召回、精度、终态",
            "只证明比较次数、延迟或资源下降不构成等价证据",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, measurement)

    def test_logical_retention_requires_product_authority_and_preview(self) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        ordered = (
            "物理存储维护与业务记录的逻辑淘汰必须分账",
            "性能目标不能凭空发明 30 天、365 天等保留期",
            "权威数据生命周期决定",
            "时间字段、终态与进行中关系、豁免项",
            "报告或快照依赖和恢复语义",
            "现有数据生成可核对的影响预演",
            "迁移、回滚、观测与异常停止条件",
        )
        positions = [measurement.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("不能把删除数据记为性能修复", measurement)

    def test_performance_regression_guard_is_bounded_on_bad_candidate(self) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        for fragment in (
            "在故障或退化实现上也必须有界",
            "计数预算或断路器，一旦超过预算立即失败",
            "规模更小但仍能区分正确与退化实现的固定夹具",
            "能够按准确进程树安全回收的外部超时",
            "不能先让病态工作完整跑完再断言",
            "不能要求维护者猜测进程身份后手工终止",
            "已知坏候选在规定边界内失败",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, measurement)

    def test_gate_compliance_is_not_overclaimed_as_performance_health(self) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        for fragment in (
            "验收门槛与性能评价分开记录",
            "权威预算被超过时是合同失败",
            "预算内只证明该项门禁成立",
            "不能自动推出整体性能健康",
            "体验风险或优化候选",
            "门禁仍然通过",
            "不能把风险改写成合同失败",
            "没有权威预算时",
            "待确认的产品判断",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, measurement)

    def test_automatic_parallelism_preserves_absolute_and_relative_guards(self) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        for fragment in (
            "自动并发策略以已经声明的用户结果为选择目标",
            "总耗时、尾部延迟、启动与收尾固定成本",
            "相同输入、后端和缓存条件",
            "独立的绝对安全上限与同机相对不退化",
            "相对改善不能关闭已经超过的用户预算",
            "候选运行前分别冻结并记录权威来源",
            "不能让已经看见的候选数字反向成为它自己的通过标准",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, measurement)

    def test_performance_gate_relation_must_match_the_user_result(self) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        ordered = (
            "对应的用户结果、测量边界和判定关系",
            "吞吐、单项延迟、尾部延迟和资源上限分别成立",
            "一个目标改善不要求无关子指标同步改善",
            "验证器判据缺陷",
            "历史合格样本和反例",
            "不能修改产品迎合错误指标",
        )
        positions = [measurement.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

    def test_audit_owned_observers_are_terminal_before_timing(self) -> None:
        measurement = PERFORMANCE_TEXT.split("## 5. 建立可比较的测量证据", 1)[1].split(
            "## 6. 修复交接与二次性能复审", 1
        )[0]
        ordered = (
            "第一条计时前",
            "取得终态",
            "不启动无边界目录遍历",
            "重叠期间取得的全部性能数字失效",
            "重新核对资源",
        )
        positions = [measurement.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("不能擅自终止", measurement)
        self.assertIn("不能与审计自扰合并成产品结论", measurement)

    def test_closure_requires_invariants_user_chain_and_reaudit(self) -> None:
        closure = PERFORMANCE_TEXT.split("## 6. 修复交接与二次性能复审", 1)[1]
        ordered = (
            "一个直接保护性能不变量的目标检查",
            "同一正式入口、代表性输入和当前目标平台上的用户链证据",
            "正确性、取消、错误、恢复和资源所有权没有因提速退化",
            "最后一次性能相关修改之后",
            "重新生成一次二次性能复审",
        )
        positions = [closure.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "新的原生或执行器队列是否无界",
            "事件限频是否丢终态",
            "缓存是否跨越信任边界",
            "关闭后入口是否重启服务",
            "验证器是否写入用户数据或全局缓存",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, closure)

    def test_worker_crash_keeps_current_attempt_cause_across_host_restart(
        self,
    ) -> None:
        closure = PERFORMANCE_TEXT.split("## 6. 修复交接与二次性能复审", 1)[1]
        ordered = (
            "操作接受点",
            "精确失败分类",
            "正式入口接受一次真实操作",
            "原操作身份、尝试 generation、实际可执行文件",
            "结构化退出状态或操作系统崩溃证据",
            "原操作先进入准确终态",
            "只为新的操作建立新 generation",
            "提交一个合法操作",
            "正式消费者取得完整结果",
        )
        positions = [closure.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))
        for fragment in (
            "`durable-operation-governance.md`",
            "`hard-to-reproduce-diagnostics.md`",
            "不能把当前失败改写成“没有活动任务”",
            "执行器仍可用",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, closure)

    def test_secondary_reaudit_precedes_candidate_freeze_and_expensive_qualification(
        self,
    ) -> None:
        closure = PERFORMANCE_TEXT.split("## 6. 修复交接与二次性能复审", 1)[1]
        workflow = "先完成直接因果检查" + closure.split(
            "先完成直接因果检查", 1
        )[1].split("完整测试、静态检查", 1)[0]
        ordered = (
            "直接因果检查",
            "二次性能复审",
            "冻结准确候选",
            "最终完整用户链、规模、视觉、原生或其它昂贵资格检查",
        )
        positions = [workflow.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))

        for fragment in (
            "候选保持未冻结",
            "不能先用完整套件取得完成资格",
            "相关资格立即失效并返回二次复审与候选冻结",
            "为何对最终候选仍然新鲜",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, workflow)


if __name__ == "__main__":
    unittest.main()

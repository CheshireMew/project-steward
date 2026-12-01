from __future__ import annotations

import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
AUDIT_TEXT = (
    SKILL_ROOT / "references" / "project-audit-release-and-evidence.md"
).read_text(encoding="utf-8")
LICENSE_TEXT = (
    SKILL_ROOT / "references" / "license-governance.md"
).read_text(encoding="utf-8")
DESKTOP_TEXT = (
    SKILL_ROOT / "references" / "desktop-app-governance.md"
).read_text(encoding="utf-8")


class ReleaseArtifactProvenanceGovernanceTests(unittest.TestCase):
    def test_website_checks_bind_effective_chain_and_stage_purpose(self) -> None:
        website = AUDIT_TEXT.split("### 网站部署核对完整访问链与检查目的", 1)[1].split(
            "### 制品复用核对物理共享与迁移后的依赖", 1
        )[0]
        ordered = (
            "真实域名与协议", "CDN 或反向代理", "静态服务与应用", "页面、资源和跳转",
            "应用程序、部署管理器、有效代理配置、静态资源和数据版本",
            "旧站基准、候选预检与切换后入口", "相同的有效访问规则",
        )
        positions = [website.index(item) for item in ordered]
        self.assertEqual(positions, sorted(positions))
        for item in (
            "项目唯一 URL 合同", "保留路径段、查询参数及重定向语义",
            "等价表示不会误报", "真实的资源缺失、状态或跳转变化仍会失败",
            "归档、分页、作者页、订阅源、跳转、媒体或缺失响应",
            "检查目的、输入身份、范围、耗时、是否阻断访问或写入",
            "全量对比、代表性激活检查或无需重跑项",
            "维护内保留必须观察当前实例与真实访问链的步骤",
            "不能把后者宣称为全站输出已重新验证", "derived-artifact-governance.md",
            "同版本空操作、预检复用和完整新预检分别计时",
            "维护窗口与总耗时分开", "project-performance-governance.md",
            "本清单不增加运行、联网或部署权限", "没有网站交付的项目不进入本项",
        ):
            with self.subTest(item=item):
                self.assertIn(item, website)

    def test_shared_artifacts_keep_immutable_proof_and_real_dependency_targets(self) -> None:
        shared = AUDIT_TEXT.split("### 制品复用核对物理共享与迁移后的依赖", 1)[1].split(
            "### 负向验收先证明操作能够被触发", 1
        )[0]
        for item in (
            "物理对象、链接目标、允许修改者及不可变约束", "不同路径不证明内容独立",
            "硬链接的原地写入会影响其它入口", "当前文件系统确实保证该语义",
            "hard-to-reproduce-diagnostics.md", "不另建一套缓存身份",
            "先形成独立对象或按既有发布边界原子替换", "再核对原候选与基线身份",
            "最终运行根及正式加载器", "正式依赖闭包和允许根",
            "链接存在、目标字节暂时相同或主入口哈希正确",
            "合法的共享依赖不因位于程序目录之外被拒绝",
            "独立副本且没有共享或迁移关系时，不增加链接专项",
            "不复制整个环境来补证据",
        ):
            with self.subTest(item=item):
                self.assertIn(item, shared)

    def test_release_audit_consumes_installable_identity_contract(self) -> None:
        section = AUDIT_TEXT.split("实际制品组件溯源账本", 1)[1].split(
            "### GitHub 仓库必须审计实际上传边界", 1
        )[0]
        ordered = (
            "可安装产物先冻结交付与升级身份",
            "目标平台、构建 profile、包或应用 ID",
            "版本与构建号",
            "产物形态与 ABI",
            "签名证书指纹",
            "覆盖升级基线",
            "最终路径与摘要",
        )
        positions = [section.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))
        for fragment in (
            "组件闭包通过不能替代这些身份",
            "与冻结合同不同都使可发布条件失败关闭",
            "私钥、密钥库、密码和 GitHub Secrets",
            "不写入账本或诊断输出",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_actual_artifact_inventory_precedes_component_and_rights_closure(self) -> None:
        section = AUDIT_TEXT.split("实际制品组件溯源账本", 1)[1].split(
            "### GitHub 仓库必须审计实际上传边界", 1
        )[0]
        ordered = (
            "打包器对当前候选生成的分析、目录表或等价成员清单",
            "最终提取或展开后的制品重新枚举实际文件",
            "逐个把实际文件、模块、原生库、插件、数据文件、runtime hook 和 bootloader",
            "拥有它的发行包、运行时、构建工具或项目组件",
            "版本、取得来源、引入路径、许可证与再分发义务",
            "发布条件失败关闭",
        )
        positions = [section.index(fragment) for fragment in ordered]
        self.assertEqual(positions, sorted(positions))
        for fragment in (
            "应用导入、运行依赖锁、打包 spec、include/exclude 规则或人工组件表",
            "打包工具注入的启动器和运行时载荷",
            "实际成员没有唯一所有者",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_build_graph_is_distinct_from_runtime_dependencies(self) -> None:
        for owner, text in (("audit", AUDIT_TEXT), ("desktop", DESKTOP_TEXT)):
            with self.subTest(owner=owner):
                self.assertIn("构建依赖锁", text)
                self.assertIn("运行依赖锁", text)
                self.assertIn("打包器", text)
                self.assertIn("hooks", text)
                self.assertIn("传递依赖", text)

    def test_license_consumer_maps_injected_members_and_fails_closed(self) -> None:
        section = LICENSE_TEXT.split("### 下载、安装与再分发分别成立", 1)[1].split(
            "## 4. 重新授权", 1
        )[0]
        for fragment in (
            "消费 `project-audit-release-and-evidence.md` 的实际制品组件溯源账本",
            "每个实际文件、模块、原生库、runtime hook、bootloader 和数据文件",
            "唯一映射到所属发行包、运行时、构建工具或项目组件",
            "构建工具注入的 bootloader、启动器和运行时载荷",
            "所有者未知或映射含糊时",
            "权利闭包失败关闭",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)

    def test_no_package_authority_keeps_current_artifact_unverified(self) -> None:
        section = AUDIT_TEXT.split("用户未授权生成或打包时", 1)[1].split(
            "### GitHub 仓库必须审计实际上传边界", 1
        )[0]
        for fragment in (
            "不为了补齐账本启动打包",
            "已有制品和旧打包分析可以发现候选组件与审计缺口",
            "不能证明它们对应当前源码、配置和构建环境",
            "当前包层保持未验证",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, section)


if __name__ == "__main__":
    unittest.main()

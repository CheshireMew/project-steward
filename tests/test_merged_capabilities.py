from __future__ import annotations

import re
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
SKILL_TEXT = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
AGENT_TEXT = (SKILL_ROOT / "agents" / "openai.yaml").read_text(
    encoding="utf-8"
)
REFERENCE_COMPANIONS = {
    "desktop-app-governance.md": ("desktop-window-lifecycle-and-verification.md",),
    "implementation-review.md": ("implementation-review-visual-evidence.md",),
    "interaction-motion.md": ("interaction-navigation-and-media-lifecycle.md",),
    "root-cause-remediation.md": ("root-cause-verification-and-closure.md",),
}


def read_reference(name: str) -> str:
    names = (name, *REFERENCE_COMPANIONS.get(name, ()))
    return "".join(
        (SKILL_ROOT / "references" / current).read_text(encoding="utf-8")
        for current in names
    )


PROJECT_RESEARCH_REFERENCES = (
    "project-research.md",
    "project-effectiveness-review.md",
    "project-research-report.md",
)


class MergedCapabilityTests(unittest.TestCase):

    def test_every_active_reference_has_a_main_route(self) -> None:
        active = {path.name for path in (SKILL_ROOT / 'references').glob('*.md')}
        routed = set(re.findall('references/([A-Za-z0-9._-]+\\.md)', SKILL_TEXT))
        # These methods have an explicit reader in their routed owner. A bare
        # cross-reference elsewhere must not hide a missing dispatch.
        indirect = {
            "project-performance-governance.md": {
                "operation-cost-and-value.md": "完整读取",
                "cache-media-and-network-performance.md": "固定读取",
            },
            "project-audit.md": {"project-audit-data-and-lifecycle.md": "完整读取该清单"},
            "durable-operation-governance.md": {"durable-operation-verification.md": "完整读取"},
        }
        dispatched = set()
        for owner, rules in indirect.items():
            self.assertIn(owner, routed)
            lines = (SKILL_ROOT / "references" / owner).read_text(encoding="utf-8").splitlines()
            for name, instruction in rules.items():
                with self.subTest(owner=owner, method=name):
                    self.assertTrue(any(f"`{name}`" in line and instruction in line for line in lines))
                    dispatched.add(name)
        self.assertEqual(active, routed | dispatched)

    def test_user_environment_resources_have_one_active_route(self) -> None:
        reference = SKILL_ROOT / 'references' / 'user-environment-governance.md'
        schema = SKILL_ROOT / 'assets' / 'user-environment' / 'profile.schema.json'
        script = SKILL_ROOT / 'scripts' / 'user_environment_profile.py'
        for path in (reference, schema, script):
            with self.subTest(path=path.name):
                self.assertTrue(path.is_file())
        section = SKILL_TEXT.split('## 用户环境档案与执行环境', 1)[1].split('## 项目综合审计', 1)[0]
        for route in ('references/user-environment-governance.md', 'assets/user-environment/profile.schema.json', 'scripts/user_environment_profile.py'):
            with self.subTest(route=route):
                self.assertIn(route, section)
        self.assertNotIn('references/', reference.read_text(encoding='utf-8'))

    def test_desktop_presentation_and_capture_contracts_are_active(self) -> None:
        desktop = read_reference('desktop-app-governance.md')
        for fragment in ('窗口呈现状态矩阵', '外框尺寸是整个窗口占据的屏幕矩形', '系统标题栏、最小化、最大化、关闭按钮和调整大小边缘是平台保留区', '用户移动窗口后', 'A → B → A', '屏幕捕获产品的自有窗口可见性', '从最终录制产物解码控制窗口所在区域'):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, desktop)
        self.assertIn('references/desktop-app-governance.md', SKILL_TEXT)

    def test_project_research_capability_is_fully_migrated(self) -> None:
        for name in PROJECT_RESEARCH_REFERENCES:
            with self.subTest(name=name):
                path = SKILL_ROOT / 'references' / name
                self.assertTrue(path.is_file())
                self.assertIn(f'references/{name}', SKILL_TEXT)
                text = path.read_text(encoding='utf-8')
                self.assertNotIn('references/', text)
                self.assertNotIn('`SKILL.md`', text)
        archive_script = SKILL_ROOT / 'scripts' / 'extract_project_archive.ps1'
        self.assertTrue(archive_script.is_file())
        self.assertIn('scripts/extract_project_archive.ps1', SKILL_TEXT)
        script_text = archive_script.read_text(encoding='utf-8')
        research_section = SKILL_TEXT.split('## 项目研究与讲解', 1)[1].split('## 项目基线与模板', 1)[0]
        self.assertIn('[Parameter(Mandatory = $true, Position = 1)]', script_text)
        self.assertNotIn('.project-steward-extracted', script_text)
        self.assertNotIn('E:\\Code\\Example', script_text)
        self.assertIn('E:\\Code\\Example', research_section)
        self.assertIn('-DestinationRoot <目标根>', research_section)

    def test_media_surface_governance_is_routed_and_observable(self) -> None:
        root_cause = read_reference('root-cause-remediation.md')
        desktop = read_reference('desktop-app-governance.md')
        self.assertIn('references/root-cause-remediation.md', SKILL_TEXT)
        for fragment in ('源媒体或正式素材', '输出尺寸与比例契约', '渲染表面的逻辑尺寸与物理像素', '布局容器与外壳空间预算'):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, root_cause)
        self.assertIn('程序化调用或自动化 `Invoke`', desktop)
        self.assertIn('真实指针点击验证命中', desktop)

    def test_desktop_launch_prewarm_and_audio_modes_have_real_acceptance(self) -> None:
        desktop = read_reference('desktop-app-governance.md')
        for fragment in ('进程树可见表面合同', '不能只隐藏第一层启动器', '实际宿主解析并经过正常用户入口执行', '昂贵资源准备与活动设备会话分离', '被动准备与活动会话', '不能借“预热”提前取得这些活动设备和外部副作用', '说完后播放模式必须按', '播放期间的输出不能再次成为新一段输入', '环境噪音不会独立触发播放或形成反馈循环'):
            with self.subTest(owner='desktop', fragment=fragment):
                self.assertIn(fragment, desktop)
        self.assertIn('references/desktop-app-governance.md', SKILL_TEXT)

    def test_distillation_and_ui_governance_have_active_consumers(self) -> None:
        for name in ('conversation-learning-and-self-evolution.md', 'user-environment-governance.md', 'local-file-workspace-governance.md'):
            with self.subTest(name=name):
                self.assertTrue((SKILL_ROOT / 'references' / name).is_file())
                self.assertIn(f'references/{name}', SKILL_TEXT)


if __name__ == "__main__":
    unittest.main()

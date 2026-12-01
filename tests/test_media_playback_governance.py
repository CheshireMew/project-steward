from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"
OWNER_NAME = "cache-media-and-network-performance.md"
MEDIA = (REFERENCES / OWNER_NAME).read_text(encoding="utf-8")
PERFORMANCE = (REFERENCES / "project-performance-governance.md").read_text(encoding="utf-8")
NATIVE_HEADING = "## 4. 音视频读取、清晰度与实时播放"
NATIVE = MEDIA.split(NATIVE_HEADING, 1)[1].split("## 5. HTTP 缓存与网络分层", 1)[0]


def section(heading: str) -> str:
    return NATIVE.split(heading, 1)[1].split("\n### ", 1)[0]


class MediaPlaybackGovernanceTests(unittest.TestCase):
    def assert_details(self, text: str, *details: str) -> None:
        for detail in details:
            with self.subTest(detail=detail):
                self.assertIn(detail, text)

    def test_media_route_has_one_owner_and_excludes_unrelated_work(self) -> None:
        route = PERFORMANCE.split("### 数据、缓存、媒体和网络", 1)[1].split("### 资源趋势和关闭", 1)[0]
        self.assertEqual(route.count(f"`{OWNER_NAME}`"), 1)
        self.assert_details(route, "音视频预览与导出", "固定读取", "本方法继续负责性能范围、测量及二次复审")
        owners = [path.name for path in REFERENCES.glob("*.md")
                  if NATIVE_HEADING in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(owners, [OWNER_NAME])
        self.assert_details(NATIVE, "仅涉及静态图片或普通文件下载时不增加本节音视频验收")

    def test_late_ranges_and_sparse_samples_bound_actual_decode_work(self) -> None:
        reads = section("### 区间读取与重复初始化")
        self.assert_details(reads,
            "请求的源时间区间、实际读取字节与解码跨度、探测次数",
            "靠近素材尾部的短区间", "邻近关键帧定位后处理必要范围",
            "稀疏采样", "不能为少量样本连续解码中间整段",
            "索引缺失或编码限制", "分别随源数量和片段数量增长",
            "惰性打开必须保留正式输入校验、错误反馈和释放",
            "预览、缩略图、音频与导出逐个检查其真实构造路径")

    def test_pixels_and_source_clock_are_proved_at_the_final_consumer(self) -> None:
        pixels = section("### 实际像素、代理与帧时钟")
        self.assert_details(pixels,
            "源素材 → 代理或派生物 → 实际解码尺寸 → 渲染缓冲 → 最终视口",
            "逻辑尺寸与物理像素", "窗口视口和设备像素比",
            "宽高比、源尺寸上限、窗口变化和跨缩放屏幕切换",
            "不能静默牺牲清晰度", "源帧率、项目帧率、时间基和区间端点分别换算",
            "最后一帧", "不能把项目帧号直接当作源帧号",
            "最终消费者的缓冲尺寸、实际画面及同时间点对照")

    def test_full_application_playback_keeps_export_integrity(self) -> None:
        playback = section("### 完整应用与竞争负载")
        self.assert_details(playback,
            "实际媒体时钟相对墙钟的推进率", "音频连续性与杂音",
            "帧间隔及最大停顿、音画同步和界面响应",
            "单独播放器正常，不能证明完整编辑器正常",
            "剪辑前后、定位和倍率切换", "后台编码同时工作",
            "完整进程树", "实际线程及峰值占用", "只降低进程优先级",
            "实时预览可按既有合同跳过迟到的显示帧",
            "离线导出继续完整产出必需帧与音频，不复用预览丢帧策略",
            "首帧等待、稳定播放和切换后的恢复")


if __name__ == "__main__":
    unittest.main()

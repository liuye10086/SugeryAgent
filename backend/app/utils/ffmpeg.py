"""FFmpeg 工具函数"""

import asyncio
import subprocess
import json
import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class QualityReport:
    """视频质量检测报告"""
    duration_seconds: float
    resolution: str
    has_black_frames: bool
    black_frame_percentage: float
    is_blurry: bool
    blur_score: float
    is_valid: bool
    issues: list[str]


async def transcode(input_path: str, output_path: str, ffmpeg_path: str = "ffmpeg") -> str:
    """转码视频为 H.264 1080p

    Returns:
        output_path: 转码后文件路径
    """
    cmd = [
        ffmpeg_path,
        "-i", input_path,
        "-c:v", "libx264",
        "-c:a", "aac",
        "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2",
        "-preset", "medium",
        "-crf", "23",
        "-r", "30",
        "-y",
        output_path,
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()

    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg 转码失败: {stderr.decode()}")

    return output_path


async def extract_frames(
    video_path: str,
    output_dir: str,
    interval_seconds: int = 4,
    ffmpeg_path: str = "ffmpeg",
) -> list[tuple[float, str]]:
    """从视频中每 N 秒抽取一帧

    Returns:
        list[(时间戳秒, 图片路径)]
    """
    os.makedirs(output_dir, exist_ok=True)
    output_pattern = os.path.join(output_dir, "frame_%06d.jpg")

    cmd = [
        ffmpeg_path,
        "-i", video_path,
        "-vf", f"fps=1/{interval_seconds}",
        "-q:v", "2",
        "-y",
        output_pattern,
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    await proc.communicate()

    # 收集结果
    frames = []
    for filename in sorted(os.listdir(output_dir)):
        if filename.endswith(".jpg"):
            filepath = os.path.join(output_dir, filename)
            # 从文件名推断时间戳
            frame_num = int(filename.replace("frame_", "").replace(".jpg", ""))
            timestamp = (frame_num - 1) * interval_seconds
            frames.append((timestamp, filepath))

    return frames


async def cut_fragment(
    video_path: str,
    start_time: float,
    end_time: float,
    output_path: str,
    ffmpeg_path: str = "ffmpeg",
) -> str:
    """切割视频片段"""
    cmd = [
        ffmpeg_path,
        "-ss", str(start_time),
        "-i", video_path,
        "-t", str(end_time - start_time),
        "-c", "copy",
        "-avoid_negative_ts", "make_zero",
        "-y",
        output_path,
    ]
    proc = await asyncio.create_subprocess_exec(*cmd)
    await proc.communicate()
    return output_path


async def stitch_videos(
    fragment_list: list[tuple[str, float, float]],  # [(路径, 开始秒, 结束秒)]
    output_path: str,
    step_titles: Optional[list[str]] = None,
    ffmpeg_path: str = "ffmpeg",
) -> str:
    """拼接视频片段 + 步骤标题叠加

    Args:
        fragment_list: [(文件路径, 开始时间, 结束时间), ...]
        output_path: 输出文件路径
        step_titles: 每个片段的标题（用于 drawtext 叠加）
    """
    # 先 concat
    concat_list_path = output_path + ".concat.txt"
    with open(concat_list_path, "w") as f:
        for path, _, _ in fragment_list:
            f.write(f"file '{path}'\n")

    # 简化的 concat（无标题叠加），完整版在阶段 3 实现
    cmd = [
        ffmpeg_path,
        "-f", "concat",
        "-safe", "0",
        "-i", concat_list_path,
        "-c", "copy",
        "-y",
        output_path,
    ]
    proc = await asyncio.create_subprocess_exec(*cmd)
    await proc.communicate()

    os.remove(concat_list_path)
    return output_path


async def quality_check(video_path: str, ffmpeg_path: str = "ffmpeg") -> QualityReport:
    """视频质量检测：时长、黑屏、模糊"""
    issues = []

    # 获取视频信息
    cmd = [
        ffmpeg_path,
        "-i", video_path,
        "-f", "null", "-",
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    info = stderr.decode()

    # 解析时长和分辨率
    duration = 0.0
    resolution = "unknown"
    for line in info.split("\n"):
        if "Duration" in line:
            parts = line.split(",")[0].split()
            h, m, s = parts[1].split(":")
            duration = float(h) * 3600 + float(m) * 60 + float(s.split(".")[0])
        if "Stream #0:0" in line and "Video" in line:
            # 提取分辨率
            for token in line.split(","):
                if "x" in token and all(c.isdigit() or c == "x" for c in token.strip()):
                    resolution = token.strip()

    # 基础校验
    if duration < 60:
        issues.append(f"视频过短 ({duration:.0f}秒)")

    return QualityReport(
        duration_seconds=duration,
        resolution=resolution,
        has_black_frames=False,  # TODO: 实现黑屏检测
        black_frame_percentage=0.0,
        is_blurry=False,  # TODO: 实现模糊检测
        blur_score=0.0,
        is_valid=len(issues) == 0,
        issues=issues,
    )

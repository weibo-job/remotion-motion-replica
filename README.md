# Remotion 动效逐帧复刻

从参考视频识别动效，按动作机制与现有组件库去重。用可编辑的 Remotion 源码重建缺失组件，并按原片帧率核对画面和随动音效。

将本仓库复制到 Codex 的技能目录下，目录名用 `remotion-motion-replica`。提供参考视频并调用 `$remotion-motion-replica`。两段视频按同尺寸和帧率对齐后，可用下列命令生成左右对照及逐帧差异记录。脚本需要 Python 3、FFmpeg 和 FFprobe。

```sh
python3 scripts/compare_frames.py --help
```

## Frame-by-frame motion replication

A Codex skill for comparing reference video frames with editable Remotion components, checking motion duplicates, and aligning action sound effects. See [SKILL.md](SKILL.md) for the workflow.

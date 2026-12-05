# 假如日本没有无条件投降 — 架空历史地图动画

用 Python 逐帧生成的一部战略地图风格架空历史短片（1920×1080，30fps，约 3 分 47 秒），字幕和界面为手机观看放大。

本仓库只包含代码，不包含成片视频、预览图、地图数据和字体——这些都可以用下面的脚本下载或生成。

## 简介

- **剧情**：1945 年 8 月宫城事件政变成功，日本没有接受《波茨坦公告》，战争多打了七个月：
  美军登陆九州（奥林匹克行动）与关东（冠冕行动）、苏军登陆北海道，最终日本被美、苏、英联邦、中国四国分区占领。人物均为虚构。
- **地图**：Natural Earth 1:50m / 1:10m 两级精度随缩放切换；按 1945 年中国视角绘制国界（外蒙古、唐努乌梁海、台湾、钓鱼岛、南海诸岛等）。
  日军占领区用斜线表示军事控制、不改变主权颜色。
- **画面元素**：1945 年真实战斗序列的部队番号牌（FM 21-30 风格兵种符号）、移动与交战、舰队与登陆艇、B-29 航线、原子弹与神风特攻效果、
  皇居平面图、四国分区斜线、事件卡、人物独白、盖章、人物结局卡和片尾字卡。无旁白。
- **配乐**：默认使用 `src/audio.py` 原创合成的配乐与音效；也可以用 `--bgm` 指定外部音轨。

## 目录

| 路径 | 说明 |
| --- | --- |
| `src/scenes_japan.py` | 分镜脚本，所有时间都是绝对秒数，坐标为（经度，纬度） |
| `src/render.py` | 时间线与逐帧绘制，管道输出给 ffmpeg |
| `src/geo.py` | 地图图层的读取、投影、分级简化、分区区域与缓存 |
| `src/audio.py` | 合成配乐、音效与混音 |
| `scripts/cover.py` | 生成 9:16 抖音竖版封面（四国分区地图 + 标题） |
| `scripts/china_still.py` | 导出 1945/1946 年中国地图审核静帧 |
| `scripts/b29test.py` | B-29 航线绘制的单元测试图 |
| `scripts/fetch_fonts.sh` | 下载 Noto Serif/Sans SC 字体（SIL OFL）到 `fonts/` |
| `scripts/fetch_data.sh` | 下载 Natural Earth 地图数据（公有领域）到 `data/raw/` |

## 依赖

- Python 3.10+，`pip install -r requirements.txt`（numpy、pillow、shapely）
- ffmpeg（导出视频时需要；只导出预览 PNG 不需要）
- curl（下载字体和地图数据）

## 渲染

所有命令都在仓库根目录执行，输出写到 `build/`。

```bash
pip install -r requirements.txt
scripts/fetch_fonts.sh                          # 字体，约 40 MB
scripts/fetch_data.sh                           # 地图数据，约 220 MB

python3 -m src.render --preview 14 172          # 只导出这几秒的预览 PNG（build/preview_japan_*.png）
python3 -m src.render --range 166 170           # 只渲染 166–170 秒的测试片段
python3 -m src.render                           # 完整成片：build/jiaru_riben_meiyou_wutiaojian_touxiang.mp4
python3 -m src.render --bgm 音轨.mp4 --no-sfx    # 使用外部音轨，关闭合成音效
python3 -m src.render --scale 2                 # 原生 4K（3840×2160）

PYTHONPATH=. python3 scripts/cover.py           # 9:16 封面：build/cover_9x16.png
PYTHONPATH=. python3 scripts/china_still.py     # 中国地图审核静帧：build/china_1945.png、build/china_1946.png
```

其他选项：`--jobs N` 并行进程数（默认 CPU 核数），`--crf N` x264 质量，`--out 路径` 输出文件。
第一次运行会把投影和简化后的地图缓存到 `build/`，之后会快很多。

## 数据与许可

地图数据来自 [Natural Earth](https://www.naturalearthdata.com/)（公有领域），字体为 [Noto CJK](https://github.com/notofonts/noto-cjk)（SIL Open Font License），均在运行时下载，不随仓库分发。

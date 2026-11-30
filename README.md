# 假如苏联没有解体 — 地图动画短视频生成器

用代码生成一条"假如……"系列风格的竖屏（1080×1920，30fps）架空历史地图动画短视频，主题为《假如苏联没有解体》。

画面：深色海洋地图、阵营配色领土渐变、闪烁国界、苏联金色外轮廓、动画箭头、地名弹出、顶部大标题与年份徽章、底部描边字幕。
声音：AI 男声解说（edge-tts，`zh-CN-YunjianNeural`）+ 原创合成的暗黑史诗风 BGM（D 小调弦乐断奏、铺底、太鼓、人声 pad），解说时自动压低 BGM，转场有低频轰鸣音效。

## 运行

需要 Python 3.10+ 和 ffmpeg，并能联网访问 edge-tts。

```bash
pip install -r requirements.txt
python3 -m src.render                      # 输出 build/jiaru_sulian_meiyou_jieti.mp4
python3 -m src.render --preview            # 每个镜头导出一张预览 PNG
python3 -m src.render --bgm 你的音乐.mp3     # 用指定音乐替换合成 BGM（自动循环、压低）
python3 -m src.render --no-tts             # 不生成解说（离线调画面）
```

## 修改剧本

所有镜头都在 `src/scenes.py`：每个镜头包含解说词 `text`、年份 `year`、镜头位置 `cam=(经度, 纬度, 可视经度跨度)`、
领土变化 `changes=[(镜头内时间比例, {ISO3: 阵营})]`、地名 `labels`、箭头 `arrows` 和闪烁高亮 `flash`。
镜头时长由解说长度自动决定。阵营颜色见 `FACTIONS`。

- `src/render.py` — 时间线、镜头运动与逐帧绘制，通过管道交给 ffmpeg 编码
- `src/audio.py` — 解说合成、BGM 合成与混音
- `data/countries.geojson` — Natural Earth 1:110m 国界（公有领域）

# alanwhy.github.io

[个人博客](https://alanwhy.github.io/) · 前端与 WebGIS 手记

文章与项目在本仓库维护。旧稿来自 [alanwhy/blog](https://github.com/alanwhy/blog/tree/f5e3fae3d275a7ac8ae3afda8469c07b4a23c752/doc)，旧仓库保留历史，后续修改不会自动同步。

## 写文章

1. 新建 `_notes/主题/标题.md`，首行用一级标题。文件路径决定永久链接，发布后改标题时保留原路径。图片放在 `img/`，正文用 `/img/文件名`。本仓库全部内容公开，请勿提交草稿、凭据和未经脱敏的私人记录。
2. 用 Python 3.10+ 运行以下命令，检查首页与文章后，一起提交 Markdown、首页和生成的文章页面。

```sh
python3 -m venv /tmp/alan-notes
/tmp/alan-notes/bin/python -m pip install markdown-it-py==3.0.0
/tmp/alan-notes/bin/python _tools/build.py
python3 -m http.server 8000
```

也可在 GitHub 编辑文章后等 Build notes 生成 `render-提交SHA` 分支，检查差异并合并到 main 发布。不要手改生成的 index.html 或 notes/*.html。首页按日期倒序排列。优先采用文章头部 date 或 published_at、文件名日期，缺少日期时使用原仓库首次提交时间（_tools/published.json）或新文章首次提交时间。首页排序、导航及项目链接在 _tools/build.py，样式和搜索在 notes.css 与 notes.js。

## [年终总结](https://alanwhy.github.io/#yearly)

每年在 `years/` 下新增一篇以年份命名的 Markdown，首行写一级标题。配图放在 `years/images/年份/`，图片下另起一段用斜体写图注。在 `years/index.json` 中添加当年的简介、原文链接、封面图、替代文本和照片下的短句（caption）。

运行上面的本地构建命令，连同 `years/` 和 `index.html` 一起提交。首页按年份倒序展示，文章页底部可切换年份。

## 项目

- [把日子，开成风景。](https://alanwhy.github.io/tesla-yearbook/) · 特斯拉 2026 年度回顾，独立仓库部署（[alanwhy/tesla-yearbook](https://github.com/alanwhy/tesla-yearbook)）。
- [木间 · 三维住宅设计](https://alanwhy.github.io/mujian/) · 独立仓库部署（[alanwhy/mujian](https://github.com/alanwhy/mujian)）。
- [复联5：多元宇宙地球对撞](https://alanwhy.github.io/avengers5-earth-collision/) · 独立仓库部署（[alanwhy/avengers5-earth-collision](https://github.com/alanwhy/avengers5-earth-collision)）。
- [3D 圣诞树](https://alanwhy.github.io/christmas-tree/) · 独立仓库部署（[alanwhy/christmas-tree](https://github.com/alanwhy/christmas-tree)）。
- [英语手账](./english-journal/) · 直接展示已公开的课程、练习进度与脱敏批改记录。
- [英语二写作复习册](https://alanwhy.github.io/english-writing/) · 独立仓库部署（[alanwhy/english-writing](https://github.com/alanwhy/english-writing)）。

新项目优先使用独立公开仓库并开启 GitHub Pages（自动挂载到 `https://alanwhy.github.io/<repo>/`），项目页通过 `../` 返回主页。

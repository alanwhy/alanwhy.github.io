# 木间 · 三维住宅设计

[在线浏览](https://alanwhy.github.io/mujian/) · [返回项目列表](https://alanwhy.github.io/#projects)

首页展示客厅效果图，可在底部切换 11 个室内视角和 1 张全屋轴测图。进入「全屋」可查看各房间、收纳分区及六处窗户的位置。切换到电竞房的三维视角，可以对比办公灯与蓝紫氛围灯。

模型用 Blender 制作，单位为米。Three.js 读取 GLB 的对象标签，在剖视和室内视角间切换。室内图使用 ImageGen 基于 Blender 视角进行写实化，窗外环境、灯具、柜门和布艺细节属于概念表达。数据来自平面截图和设计估算，净高暂用 2.70 米，具体尺寸、设备及管线以实测为准。

- `floor.jpg` 保存用户授权公开的原图，`home.blend` 和 `home.glb` 分别用于编辑和实时浏览。
- `index.html` 包含视角、图像路径和界面。用 HTTP 服务预览，浏览器需支持 WebGL 2。
- 在 `src` 下执行 `npm ci && node bundle.cjs` 重新打包浏览器脚本。
- `src/home.py` 是 Blender 5.3.1 场景生成脚本。命令行参数 `-- save` 导出文件到脚本上两级目录下的 outputs/木间二版。建议在独立工作目录运行。

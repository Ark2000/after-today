# 今天之后 · After Today

![封面](cover/cover.webp)

撕下今天这一页，过完 AI 剧变的一年。

[在线游玩](https://ark2000.github.io/after-today/) · [离线单文件版（24 MB，双击就能玩）](https://ark2000.github.io/after-today/offline.html)

## 玩法

- 每局从今天开始，也可以把日历往回翻到 2017 年。最长一年，中途可能随时离场。
- 选一张证件：护工、网约车司机、高三学生、工会组织者、实验室掌舵人，或者写下任何人。再选昭国或维兰，两个都是虚构的国家。
- 一局有十二件大事，穿插左滑右滑的短卡。大事的材料总比时间多，看一份花一格时间。
- 手机里的助手“顺手”读完全部材料只要一秒，随时愿意替你决定。你越依赖它，它越主动。
- 有些决定要亲手做：盖章、拉闸、撕纸、投票、敲门、顶住防火门。
- 十六种结局，另有几种中途离场。

![十二件大事的画面](media/overview.webp)

## 实现

一个网页，没有第三方运行库，没有图片素材。所有场景都是代码生成的几何体，用 WebGL2 实时绘制。

| 文件 | 内容 |
| --- | --- |
| `src/stage.js` | 3D 引擎：几何只画一遍进 G-buffer，再按每件事的画法上色。共 18 种：木刻、热成像、X 光、彩窗、漫画、黏土、蓝图、像素、油画、雕版等。每种画法单独编译，在后台预热 |
| `src/sets.js` `src/pop.js` | 35 件大事的实景；短卡和结局按道具清单搭出来的实景 |
| `src/open3d.js` `src/home.js` | 开场：撕日历、挑证件、选国家 |
| `src/acts3d.js` | 亲手做的动作，画法跟随当时那件事 |
| `src/scenes.js` `src/play.js` | 大事的文字、材料和交互 |
| `src/base.html` | 社会模拟、短卡、结局、界面骨架 |
| `src/music.js` `music/` | 配乐播放和 25 首曲子、10 个音效 |
| `src/art.js` | 浏览器没有 WebGL2 时用的平面插画 |

日历上的头条来自 [aihot.news](https://aihot.news/)，每天清晨自动抓取并重新发布。

## 构建

只需要 Python 3：

```sh
python src/build.py
```

生成 `index.html`（声音装在网页里，双击就能玩）和 `site/`（线上版，音乐按需下载）。推送到 `main` 会自动发布。

## 致谢

- 代码、场景和文字：k2kra 与 Claude
- 配乐：GPT 作曲，用 FluidR3 音色渲染，见 [music/LICENSES.md](music/LICENSES.md)
- 封面：GPT 图像生成

代码以 MIT 许可发布。

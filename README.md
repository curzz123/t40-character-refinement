# T40 游戏角色精修

把自己的角色交给 Codex 做局部精修，或直接用 Blender 生成同机位检查图。支持 GLB、glTF 和 Blender 场景。无需《封锁线》工程、UE、Tripo 账号或外部 Python 包。

[安装包](https://github.com/curzz123/t40-character-refinement/releases/download/v1.0.0/t40-character-refinement.zip) · [模型和概念图](https://github.com/curzz123/t40-character-refinement/releases/tag/v1.0.0) · [头身装配实例](references/nocturne.md) · [脚本参数](references/portable.md)

![原画、初版与精修版的正脸对照](assets/Face.png)

## 让 Codex 使用

把下面这一句发给 Codex。也可以手动安装，任选一种方式即可。

> 请从 https://github.com/curzz123/t40-character-refinement 安装仓库根目录的 Skill，目录名用 t40-character-refinement。安装后检查 SKILL.md 和 scripts/review.py 能否读取。

手动安装可下载上方安装包，将解压后的 `t40-character-refinement` 文件夹放进当前项目的 `.agents/skills/`，或运行以下命令。确保 `SKILL.md` 直接在该文件夹内。已有同名安装时先检查本地修改，避免覆盖。

```sh
git clone https://github.com/curzz123/t40-character-refinement.git .agents/skills/t40-character-refinement
```

在该项目里打开 Codex，输入 `$t40-character-refinement`。如果未显示，重启 Codex，检查是否多嵌套了一层目录。安装位置见 [Codex Skills 文档](https://developers.openai.com/codex/skills/)。

**第一次试用**，在安装了 Blender 的电脑上发给 Codex

> $t40-character-refinement 请找到 Blender，用自带的机器人示例跑一次彩色与灰模对照。打开生成的报告，告诉我哪个材质变了、调整影响了哪些部件。

**换成自己的角色**，把文件名换成你提供的模型和参考图

> $t40-character-refinement 参考 front.png 和 side.png 精修 hero.glb。先出同机位正侧面，保留发型、装备和身高。修下颌比例，皮肤只加轻微油润感。若皮肤和衣服共用材质，先做分区遮罩。另存可编辑副本，重开并给出前后对照和未验证项。

## 只用 Blender 试跑

以下命令在包含 `SKILL.md` 的目录执行。实测环境为 Windows 和 Blender 5.3，使用内置 Python 与 Cycles CPU。无需下载案例。请在独立后台进程运行，只打开来源可信的模型。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/review.py -- --demo --size 320 --samples 3 --gray --out demo-review
```

Windows 上找不到 `blender` 时可在 PowerShell 直接指定程序位置，根据实际安装版本调整路径。

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/review.py -- --demo --size 320 --samples 3 --gray --out demo-review
```

打开 `demo-review/index.html`。示例会生成机器人 GLB，将外壳粗糙度从 0.58 调到 0.25，另存并重开 `edited.blend`。报告包含两组四视图、灰模和 `report.json`。重复运行请换用新输出目录。

| A · 原始外壳 | B · 调低粗糙度 |
| --- | --- |
| ![调整前](assets/A.png) | ![调整后](assets/B.png) |

## 用自己的模型

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/review.py -- --input "hero.glb" --out hero-review
```

- 仅盘点资产可加 `--inspect-only`。比较两版可加 `--compare "hero-v2.blend"`。请先统一模型的世界坐标、尺度和姿势。
- 头部和身体分开时，[按实测锚点装配](references/nocturne.md)。脚本保留独立层级，方便继续修领口、接缝和姿势。
- 程序能直接完成模型检查、刚性装配、简单材质调整和对照渲染。脸型雕刻、复杂贴图分区、接缝修复、蒙皮与实机适配仍需结合具体资产操作。运行示例不会自动把任意角色变成案例成品。

## 案例与资料

[Nocturne 案例](references/nocturne.md) 提供输入分件、32 张设计参考、精修 GLB 和 Blender 母版。模型可单独下载。原 T40 医生的历史记录索引只供原项目使用，该工程、UE 源码和内部脚本未包含在公开包内。

[头脸与分层毛发](references/head.md) · [身体与服饰](references/wardrobe.md) · [肩颈与手部](references/hands.md) · [实机排查](references/runtime.md)

## 可选自检

使用系统 Python 3.9 或更高版本运行 `python tests/smoke.py --blender "Blender 可执行文件的完整路径"`。测试会在临时目录创建示例、重开副本、检查报告和误覆盖保护。通过时显示 `T40 smoke test passed`。日常使用 Blender 脚本无需另装 Python。

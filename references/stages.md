# 诊所医生的版本与证据

> 仅限持有原项目的用户。公开示例见 [Nocturne](nocturne.md)，通用命令见[独立工作流](portable.md)。

## 选择依据

医生在 `game59` 的美术基准是 `SourceArt/Characters/Player/ClinicDoctor/Doctor-T40/ClinicDoctor-T40-Thumbs.blend`。当前用户另有指定时优先按新要求。T40 没有把前期每个试验都选上，实际选项要在重开的文件中检查。不要根据最新修改时间、文件最大或截图最精细来选基准。

| 要核对的分区 | 项目根目录下的证据 |
| --- | --- |
| 四视图与装备 | `SourceArt/Characters/Player/Concept/ClinicDoctor/01-front.jpg`、`02-right.jpg`、`03-back.jpg`、`04-left.jpg`。两侧用鼻尖朝向确认，区分人物左右与画面左右。以同一组 T 姿、裸腿、蓝背心、深色百褶裙与短靴为准 |
| 最初设定 | `Reports/Characters/ClinicDoctor/Concept/Front-Original.png` 留作设定与双条袜口参考。A 姿适合看分指，不能拿它的肩高去约束 T 姿 |
| 新头及妆容 | 用户另交的 `woman face 3d model.glb` 替代早期短发头像。看 T10 接头、T16 的 `reference.png` 和 T19 的 `match.png`。头部输入 `Concept/Front-Tripo-Head.png` 与软光准备图用途不同 |
| 发型 | T19 回到新头原发，T20 补丝，T21 清理耳后垂束并精修。旧短发、T18 大改发型、提案背面不覆盖后续选择 |
| 着装与手 | T40 的 `FrontAfter.png`、`SideAfter.png` 看整体，`compare.html#Web` 看用户原标注部位，`hands.html` 看两种姿势与左右手 |
| 版本记录 | `Reports/Characters/ClinicDoctor/document-preflight.md`。T01–T40 各读对应小节或版内记录，后续运行时记录在 `Runtime/` |

## 按返修原因回查

下列版本相对于 `Reports/Characters/ClinicDoctor/Tripo-edccf6d7/`。同编号源资产在 `SourceArt/Characters/Player/ClinicDoctor/Doctor-Txx/`。实现脚本在 `Tools/Art/artlayer/ClinicDoctor/`，中间文件常在 `Saved/ItemReview/ClinicDoctorTxx/`。缓存可以缺失，先读脚本的输入、输出和覆盖行为。历史脚本会重写固定目录，做新一轮时先隔离输出。

| 版本 | 关键判断与可查证据 |
| --- | --- |
| T01–T04 | `Repair01/mesh-check.json` 核对分件。T02 补体、足部、鞋袜开关和连接环。T03 的宽度读数误用了不同高度，T04 穿回原裙重查。看 `T03/Review/cross.json` 与 `T04/fit-audit.json` |
| T05–T09 | 眉尾、眼睑厚片、耳前尖片分别处理。T06–07 复查角膜与眼眶深度，T08 无发六面，T09 重贴。适合查问题成因，面部结果已被新头替代 |
| T10–T15 | `T10/Refinement/index.html` 记录 Humanoit 验证与接续方案。T11–14 的分阶段源件在 `Doctor-T15/Stages/Doctor-T11.blend` 等。T15 的 `quality.json`、`masterContacts.json` 和轻量版回放覆盖范围不同 |
| T16–T19 | T16 妆容看 `match.png`、`T16-check.json`，T17 调眼部结构，T18 对照整体，T19 保留原发并比对双眼皮。查 `T19/comparison.json` |
| T20–T22 | T20 查眨眼与刘海，T21 看后颈转头和盘发，T22 在同机位检查袜带、鞋带、沿条和鞋底。看各版 `index.html` |
| T23–T26 | T23 布料与显示减面，T24 交互、惯性与袜口，T25 防护版试穿，T26 采用已选下身概念和三角版。站姿交互样件与角色实机分开记录 |
| T27–T30 | T27 比较体形提案，T28 将臀峰衔接到大腿，T29 独立改裙片，T30 修袜口以上的内侧过渡与 355° 视角。T27 从 `index.html` 进入，T30 查 `gap-mm.json` |
| T31–T35 | T31 织线，T32 蕾丝、蝶扣与肤质，T33 收回暖色，T34 上臂，T35 处理细痕、肩厚、后领和黑靴。看 `compare.html` 与版内说明 |
| T36–T40 | T36 垂臂暴露肩宽，T37 收肩和颈长对照，T38 掌指重塑，T39 甲床与细纹，T40 虎口修形。T38–40 用 `hands.html` 配合同机位渲染和 `check.json` |

## 只读使用

从 Skill 根目录执行 `python scripts/locate.py --project "工程目录" --stage T19`。默认 T40，可给父工作区、工程或工程内子目录。输出为路径及既有记录的结构检查，缺项返回非零。缺少旧版证据时先查现存源件和该版本真正负责的记录。当前任务不依赖的缺项无需阻塞。脚本不运行 Blender、不发起生成、不重建或写入项目。

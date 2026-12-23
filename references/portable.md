# 独立工作流和脚本参数

在含有 `SKILL.md` 的目录执行命令。若用户已在其他目录提供文件，保持当前工作目录，用脚本和资产的绝对路径。示例中的 `blender` 指实际 Blender 程序。可先运行 `blender --version`。Windows PowerShell 直接调用完整路径时前面加 `&`。脚本需要 Blender 内置的 `bpy` 和 Cycles，不要用系统 Python 启动。实测版本为 5.3。

## 盘点、对照和调整

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/review.py -- --input "hero.glb" --inspect-only --out inventory
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/review.py -- --input "hero.glb" --compare "hero-v2.glb" --gray --out comparison
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/review.py -- --input "demo-review/demo.glb" --material Shell --roughness 0.32 --out shell-test
```

最后一条使用 [自带示例](../README.md) 生成的文件。所有参数均放在单独的 `--` 后面。输出目录必须是新目录或空目录，装配则必须使用新的 `.blend` 文件名。失败时保留已生成的诊断文件，重试换用新目录。若日志包含异常或未输出 `T40 OK`，先查原因，不将中间文件当成成功结果。

| 参数 | 行为 |
| --- | --- |
| `--input FILE` 或 `--demo` | 两者选一。GLB、glTF 和 blend 接受检查。glTF 的贴图和 BIN 保持原相对位置。演示会在输出目录从零生成小模型，默认演示外壳粗糙度调整 |
| `--out DIR` | 报告、图片及可选副本的目录。报告以本地相对链接引用图片，分享时保留整个目录 |
| `--inspect-only` | 只盘点网格、UV、材质、形态键、贴图尺寸与骨架，写入 `report.json` 和 `index.html`，不渲染 |
| `--compare FILE` | A 与 B 使用同一世界坐标系，两者包围盒并集决定正交相机。缩放、原点、当前帧和姿势不会自动对齐 |
| `--front 90` | 0 从负 Y 看向模型，90 从正 X 看。每次再旋转 90° 拍摄其余三面。side 指相机方位，不能直接等同角色左侧 |
| `--gray` | 额外渲染四张统一灰模。透明发片也可能变实心，仍需结合彩色图判断 |
| `--size 640 --samples 6` | 方图分辨率 128–4096，采样数 1–512。只想试跑可用 256 与 2。默认使用 CPU |
| `--material NAME --roughness 0.3` | 仅处理单个 GLB，0 到 1。先核实材质名称和受影响对象。限直接连接到材质输出、粗糙度未接线的 Principled BSDF。写入 `edited.blend` 副本，重新打开核对数值，输出 A/B 图。不能与对比或只盘点同时使用 |

## 读结果

`report.json` 记录每个网格的基础三角面数、材质槽、UV 层和形态键，另列骨架、贴图与世界包围盒。尺寸为 Blender 世界坐标，参考 `unit_scale` 解释。基础网格三角面数不含细分等修改器产生的新面。包围盒取当前视图层可渲染网格对象的求值边界，可能包括地台、道具等网格，未覆盖所有实例、曲线或复杂场景。需要时用角色单独导出的副本。

比较 A、B 时先核对 `file`、`frame`、`dimensions`、姿势和相机。若只改材质，先确认两张灰模的轮廓、构图与模型数据，再判断高光。只改某个部件时按目标材质名逐项查找 `meshes[].materials`，查看 `edit.affected_objects`。只有工具亲自执行的材质调整才记录 `edit` 字段。对两个已有文件运行 `--compare` 时不会推断材质修改历史。同一材质可能覆盖多个对象，甚至同一张图集中同时有皮肤、衣物和金属。此时另做遮罩，跳过整材质修改。

没有 Blender 时仍可用用户提供的渲染图和参考图分析外观。不要声称运行了模型检查。头身分开时看[装配和实际案例](nocturne.md)。历史脚本 `locate.py` 仅查询原工程记录，无需为一般项目安装 UE 或寻找旧目录。

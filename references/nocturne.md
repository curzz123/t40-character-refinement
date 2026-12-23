# Nocturne · 黑金兔耳向导

## 选择需要的文件

[打开 v1.0.0 下载页](https://github.com/curzz123/t40-character-refinement/releases/tag/v1.0.0)。想看效果可只取 GLB。要从头练习装配，只需两个 Tripo 分件。安装 Skill 和运行机器人示例都无需下载这些文件。

| 文件 | 内容 |
| --- | --- |
| [Tripo-head.glb](https://github.com/curzz123/t40-character-refinement/releases/download/v1.0.0/Tripo-head.glb) | 原始头部，含短发、耳机和机械耳 |
| [Tripo-body.glb](https://github.com/curzz123/t40-character-refinement/releases/download/v1.0.0/Tripo-body.glb) | 原始身体、战甲和手套 |
| [Nocturne-concepts.zip](https://github.com/curzz123/t40-character-refinement/releases/download/v1.0.0/Nocturne-concepts.zip) | 7 张设计图、5 张四视图合图、20 张分视图、2 张对照图和说明 |
| [Nocturne-v2.glb](https://github.com/curzz123/t40-character-refinement/releases/download/v1.0.0/Nocturne-v2.glb) | 871,376 个三角面，包含收臂形态键，可在 GLB 查看器中预览 |
| [Nocturne-v2.blend](https://github.com/curzz123/t40-character-refinement/releases/download/v1.0.0/Nocturne-v2.blend) | Blender 5.3 母版，含六张贴图、独立虹膜、发丝、灯光与展示台 |

## 从两个原件开始

将两个 Tripo 文件放在同一目录。下面用相对路径举例，在仓库根目录运行。用随附的原件时，参数可以原样使用。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/assemble.py -- --body Tripo-body.glb --head Tripo-head.glb --body-anchor 0.00012 0.0268 0.9926 --head-anchor 0 -0.05 0.1 --head-scale 0.266 --out assembled.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/review.py -- --input assembled.blend --size 480 --gray --out assembly-review
```

打开 `assembly-review/index.html`，先看耳朵是否朝上、两眼是否平视，再核对正面头肩比和侧面下巴到立领的距离。打开 `assembled.blend` 可调整 `T40 Neck pivot`。两个原件合计接近一千万三角面，内存有限时先用机器人试跑。

这一步只复现原件的相对装配。精修版还调整了整体尺度、颈部、面部、虹膜、手套与材质，增加了配件和收臂形态键。原件与成品不能直接当作等尺度对照。具体精修结果请看母版，公开脚本仅覆盖上表案例中的部分处理。

### 换成自己的头和身体

1. 分别把两个原件导入 Blender 空场景，在相同单位与轴向下测量。使用各自导入后的世界坐标，Z 轴向上。原始 glTF 中的 Y 轴通常对应导入后的高度，不能把原始数组直接填进命令。
2. 在身体立领内侧中心、头部颈根中心选取两个对应点。可在编辑模式选一圈点，使用 Shift+S 将游标移至选中项，从侧栏读取 3D 游标的世界坐标。依次填入 `--body-anchor` 和 `--head-anchor`。
3. 用目标头宽除以当前头宽得到 `--head-scale`，排除耳机、长发和饰品。需要转向时用 `--yaw` 绕 Blender 的 Z 轴旋转，单位为度。脚本先减去头部锚点，再缩放、旋转并移至身体锚点。
4. 脚本保存后会重开并核对锚点误差。锚点一致不能证明颈缝闭合、发丝避开肩部或骨骼能驱动头部。检查侧后面，必要时在副本上另做几何修复。

## 从母版观察精修

- 参考图用「黑金-头部四视图」和「黑金心形胸甲四视图」。长发、短发和不同胸甲的探索稿分别查看。
- 选择 `02 • Head`，调节形态键 `V2 | Portrait alignment`，观察鼻唇、下巴与眼位。形态键回退几何，贴图仍按精修版标定。整体转头使用 `Head pivot`。
- 选择 `01 • Suit`，把 `Pose | rest arms` 从 0 调到 1。观察站姿下手腕、手套和大腿的间隙。
- 油膜在身体材质的 `Skin | oil strength` 节点，第二个输入默认 0.237。降为 0 后底层皮肤仍保留粗糙度和微法线。这个模型皮肤与衣服共用图集，禁止整件调低粗糙度。用 F12 看原棚灯效果，通用检查脚本会另设棚灯。
- GLB 使用基础 PBR 材质，不含 Blender 独立油膜和次表面散射节点。近看可能有减面痕迹。母版和 GLB 都是静态外观示例，未做骨架、可转动眼球、口型或 UE 接入。正脸仍有眼睑与刘海分束差异。

![身体皮肤的同灯光对照](../assets/Skin.png)

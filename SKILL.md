---
name: 3d-workflow
description: Universal end-to-end physical product development and manufacturing workflow covering ideation, real-world subject & benchmark reference research, geometry-based 3D modeling tool routing (Rhino/.3dm NURBS, parametric B-Rep CAD, Blender mesh/sculpt, SketchUp/AutoCAD, or Python geometry pipelines), manufacturing process selection (desktop 3D printing, industrial 3D printing, CNC machining, sheet metal, 2D laser/CNC flat-cutting), modeling, key-parameter testing, full inspection, pilot production, final release, and per-project decision/freeze records. Use whenever starting, planning, switching modeling tools, iterating, inspecting, manufacturing, or reviewing any physical hardware/3D product project, or when the user invokes 3D-workflow or end-of-day workflow review.
---

# 3D-workflow

面向所有实体生产项目的通用研发与制造工作流（不绑定单一产品品类，也不绑定单一加工平台）。

> **交互铁律：用户只动嘴，AI 全自动落盘。** 用户只需用自然语言聊想法、拍板方案、报卡尺/试打手感、下令合流或喊收工；凡新项目开局建档、回写 `params.json` 与账本、调 `freeze_guard.py` 锁哈希与验零变动、写 `_changes/` 清单、Git 提交与远端同步，**100% 由 Agent 自动调用文件与终端工具完成**——严禁甩出 `cp` / `python` / `git` 命令让用户手工敲，也无需为常规建档琐事反复打断追问。

---

## 定位与分层约定

| 层级 | 载体 | 职责 | 谁来维护 |
|---|---|---|---|
| **通用工作流层** | `3D-workflow`（本技能） | 适用于所有实体项目的**工作模式、阶段门控与防返工纪律**；绝不写死任何单个项目的具体尺寸、字体或零件参数 | 每日收工复盘时与用户共同打磨 |
| **单项目记录层** | 各项目仓库内的 `PROJECT_RECORD.md`（复杂项目配套 `params.json` / `calibration_history.json` / `freeze_manifest.json`） | 记录**本项目**哪些已确定、哪些已定稿冻结、哪些待实测、哪些暂存待改 | 随项目推进实时更新 |
| **品类专项层（自动托管）** | 细分领域专项 Skill（如地图类 `3d-puzzle-map-workflow`） | 存放特定品类的独有工艺细节（如 DEM、阴刻等），避免污染主工作流 | Agent 在收工复盘时自动抽象维护并在汇报中一句带过，用户无需费神调教 |

---

## 六条通用核心原则

1. **先分析项目与参考、再定技术路线、最后动手**：立项先查现实中是否存在该对象并收齐完整一手参考资料；若为全新原创则先检索同类商业/开源标杆项目拆解借鉴；吃透项目形体与构造后，再匹配建模软件路线（Rhino `.3dm` / 参数化 CAD / Blender / 代码管线）与制造工艺（桌面 3DP / 工业 3DP / CNC / 钣金 / 平面切割），严禁凭印象脑补或跳过路线分析直接动手建模。
2. **单一真源 + 独立项目记录**：具体尺寸、公差、BOM 与定稿状态全部留在项目自身记录与真源文件中，禁止硬编码进代码/图纸，也绝不污染本技能。
3. **物理与外设前置 + 先图后模**：涉及过盈/强度/倾角或外设五金接口时，先做物理计算与约束校核，先输出 2D 叠图或方案对比图经用户拍板，再动 3D 建模。
4. **先测关键参数，后打整件/发工厂**：高风险配合与工艺参数先用极简省料小样（或本地桌面 3D 打印 1:1 验证件）锁定，再全量打印或外发工厂下单。
5. **防退化、防串扰**：已定稿项资产哈希冻结；待实测项严格隔离；出现副作用时做正向参数补偿、禁止开倒车式回退；**默认「设计」并行探索/出图/打小样并落 `_changes/` 待执行清单，单一「执行」窗口统一合流改正式产物**；**对外批处理接单，对内拆单白名单原子施工 + 3D Diff + 45° 局部近景图自检 + 小步 `git commit`**。
6. **总装视觉 + 实物闭环**：水密 / 0 干涉仅是最低门槛；必须同步输出合并总装检查模型供视口（如 Rhino）全局巡检，再结合真切片 / 工艺 DFM 审查与试制实装完成闭环。

---

## 七阶段门控工作流

```text
Task Progress:
- [ ] Stage 0: 项目本体分析与参考资料深挖（现实原型考证 / 同类标杆检索）
- [ ] Stage 1: 技术路线选型、外设实测与方案确认（选建模工具 + 选制造工艺 + 先图后模）
- [ ] Stage 2: 关键参数测试（小样标定 Gate）
- [ ] Stage 3: 参数化建模与迭代修改
- [ ] Stage 4: 全方位检查（几何 / 总装视觉 / 工艺 DFM）
- [ ] Stage 5: 试生产与补丁收敛
- [ ] Stage 6: 定稿归档与交付
```

### Stage 0：项目本体分析与参考资料深挖（现实原型考证 / 同类标杆检索）

- **AI 自动无感开局**：检测到项目根目录尚无 `PROJECT_RECORD.md` / `AGENTS.md` 时，Agent **立即自动运行** [freeze_guard.py](scripts/freeze_guard.py) 的 `bootstrap`（或直接按 [resources/](resources/) 模板落盘；极简小单件加 `--lite`），自动生成填好项目名与当天日期的 `PROJECT_RECORD.md`、`AGENTS.md`、`params.json`、`calibration_history.json`、`freeze_manifest.json`、`References/` 与 `_changes/` 目录，全程零人工配置。
- 明确产品目标、使用场景、成品尺寸范围、外观/质感要求、预算与预计产量。
- **现实原型考证 vs 同类标杆检索（强制前置，严禁脑补）**：
  - **若现实中已存在该项目/原型**（如真实建筑、经典器物、地理对象、既有设备配件）：主动检索并归集**完整参考资料**至 `References/`（权威平立剖图纸/测绘数据、多视角与内部实景照片、真实总体与局部基准尺寸、材质与构造交接逻辑），明确证据分级（一手图纸/官方数据 / 实测 / 照片推定 / 他人转绘）并标出资料缺失或冲突处。
  - **若现实中不存在同款（全新原创项目）**：主动检索**类似或可参考的成熟项目**（商业标杆产品、Printables / MakerWorld / GrabCAD / GitHub 开源项目、相似机械机构或分件连接方案），拆解并提炼其比例尺度、拆件藏五金手法与已知避坑点。
- **Exit Gate**：项目需求澄清完毕，现实原型完整参考资料（或原创项目的同类参考拆解）已归集写入 `PROJECT_RECORD.md`，未完成参考调研前不盲定工具、不动手建模。

### Stage 1：技术路线选型、外设实测与方案确认（先图后模）

- **建模软件路线 + 制造工艺双选型**：基于 Stage 0 查明的真实三维形体特征与构造难度，匹配最顺手的建模软件与源头架构（参考 [modeling_routes_by_form.md](references/modeling_routes_by_form.md)；中途切换建模工具时封存旧工程作只读参考，严禁用旧脚本覆盖新主模），并共同选定主/辅生产工艺与目标平台（参考 [process_factory_3dp_cnc_sheetmetal.md](references/process_factory_3dp_cnc_sheetmetal.md)）。
- **零件角色四分法与比例/壁厚预校核**：明确归类自制制造件、平面切割件、外购标准件（`buy`，入 BOM 且计干涉）、外部参照环境（`reference`，仅视觉展示与显式间隙校核）；缩比复刻项目用双独立尺寸交叉校核比例（`1:N`）并提前换算缩比后的最薄特征壁厚。
- **外购件来料实测（Incoming COTS Measurement）**：关键配合外购件（`buy`，如磁铁、紧固件、轴承、PCB、板材）严禁盲信电商或规格书“标称值”，须用卡尺实测真实尺寸包络（薄小件采用**多枚叠测取均值**），在 `params.json` 中同时记录标称值与实测值，盲孔深/沉槽/卡槽一律按**实测值 + 余量**设计。
- 进行第一性原理校核（重心/防倾覆、受力、散热、线束/FPC 走线通道与防夹线、公差基准面统一、装配可达性），输出 2D 布局图、分件方案图或关键剖面叠图供用户拍板确认。
- **Exit Gate**：建模软件路线、制造工艺、外设约束与 2D/分件方案图全部经用户拍板确认并写入 `PROJECT_RECORD.md`（拍板前严禁直接动 3D 建模）。

### Stage 2：关键参数测试（小样标定 Gate）

- 动手前先查项目历史账本与已定稿结论，基于最近实测基线设计增量档位；改过盈/压溃结构前先做理论挤压体积等物理预校核。
- 按实际目标工艺与材料设计极简省料测试件（详见 [process_fdm_desktop.md](references/process_fdm_desktop.md) 或外发首件测试）。
- 实测结论写回 `PROJECT_RECORD.md` 与实验账本；合格项及时标记冻结。
- **Exit Gate**：高风险配合与工艺参数经实物确认锁定；待测期间无关改动严禁触碰待测参数。

### Stage 3：参数化建模与迭代修改

- **按建模路线采用非破坏源头架构**（详见 [modeling_routes_by_form.md](references/modeling_routes_by_form.md)）：**单主模型增量路线**（如 Rhino 唯一 `.3dm` / 原生 CAD）将参考层、控制线层、独立构件层与工艺派生层严格分离，按稳定对象 ID 局部改构件（先在 `Temp/` 试算回读并轮换 `Archive/` 回退副本，防覆盖未保存窗口；造型迭代期仅将旧切片/CAM 标为 `STALE` 暂不重跑）；**代码参数化路线**保留干净底胚与配合特征分离，支持 `--only` 白名单局部重算。
- **零件角色显式分层**：建模时区分制造件、平面切割件（保持恒定轮廓便于 1:1 展开）、外购件（`buy`）与参照物（`reference`）。
- **参数边界压测（Limits Gate）**：核心可调参数（壁厚、配合间隙、孔径等）在改动后或发版前测试 min/max 极值组合，提前捕获倒角/薄壁/布尔失效。
- 当用户一次提出多个修改意见时，遵循**对外批处理、对内原子化**：拆单声明文件/区域白名单 → 逐项局部重算（`--only`）→ 用内置 [freeze_guard.py](scripts/freeze_guard.py) 执行 `verify` 校验冻结锁并跑 3D Diff → 渲染 45° 改前/改后近景对比图自检 → 独立小步 `git commit`。
- **「设计 / 执行」双角色严格二分**：
  - **「设计」角色（默认，包揽除改正式主线外的全部工作，可多开并行）**：负责 Stage 0 参考考证（写 `References/`）、Stage 1 路线分析与 2D 方案图、Stage 2 独立目录测试小样、Stage 3 在 `Temp/` 候选副本做造型/参数试算，拍板后把方案与 `params_delta` 写入 `_changes/*.md`（唯一例外是空白新项目首次 `bootstrap` 建档）；**正式主线产物（唯一正式主模型 `.3dm`/`.FCStd`/`.blend`、主 `params.json`、主产脚本、正式成品与工程图）对「设计」角色 100% 只读**。
  - **「执行」角色（单一合流窗口，仅在用户口头下令合流/正式改模时激活）**：**专门负责一切正式主线产物的修改、守门与下游交付**——扫 `_changes/` 做跨单耦合审计 → 按拓扑序逐单改正式主模/主参数/主脚本 → 跑 `freeze_guard.py verify` + 3D Diff / 光顺与 `Isolate` + 45° 近景图 + 独立 `git commit`（归档 `_changes/merged/`）→ 统一刷新总装模型、切片/CAM、工程图/BOM、`PROJECT_RECORD.md` / 实验账本，并在定稿时 `lock` 锁入 `freeze_manifest.json`（详见 [project_record_protocol.md](references/project_record_protocol.md)）。
- **Exit Gate**：所有白名单修改原子提交完毕，非目标区域 0 意外位移，核心参数边界压测无建模崩溃。

### Stage 4：全方位检查（几何 / 总装视觉 / 工艺 DFM）

- **几何、间隙断言与拆装路径底线**：水密、单位正确（mm）、贴合/配合面清晰、无破面重面、无残余幽灵特征（删掉的功能连同负形凹坑/凸台一并清理）。关键配合面标明显式间隙上下限断言；活动件或紧凑装配须沿运动行程与装入/拆出路径（含螺丝刀/手/工具可达性）采样核查干涉；对导出的 STEP / STL / 3MF / DXF 执行**回读复核（Verify Gate）**，确认闭合性、单位与体积/包围盒与设计源一致，防止导出器静默损坏。自由曲面与建筑拆件须加做曲面光顺性采样/反射线检查（排查夹窄、鼓包、反弯）及逐件 `Isolate` 构件归属检查；下游验证按「实体闭合 → 网格转化 → 切片/CAM 仿真 → 实物试制」四层分开如实报告。
- **总装与视口视觉巡检**：单主模型路线（如 Rhino）直接在可见窗口打开/复用最新主模并停在合适命名视角供单选审阅；脚本生成路线同步输出合并总装检查模型（STL/STEP）辅以截面与 45° 近景特写。
- **按工艺加载专项检查清单**：
  - 桌面 3D 打印 → [references/process_fdm_desktop.md](references/process_fdm_desktop.md)
  - 工厂外发（工业 3D 打印 / CNC / 钣金） → [references/process_factory_3dp_cnc_sheetmetal.md](references/process_factory_3dp_cnc_sheetmetal.md)
- **Exit Gate**：全部自动化检查与工艺清单 PASS，无阻塞性 DFM 风险。

### Stage 5：试生产与补丁收敛

- 桌面打印：先打最复杂/最紧凑的代表件与接口样件，实装无误再批量打印；局部微偏差优先写独立补丁件，不破坏已归档基线。
- 工厂外发：优先本地桌面 3D 打印 1:1 装配验证件确认孔位/干涉/手感后再发首件打样；**首件到货先用卡尺复核关键裸件尺寸对照图纸公差带，再做试装配**——明确区分「厂家加工超差（走售后重做，严禁乱改 CAD 迁就偶然错件）」与「设计公差偏置（回写账本与 `params.json` 正向迭代）」。
- **Exit Gate**：全套实装咬合顺畅、外观与功能达标。

### Stage 6：定稿归档与交付

- 使用 [freeze_guard.py](scripts/freeze_guard.py) `lock` 将全部已验收成品文件（STL / STEP / DXF / 3MF / 工程图）写入 `freeze_manifest.json` 锁定 SHA-256（及二进制 STL 体积/包围盒）。
- 从单一参数真源 `params.json` 与实测/切片报表统一导出最终工程图、BOM、组装说明及外发加工包，避免文字与模型数字打架；推荐按版本号目录（如 `v001/`）沉淀自包含交付包（含生产文件、BOM、装配/加工说明、校验报表 `report.json` 及可离线巡检的总装模型/页面），确保脱离建模环境也能完整复核与复产。
- 在 `PROJECT_RECORD.md` 中将项目状态更新为正式定稿并登记交付版本表。
- **Exit Gate**：生产文件、图纸、BOM 与 `PROJECT_RECORD.md` 数值 100% 一致。

---

## 自然语言意图路由（用户动嘴 → AI 自动做什么）

| 用户自然语言表达 | AI 后台自动完成的动作 |
|---|---|
| *“我想做个 XXX / 开个新项目…”* | 自动运行 `bootstrap` 建齐项目档案与 `References/`，**先检索现实中是否有该原型并收齐参考资料（无同款则找同类可参考项目），完成项目分析后再给出建模软件 + 制造工艺技术路线建议** |
| *直接提想法 / 报实测数据（如“磁铁实厚 1.68，中档略松”）* | 保持默认「设计」角色（不碰正式主线）：在 `Temp/` 或独立小样目录试算、出对比图/复测小样，拍板后将实测结论与 `params_delta` 写入 `_changes/*.md` 待合流 |
| *“正式改模吧 / 合入主线 / 按执行走”* | 切换「执行」角色，扫 `_changes/` 跑耦合审计，逐单改模 + `verify` + 3D Diff + 45° 近景图 + `git commit` + 输出总装检查模型 |
| *“这几个没问题，锁死 / 定稿”* | 自动执行 `freeze_guard.py lock` 锁入 `freeze_manifest.json` 并更新 `PROJECT_RECORD.md` |
| *“收工复盘（并同步工作流）”* | 自动把项目结论归档回项目，提炼跨项目规律更新本技能，并在技能仓库自动 `git commit & push` |

---

## 按需加载路由表

| 需要做什么 | 读取文件 |
|---|---|
| 按三维形体选建模软件路线（Rhino / CAD / Blender / 代码管线）或切换建模工具 | [references/modeling_routes_by_form.md](references/modeling_routes_by_form.md) |
| 维护项目记录、冻结锁、实验账本、批量拆单与跨会话合流 | [references/project_record_protocol.md](references/project_record_protocol.md) |
| 使用桌面 FDM 3D 打印（公差、切片、小样、G-code 核验） | [references/process_fdm_desktop.md](references/process_fdm_desktop.md) |
| 工艺选型或外发加工（工业 3D 打印 / CNC / 钣金） | [references/process_factory_3dp_cnc_sheetmetal.md](references/process_factory_3dp_cnc_sheetmetal.md) |
| 初始化新项目记录文档 | [resources/PROJECT_RECORD.template.md](resources/PROJECT_RECORD.template.md) |
| 为新项目挂载项目级常驻守门规则（AGENTS.md） | [resources/PROJECT_AGENTS.template.md](resources/PROJECT_AGENTS.template.md) |
| 初始化参数真源、实验账本与固化清单 JSON | [resources/params.template.json](resources/params.template.json) / [resources/calibration_history.template.json](resources/calibration_history.template.json) / [resources/freeze_manifest.template.json](resources/freeze_manifest.template.json) |
| AI 自动执行新项目一键开局（bootstrap）、SHA-256 锁定（lock）与防篡改校验（verify） | [scripts/freeze_guard.py](scripts/freeze_guard.py) |
| 并行「设计」会话生成待执行清单 | [resources/CHANGE_REQUEST.template.md](resources/CHANGE_REQUEST.template.md) |

---

## 每日收工复盘与 Skill 自进化协议

用户收工触发（如“收工复盘并优化工作流”）时按四步执行：

1. **汇总当日进展**：结合对话上下文、仓库改动与 `PROJECT_RECORD.md`，梳理当天完成的里程碑、已冻结项、待实测项与遗留风险。
2. **项目信息落回项目**：具体参数、实测结论、明日待办只写进对应项目的 `PROJECT_RECORD.md` / 账本，不写进本技能。
3. **精炼进化通用 Skill**：仅将**可跨项目复用**的工作模式洞察合并/压缩进 `3D-workflow`（无新洞察则只总结进展、不硬改）；若某细分品类产生专属工艺规律，由 Agent 自动同步至对应品类专项 Skill 并在汇报中一句带过。
4. **交付清晰 Diff 摘要**：明确列出改动的文件、条文变化以及对应的当日事件，便于用户次日快速验收拍板。若本技能目录已关联 Git 远端仓库，经用户确认后同步 commit & push，便于跨设备与其他项目拉取最新工作流。

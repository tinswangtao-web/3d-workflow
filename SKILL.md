---
name: 3d-workflow
description: Universal end-to-end physical product development and manufacturing workflow covering ideation, real-world subject & benchmark reference research, geometry-based 3D modeling tool routing (Rhino/.3dm NURBS, parametric B-Rep CAD, Blender mesh/sculpt, SketchUp/AutoCAD, or Python geometry pipelines), manufacturing process selection (desktop 3D printing, industrial 3D printing, CNC machining, sheet metal, 2D laser/CNC flat-cutting), modeling, key-parameter testing, full inspection, pilot production, final release, and per-project decision/freeze records. Use whenever starting, planning, switching modeling tools, iterating, inspecting, manufacturing, or reviewing any physical hardware/3D product project, or when the user invokes 3D-workflow or end-of-day workflow review.
---

# 3D-workflow

面向所有实体生产项目的通用研发与制造工作流（不绑定单一产品品类，也不绑定单一加工平台）。

> **交互原则** 用户用自然语言说明想法、拍板设计、反馈实测。Agent 按授权完成建档、试算、核验和维护。明确区分方案确认、正式写回、生产放行和远端同步。已有授权无需反复询问。

---

## 定位与分层约定

| 层级 | 载体 | 职责 | 谁来维护 |
|---|---|---|---|
| **通用工作流层** | `3D-workflow`（本技能） | 适用于所有实体项目的**工作模式、阶段门控与防返工纪律**；绝不写死任何单个项目的具体尺寸、字体或零件参数 | 每日收工复盘时与用户共同打磨 |
| **单项目记录层** | 现有 README / 项目记录，或新建 `PROJECT_RECORD.md` | 记录真源位置、确认范围、待测项及交付状态 | 随项目推进维护一处 |
| **品类专项层（自动托管）** | 细分领域专项 Skill（如地图类 `3d-puzzle-map-workflow`） | 存放特定品类的独有工艺细节（如 DEM、阴刻等），避免污染主工作流 | Agent 在收工复盘时自动抽象维护并在汇报中一句带过，用户无需费神调教 |

---

## 六条通用核心原则

1. **先调研并评审立项价值、再构思及定技术路线、最后动手**：立项先查现实中是否存在该对象并查找一手资料、记录证据缺口；若为全新原创则先检索同类商业/开源标杆项目拆解借鉴；先与用户讨论最接近方案的重复度、可借鉴点和未满足需求，明确是否值得继续；用户确认立项且吃透形体与构造后，再匹配建模软件路线（Rhino `.3dm` / 参数化 CAD / Blender / 代码管线）与制造工艺（桌面 3DP / 工业 3DP / CNC / 钣金 / 平面切割），严禁凭印象脑补或跳过路线分析直接动手建模。
2. **单一真源 + 独立项目记录**：具体尺寸、公差、BOM 与定稿状态全部留在项目自身记录与真源文件中，禁止硬编码进代码/图纸，也绝不污染本技能。
3. **物理与外设前置 + 先图后模**：涉及过盈/强度/倾角或外设五金接口时，先做物理计算与约束校核，先输出 2D 叠图或方案对比图经用户拍板，再动 3D 建模。
4. **先测关键参数，后打整件/发工厂**：高风险配合与工艺参数先用极简省料小样（或本地桌面 3D 打印 1:1 验证件）锁定，再全量打印或外发工厂下单。
5. **防止误改**：默认设计，正式写回由单一执行会话完成。先声明文件、对象、特征及依赖，再按范围验证。保护确认的轮廓与接口，冻结已验收的交付文件。
6. **总装与实物验证**：在原生主模或合并检查模型中巡检，按风险选择剖面、叠图、近景和装配检查。生产前完成对应的工艺验证。

---

## 七阶段门控工作流

七阶段按依赖推进。Stage 2 的工艺试验可与 Stage 3 的独立造型并行，Stage 4 分开记录设计验收与生产放行。未测项阻断依赖它的定稿和生产。已有项目从当前状态续接，路线变更或新增模块只补相关前置步骤。

```text
Task Progress:
- [ ] Stage 0: 原型/同类案例调研、对比与立项价值评审（用户拍板）
- [ ] Stage 1: 技术路线选型、外设实测与方案确认（选建模工具 + 选制造工艺 + 先图后模）
- [ ] Stage 2: 关键参数测试（小样标定 Gate）
- [ ] Stage 3: 参数化建模与迭代修改
- [ ] Stage 4: 全方位检查（几何 / 总装视觉 / 工艺 DFM）
- [ ] Stage 5: 试生产与补丁收敛
- [ ] Stage 6: 定稿归档与交付
```

### Stage 0：项目本体分析、案例调研与立项价值评审

- **开局识别**：先读项目约定、README、当前模型和已有参数。空白项目按 [建档协议](references/project_record_protocol.md) 运行 `bootstrap`，小单件可用 `--lite`。已有项目复用原记录，缺项按需补，避免重复建档。下文的 `PROJECT_RECORD.md` 包括项目已有的等价记录。
- 收集用户已有的产品目标、使用场景、尺寸范围、外观/质感、预算与预计产量等约束。未指定的尺寸、结构或工艺留待立项通过后讨论，不抢先要求用户定尺寸。
- **现实原型考证 vs 同类标杆检索（强制前置，严禁脑补）**：
  - **若现实中已存在该项目/原型**（如真实建筑、经典器物、地理对象、既有设备配件）：主动检索并归集**相关参考资料**至 `References/`（权威平立剖图纸/测绘数据、多视角与内部实景照片、真实总体与局部基准尺寸、材质与构造交接逻辑），明确证据分级（一手图纸/官方数据 / 实测 / 照片推定 / 他人转绘）并标出资料缺失或冲突处。
  - **若现实中不存在同款（全新原创项目）**：主动检索**类似或可参考的成熟项目**（商业标杆产品、Printables / MakerWorld / GrabCAD / GitHub 开源项目、相似机械机构或分件连接方案），拆解并提炼其比例尺度、拆件藏五金手法与已知避坑点。
- **同类案例评审（先讨论、后构思）**：以用户原始意图为比较基准，主动从已上市/已实现产品、可复用开源模型与相关公开技术方案中寻找最相似的案例，而不仅是相邻品类；按需采用中英文等多语种关键字。对最相关案例逐一核实原始出处、实物/可下载模型/概念或专利的证据状态、使用方式、结构/功能、可参照之处、与用户想法的实质差异及不可照搬项。未确认上市或实测的，不当成商品或成熟方案；未检索到完全相同案例，不等于已证明原创或专利无风险。
- **立项判断（必须交用户讨论/拍板）**：先交付同类案例对照与判断（能否直接购买/下载复用；是否高度重复；是否仍有未满足的价值或独特理由），再与用户讨论是否继续、改方向或停止。如果高度类似且现成方案已满足目标，优先建议使用现有方案，不默认继续自研。现实原型复刻则评审原型证据与预期成品的区别及必要性。记录参考结论、检索边界、证据缺口及用户最终决定；阶段状态为 `PENDING_DECISION` 时不得推进 Stage 1。
- **Exit Gate**：案例对照和立项理由已讨论，用户明确确认当前目标值得继续；保留原型证据、独立尺寸、缺口和冲突。若未获立项确认或决定停止，停留 Stage 0（改方向先重新评审）。不得提前定本项目尺寸、结构、软件或工艺路线、设计图或模型；允许记录用户已有约束及用于判断可参照性的客观案例参数。冲突部位保持既有定位，另作可逆对比，注明复核方法。

### Stage 1：技术路线选型、外设实测与方案确认（先图后模）

- **建模软件路线 + 制造工艺双选型**：基于 Stage 0 查明的真实三维形体特征与构造难度，匹配最顺手的建模软件与源头架构（如 Rhino / 参数化 CAD / Blender / 代码管线 / SDF 隐式场，参考 [modeling_routes_by_form.md](references/modeling_routes_by_form.md)；中途切换建模工具时封存旧工程作只读参考，严禁用旧脚本覆盖新主模），并共同选定主/辅生产工艺与目标平台（参考 [process_factory_3dp_cnc_sheetmetal.md](references/process_factory_3dp_cnc_sheetmetal.md)）。**已定工艺须前置作为设计输入（先读工艺约束再建模），未指定工艺时不擅自硬加拔模角、清角或刀径避让**。
- **零件角色四分法与比例/壁厚预校核**：明确归类自制制造件、平面切割件、外购标准件（`buy`，入 BOM 且计干涉）、外部参照环境（`reference`，仅视觉展示与显式间隙校核）；缩比复刻项目用双独立尺寸交叉校核比例（`1:N`）并提前换算缩比后的最薄特征壁厚。
- **外购件来料实测（Incoming COTS Measurement）**：关键配合外购件（`buy`，如磁铁、紧固件、轴承、PCB、板材）严禁盲信电商或规格书“标称值”，须用卡尺实测真实尺寸包络（薄小件采用**多枚叠测取均值**），在 `params.json` 中同时记录标称值与实测值，盲孔深/沉槽/卡槽一律按**实测值 + 余量**设计。
- **最小关键实测追问与紧凑装配契约**：对只有用户能测量的关键外部尺寸（如被装物体、安装孔距、空间净空），开画前仅集中提出 **1–3 个聚焦问题并附合理建议默认值**；多零件或带活动结构的项目在进入建模前先沉淀紧凑结构化契约（零件角色、同件复用/镜像平面、制造贴床面 `lies_on`、配合基准轴与开合/转角行程），后续会话只传递该契约而非冗长聊天原文。
- 进行第一性原理校核（重心/防倾覆、受力、散热、线束/FPC 走线通道与防夹线、公差基准面统一、装配可达性），输出 2D 布局图、分件方案图或关键剖面叠图供用户拍板确认。
- **Exit Gate**：用户确认本轮方案与建模路线后推进相应设计。尚未确定的设备、工艺和外设约束列为待核，禁止据此定稿相关接口。

### Stage 2：关键参数测试（小样标定 Gate）

- 动手前先查项目历史账本与已定稿结论，基于最近实测基线设计增量档位；改过盈/压溃结构前先做理论挤压体积等物理预校核。
- 按实际目标工艺与材料设计极简省料测试件（详见 [process_fdm_desktop.md](references/process_fdm_desktop.md) 或外发首件测试）。
- 实测结果写入项目记录与实验账本。合格项经用户确认后再冻结对应参数。交付文件在 Stage 6 单独锁定。
- **Exit Gate**：按特征记录实测与待测状态。待测参数隔离，依赖它的正式生产须等同工艺验证通过。

### Stage 3：参数化建模与迭代修改

- **按建模路线采用非破坏源头架构**（详见 [modeling_routes_by_form.md](references/modeling_routes_by_form.md)）：**单主模型增量路线**（如 Rhino 唯一 `.3dm` / 原生 CAD）将参考层、控制线层、独立构件层与工艺派生层严格分离，按稳定对象 ID 局部改构件（先在 `Temp/` 试算回读并轮换 `Archive/` 回退副本，防覆盖未保存窗口；造型迭代期仅将旧切片/CAM 标为 `STALE` 暂不重跑）；**代码参数化路线**保留干净底胚与配合特征分离，支持 `--only` 白名单局部重算。
- **零件角色显式分层**：建模时区分制造件、平面切割件（保持恒定轮廓便于 1:1 展开）、外购件（`buy`）与参照物（`reference`）。
- **参数边界压测（Limits Gate）**：核心可调参数（壁厚、配合间隙、孔径等）在改动后或发版前测试 min/max 极值组合，提前捕获倒角/薄壁/布尔失效。
- **四层失败归因与 3 次熔断**：建模或检查报错时先定位责任层再改，严禁无脑重画整机——`Recompose`（拆件/接口不合理 → 回 Stage 1）、`Remate`（位姿/轴线/间隙错 → 只调装配）、`Remodel Part`（单件几何缺损 → 按白名单修该件并级联复用/镜像件）、`Repair / Degrade`（脚本或内核限制，如圆角自动降级）。同一几何操作连续失败 **3 次**即刻熔断，退回最简可靠几何或显式标为 `DEGRADED` 交用户拍板，禁止死循环重试。**严禁为绕过报错偷偷删减或缩小用户指定的尺寸/特征**（删减或缩小即变更设计，必须如实汇报并请示）。
- 多项反馈按依赖拆解，逐项验证白名单与局部几何。执行 [范围与冻结检查](references/project_record_protocol.md)，代码管线可用 `--only`，原生 CAD 按对象和特征核验。
- **「设计 / 执行」双角色严格二分**：
  - **「设计」角色（默认，包揽除改正式主线外的全部工作，可多开并行）**：负责 Stage 0 参考考证（写 `References/`）、Stage 1 路线分析与 2D 方案图、Stage 2 独立目录测试小样、Stage 3 在 `Temp/` 候选副本做造型/参数试算，并行或延期时将已确认方案与 `params_delta` 写入 `_changes/*.md`；**正式主线产物（唯一正式主模型 `.3dm`/`.FCStd`/`.blend`、主 `params.json`、主产脚本、正式成品与工程图）对「设计」角色 100% 只读**。
  - **执行角色**：用户明确要求改正式成果时，可在同一窗口切换。仅合入已授权的直接任务或已批准清单。先核对基线和冲突，逐项验证、按项目约定小步提交。造型阶段标记受影响的旧派生件为 `STALE`，试制或交付才更新所需范围。
- **Exit Gate**：确认变更范围，记录检查方法、容差、实际最大偏差与未验证项。发现越界或基线已变时，保留候选并重验。

### Stage 4：全方位检查（几何 / 总装视觉 / 工艺 DFM）

- **几何、间隙断言与拆装路径底线**：水密、单位正确（mm）、贴合/配合面清晰、无破面重面、无残余幽灵特征（删掉的功能连同负形凹坑/凸台一并清理）。关键配合面标明显式间隙上下限断言；活动件或紧凑装配须沿运动行程与装入/拆出路径（含螺丝刀/手/工具可达性）采样核查干涉；对导出的 STEP / STL / 3MF / DXF 执行**回读复核（Verify Gate）**，确认闭合性、单位与体积/包围盒与设计源一致，防止导出器静默损坏。自由曲面与建筑拆件须加做曲面光顺性采样/反射线检查（排查夹窄、鼓包、反弯）及逐件 `Isolate` 构件归属检查；下游验证按「实体闭合 → 网格转化 → 切片/CAM 仿真 → 实物试制」四层分开如实报告。
- **双轨 QA 仲裁与反幻觉纪律**：硬几何测量（尺寸、闭合、布尔前关键特征尺寸、干涉、行程扫掠、导出回读）与视觉语义审查分栏报告；**未实际查看渲染图或 CAD 视口时，视觉语义项必须如实标为 `UNVERIFIED`**（严禁凭代码或文字脑补“外观正常”）。渲染视觉与硬测量冲突时，**以硬测量为准**。自写校验脚本须经 **种错验证（Planted-Fault Check）**（先植入同类故障确认其能报错拦住，再信任 PASS）；**`NOT CHECKED` 永不等于 `PASS`**（报错、缺依赖、未采样或无法判定一律标 `NOT CHECKED`）；汇报必须并列写出 **检查盲区（Blind Spots）**（未采样姿态、未测配对、静态载荷边界等）；可对任意软件导出的中立 `STEP`/`DXF` 按需调用外部自动化 DFM 或线性静力学 FEA（与第一性原理手算交叉印证）。任何放行（`ACCEPT`）或判定不可行（`HALT`）都必须引用具体硬证据（实测数值、视角图、试打记录）；未经实物或工程计算验证，**严禁宣称零件“结实 / 安全 / 已测试”**；存在降级项（`DEGRADED`）必须显式披露，不得按干净通过汇报（细则见 [project_record_protocol.md](references/project_record_protocol.md)）。
- **总装与视口视觉巡检**：单主模型路线（如 Rhino）直接在可见窗口打开/复用最新主模并停在合适命名视角供单选审阅；脚本生成路线输出合并总装检查模型（STL/STEP），按需辅以截面与局部近景。
- **按工艺加载专项检查清单**：
  - 桌面 3D 打印 → [references/process_fdm_desktop.md](references/process_fdm_desktop.md)
  - 工厂外发（工业 3D 打印 / CNC / 钣金） → [references/process_factory_3dp_cnc_sheetmetal.md](references/process_factory_3dp_cnc_sheetmetal.md)
- **Exit Gate**：设计审阅记录形体、接口和证据局限。进入试制前完成对应几何、导出回读与工艺检查。正式生产还须通过相关小样及首件验证。

### Stage 5：试生产与补丁收敛

- 桌面打印：先打最复杂/最紧凑的代表件与接口样件，实装无误再批量打印；局部微偏差优先写独立补丁件，不破坏已归档基线。
- 工厂外发：优先本地桌面 3D 打印 1:1 装配验证件确认孔位/干涉/手感后再发首件打样；**首件到货先用卡尺复核关键裸件尺寸对照图纸公差带，再做试装配**——明确区分「厂家加工超差（走售后重做，严禁乱改 CAD 迁就偶然错件）」与「设计公差偏置（回写账本与 `params.json` 正向迭代）」。
- **Exit Gate**：全套实装咬合顺畅、外观与功能达标。

### Stage 6：定稿归档与交付

- 使用 [freeze_guard.py](scripts/freeze_guard.py) `lock` 将全部已验收成品文件（STL / STEP / DXF / 3MF / 工程图）写入 `freeze_manifest.json` 锁定 SHA-256（及二进制 STL 体积/包围盒）。
- 从项目权威数据源（原生模型或 `params.json`）与实测/切片报表统一导出最终工程图、BOM、组装说明及外发加工包，避免文字与模型数字打架；**工程图须遵循四条纪律**：尺寸数值从权威模型/参数直接引用、**公差只标需求明确或用户确认过的（严禁凭空编造公差）**、导出后**必须打开 PDF 目检**（排查标注悬空、文字重叠、引线穿件与标题栏截断）、优先确定性输出（无随机时间戳，便于 SHA-256 锁定）。推荐按版本号目录（如 `v001/`）沉淀自包含交付包（含生产文件、BOM、装配/加工说明、校验报表 `report.json` 及可离线巡检的总装模型/页面），确保脱离建模环境也能完整复核与复产。
- 在 `PROJECT_RECORD.md` 中将项目状态更新为正式定稿并登记交付版本表。
- **Exit Gate**：生产文件、图纸、BOM 与 `PROJECT_RECORD.md` 数值 100% 一致。

---

## 自然语言意图路由（用户动嘴 → AI 自动做什么）

| 用户自然语言表达 | AI 后台自动完成的动作 |
|---|---|
| *“我想做个 XXX / 开个新项目…”* | 空白项目运行 `bootstrap`，**先检索最接近的原型/同类案例、交付对照与可参照性判断；与用户讨论并明确是否值得继续，未经确认不得开始 Stage 1 构思、尺寸或技术路线选型** |
| *直接提想法 / 报实测数据（如“磁铁实厚 1.68，中档略松”）* | 保持默认「设计」角色（不碰正式主线）：在 `Temp/` 或独立小样目录试算、出对比图/复测小样，并行或延期时将确认事项写入 `_changes/*.md` 待合流 |
| *“正式改模吧 / 合入主线 / 按执行走”* | 切换执行角色，复核基线、依赖、授权和改动范围，按建模路线验证后写回并审阅总装 |
| *“这几个没问题，锁死 / 定稿”* | 按确认范围保护造型或特征。对已验收的交付文件执行 `lock` 并核对清单 |
| *“收工复盘（并同步工作流）”* | 项目结论写回项目。仅在获授权时同步可复用规律到共享仓库 |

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
3. **精炼进化通用 Skill**：仅将**可跨项目复用**的工作模式洞察合并/压缩进 `3D-workflow`（无新洞察则只总结进展、不硬改）；若某细分品类产生专属工艺规律，由 Agent 按授权同步至对应品类专项 Skill 并在汇报中一句带过。
4. **交付清晰 Diff 摘要**：明确列出改动的文件、条文变化以及对应的当日事件，便于用户次日快速验收拍板。若本技能目录已关联 Git 远端仓库，经用户确认后同步 commit & push，便于跨设备与其他项目拉取最新工作流。

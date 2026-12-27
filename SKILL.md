---
name: 3d-workflow
description: Universal end-to-end physical product development and manufacturing workflow covering ideation, aesthetic review of silhouettes and proportions, real-world subject & benchmark reference research, geometry-based 3D modeling tool routing (Rhino/.3dm NURBS, parametric B-Rep CAD, Blender mesh/sculpt, SketchUp/AutoCAD, Python geometry pipelines, or SDF implicits), manufacturing process selection (desktop 3D printing, industrial 3D printing, CNC machining, sheet metal, 2D laser/CNC flat-cutting), modeling, key-parameter testing, full inspection, pilot production, final release, and per-project decision/freeze records. Use whenever starting, planning, switching modeling tools, iterating, inspecting, manufacturing, or reviewing any physical hardware/3D product project, or when the user invokes 3D-workflow or end-of-day workflow review.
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

## 造型先过审美关

**与设计师协作，主动承担第一轮审美判断。** 凡涉及可见形体，提案前先自己看图、挑错、推敲。几何闭合、曲率连续、装得上、做得出，都不能证明造型成立。

- **先读设计意图。** 从原作、使用场景和已确认方案中找出最有辨识度的形体关系，说明这次要保住什么。复刻时尤其尊重有意的不对称、锐折与张力，避免把个性修成均匀圆滑。
- **先远看，再近看。** 用主要视角的缩略剪影看比例、视觉重心、主次和负空间。再沿整条轮廓看起势、转折、收尾，检查局部是否突然变厚、拖沓或抢夺主体。回到整体，换一个能暴露问题的角度复核。用素色或线稿判断形体，别靠材质、灯光或挑角度掩盖弱点。
- **先筛选，再提案。** 同视角、同尺度对照原作或改前方案。指出具体位置、视觉后果和取舍，给出首选及理由。若局部修顺却削弱整体，退回重推。方向有分歧时比较真正不同的构形，别把一排微调参数交给用户筛。

例如，若支座顶边紧贴主体的上扬弧线，远看两者粘成一团，先试着把支座往内收，让弧线下方的空隙重新连起来，再复核承托条件。只给支座倒圆角，剪影可能仍然一样沉重。

## 六条通用核心原则

1. **先调研并评审立项价值、再构思及定技术路线、最后动手**：查现实原型一手资料或最接近同类案例，先与用户讨论重复度与是否值得继续；确认立项且吃透形体构造后，再匹配建模路线（Rhino / 参数化 CAD / Blender / 代码管线 / SDF）与制造工艺，严禁脑补或跳过评审。
2. **单一真源 + 独立项目记录**：尺寸、公差、BOM 与定稿状态只落项目真源文件，绝不硬编码进代码/图纸或污染本技能。
3. **约束前置 + 先图后模**：物理/外设/合规/平台规则前置校核，先出 2D 叠图或方案对比图经用户拍板再建 3D。
4. **原型不卡顿、投产必验证**：待料/未测项可用 `PLACEHOLDER_UNVERIFIED` 可调占位推进原型，但关键配合必先小样标定，**未验证项严禁冻结或发厂量产**。
5. **防止误改**：默认「设计」角色，正式写回由单一「执行」会话完成；先锁范围与基线，按依赖验证后提交。
6. **双轨验证与实物闭环**：几何测量与视觉/审美分别判断，生产前完成导出回读与对应工艺验证。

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

- **开局识别**：先读项目约定、README、当前模型和已有参数。空白项目按 [建档协议](references/project_record_protocol.md) 运行 `bootstrap`（小单件可用 `--lite`）；已有项目复用原记录。
- **已有约束与合规边界**：收集用户已有目标、场景、尺寸范围、质感、预算、产量及**交付用途（自用/送礼 vs 公开售卖）**——公开售卖须前置排查法规/安全/版权红线（地图合规、儿童玩具小零件与锐边、锂电池安全、外观版权）。未指定的尺寸、结构或工艺留待立项通过后讨论，不抢先要用户定尺寸。
- **原型考证与同类案例评审（先讨论、后构思）**：现实已有原型归集一手资料至 `References/` 并标注证据分级与冲突；无论复刻或原创，按用户原始意图多语种检索最相似的已上市产品、开源模型或公开技术方案，逐项核实证据状态（商品/已实现模型/概念或专利）、重合与差异、可借鉴与不可照搬项（未确认上市/实测不当成熟方案；未检出不等于无专利/原创风险）。
- **立项判断与 Exit Gate**：交付案例对照与判断（能否直接买/下载复用、是否高度重复、是否值得自研）；高度重复且现成方案已满足时优先建议直接复用。状态为 `PENDING_DECISION` 时**不得进入 Stage 1**（不得提前定本项目尺寸、结构、软件/工艺路线或出图建模型）；用户明确确认继续后方可推进，冲突部位保留既有定位另作可逆对比。

### Stage 1：技术路线选型、外设实测与方案确认（先图后模）

- 涉及外观时，先用草图或轮廓叠图按上文做审美自审，再提交方案；讲清哪一处形体关系决定了整体气质。
- **路线、工艺与平台规则双选型**：按形体选建模路线（见 [modeling_routes_by_form.md](references/modeling_routes_by_form.md)；切工具后封存旧工程）并定主/辅工艺（见 [process_factory_3dp_cnc_sheetmetal.md](references/process_factory_3dp_cnc_sheetmetal.md)）。**已定工艺及目标平台计费档位/AI 审图规则须前置作设计输入；未指定工艺时不擅自硬加拔模角、清角或刀径避让**。
- **零件四分法与比例预校核**：区分自制制造件、平面切割件、外购件（`buy`）与参照物（`reference`）；缩比件用双独立尺寸交叉核对 `1:N` 并换算最薄特征壁厚。
- **外购件双轨口径（原型不卡顿 / 冻结必实测）**：关键外购件严禁盲信标称值——**原型推进期**允许暂用显式标为 `PLACEHOLDER_UNVERIFIED` 的可调占位继续设计（绝不因等料停工）；**冻结或投产前**必须用卡尺实测（薄小件多枚叠测），同时记标称与实测值并转 `VERIFIED`。
- **聚焦追问与紧凑装配契约**：仅有用户能测的关键尺寸，开画前集中提 **1–3 个问题并附建议默认值**；多件/运动项目沉淀紧凑契约（角色、`lies_on`、复用/镜像、基准轴与行程，见 [params.template.json](resources/params.template.json)）。
- 完成第一性原理校核（重心/受力/散热/走线/可达性），输出 2D 布局或剖面叠图拍板。
- **Exit Gate**：确认方案与路线；未定约束与占位项隔离标注，禁止据此冻结接口。

### Stage 2：关键参数测试（小样标定 Gate）

- 动手前查历史账本并基于最近实测基线做增量档位；改过盈/压溃结构前先做理论挤压体积预校核。
- 按目标工艺做极简正交小样（**小样脚本须直读或输出与主线 `params.json` 的 diff，禁手抄漂移**；细则与长期偏好固化见 [process_fdm_desktop.md](references/process_fdm_desktop.md)）。
- 实测结论写入账本，合格项经用户确认后冻结参数；待测项隔离保护，未测参数阻断依赖它的正式生产。
- **Exit Gate**：按特征登记实测/待测/占位状态，通过等同工艺验证后方可放行对应生产。

### Stage 3：参数化建模与迭代修改

- **非破坏源头与参数压测**：单主模路线图层分级、`Temp/` 试算与 `Archive/` 轮换；代码路线保留纯底胚并支持 `--only` 白名单重算；改动核心参数后做 min/max 极值压测（详见 [modeling_routes_by_form.md](references/modeling_routes_by_form.md)）。
- 局部改形后放回总装复看；若结构或工艺挤占关键留白、打断轮廓，先在授权范围内调整构造，仍有冲突保留已确认造型并展示取舍由用户决策。
- **四层归因、3 次熔断与禁偷缩**：报错先按 `Recompose / Remate / Remodel Part / Repair or Degrade` 定位再改，同操作连败 3 次熔断降级并披露（细则见 [project_record_protocol.md §3.1](references/project_record_protocol.md)）；**严禁为绕过报错偷删或缩小指定特征**。
- **双角色二分（默认 = 设计）**：「设计」角色（可多开）只动 `References/`、`Temp/`、独立小样与 `_changes/*.md`，正式主线 100% 只读；「执行」角色（单一写入，授权后可同窗切换）核对基线与冲突后写回、验证、小步提交，造型期仅将受影响旧派生标 `STALE`。
- **Exit Gate**：确认白名单范围、检查方法、容差与未验证项；基线变化或越界时保留候选重验。

### Stage 4：全方位检查（几何 / 总装视觉 / 工艺 DFM）

- **几何与导出回读**：单位（mm）、严格 **2-流形（`edge_use == 2`，排查开放边与非流形共享边）**、无幽灵残余特征、显式间隙断言与装拆路径核查；导出的 STEP/STL/3MF/DXF 必做回读复核（外发 STEP 注意防**同内核自读盲区**，详见 [process_factory_3dp_cnc_sheetmetal.md §6](references/process_factory_3dp_cnc_sheetmetal.md)）。曲面/建筑件加做光顺性与逐件 `Isolate` 归属检查；下游按「实体闭合 → 网格转化 → 切片/CAM → 实物试制」四层分开汇报。
- **双轨 QA 与审美独立仲裁（细则见 [project_record_protocol.md §3.1](references/project_record_protocol.md)）**：硬几何与视觉/审美分离——**尺寸、干涉等几何事实以可靠测量为准**；**审美独立判断**，须在可见 CAD 视口或渲染 PNG 中对照设计意图实看，审美未通过或未看图（`UNVERIFIED`）均不得报造型通过；**`NOT CHECKED ≠ PASS`**；自写校验脚本须经**种错验证**；并列汇报**检查盲区**，显式披露 `DEGRADED`；无证据禁称“结实/安全”。
- **按工艺加载清单**：桌面 FDM → [process_fdm_desktop.md](references/process_fdm_desktop.md)；外发加工/中立 `STEP`/`DXF` 自动 DFM 与线性静力学 FEA → [process_factory_3dp_cnc_sheetmetal.md](references/process_factory_3dp_cnc_sheetmetal.md)。
- **Exit Gate**：设计审阅记录形体、接口和局限；可见改动分别写明审美判断与用户确认状态，不能用自审代替用户确认；试制前完成几何、回读与工艺检查，正式生产须过小样与首件验证。

### Stage 5：试生产与补丁收敛

- 桌面打印：先打最复杂/最紧凑的代表件与接口样件，实装无误再批量打印；局部微偏差优先写独立补丁件，不破坏已归档基线。
- 工厂外发：优先本地桌面 3D 打印 1:1 装配验证件确认孔位/干涉/手感后再发首件打样；**首件到货先用卡尺复核关键裸件尺寸对照图纸公差带，再做试装配**——明确区分「厂家加工超差（走售后重做，严禁乱改 CAD 迁就偶然错件）」与「设计公差偏置（回写账本与 `params.json` 正向迭代）」。
- **Exit Gate**：全套实装咬合顺畅、外观与功能达标。

### Stage 6：定稿归档与交付

- 仅对**已实测验收**（无 `PLACEHOLDER_UNVERIFIED` 阻断）的交付文件执行 [freeze_guard.py](scripts/freeze_guard.py) `lock` 锁定 SHA-256。
- 从权威真源导出最终工程图（遵循 [process_factory_3dp_cnc_sheetmetal.md §6](references/process_factory_3dp_cnc_sheetmetal.md) 四条纪律：源数据直引、不编造公差、PDF 目检、确定性导出）、BOM、说明及 `v001/` 自包含交付包；跨 AI 审计交接见 [project_record_protocol.md §5.4](references/project_record_protocol.md)。
- 在 `PROJECT_RECORD.md` 更新定稿状态与交付版本表。
- **Exit Gate**：生产文件、图纸、BOM 与 `PROJECT_RECORD.md` 数值 100% 一致。

---

## 自然语言意图路由（用户动嘴 → AI 自动做什么）

| 用户自然语言表达 | AI 后台自动完成的动作 |
|---|---|
| *“我想做个 XXX / 开个新项目…”* | 空白项目运行 `bootstrap`，**先检索最接近的原型/同类案例、交付对照与可参照性判断；与用户讨论并明确是否值得继续，未经确认不得开始 Stage 1 构思、尺寸或技术路线选型** |
| *直接提想法 / 报实测数据（如“磁铁实厚 1.68，中档略松”）* | 保持默认「设计」角色（不碰正式主线）：在 `Temp/` 或独立小样目录试算、出对比图/复测小样，并行或延期时将确认事项写入 `_changes/*.md` 待合流 |
| *“轮廓不好看 / 太笨重 / 没有原来的味道”* | 回到整体剪影，找出失衡的具体位置和原因，保留已确认特征，在候选中重推并同图比较。不要默认加圆角、磨平转折或只改渲染 |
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

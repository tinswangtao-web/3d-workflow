# 3D-workflow

> Voice-first, gate-driven physical product & 3D manufacturing Agent Skill workflow — auto-routes 3D modeling tools by geometry (Rhino `.3dm`, parametric B-Rep CAD, Blender, SketchUp/AutoCAD, or Python pipelines) and downstream manufacturing (Desktop FDM, Industrial 3DP, CNC, Sheet Metal, 2D Laser/CNC Flat-Cutting).

面向所有实体研发与制造项目的通用 **Agent Skill** 工作流（不绑定单一产品品类、单一建模软件或单一加工平台）：按三维形体自动匹配最合适的建模软件路线，下游覆盖桌面 3D 打印及嘉立创等平台的工业 3D 打印、CNC、钣金与平面切割。

用户用自然语言说明意图、看图选方案、反馈试装结果。AI 先筛选设计，比较制造成本与使用体验，主动排查同类问题。写回、锁定、生产和推送分别按授权执行。

---

## 换新电脑或新 AI 工具？复制这一句话发给 AI

```text
请帮我把 https://github.com/tinswangtao-web/3d-workflow 安装到本机的全局 Agent Skills 目录（~/.agents/skills/3d-workflow，已有安装先核对来源和本地差异，干净时用 git pull --ff-only 更新，保留未提交工作），并在全局常驻规则里挂上：以后凡涉及 3D 打印、CNC、钣金、平面切割或实体结构件项目，动手前先读取 3d-workflow 的 SKILL.md 并由你自动完成项目开局建档与维护。
```

---

## 日常使用

| 你对 AI 说什么 | AI 在后台自动替你完成什么 |
|---|---|
| *“我想做个 XXX，帮我开个新项目”* | 空白项目自动建档。先查原型或同类参考，再提出建模与工艺路线，确认后推进 |
| *“先讨论 / 试装有点松”* | 在候选中验证，记录工艺与适用范围，排查同类构造和配对件，保留正式模型 |
| *“正式改模吧 / 按执行角色合入主线”* | 核对授权、依赖和基线，按范围改模。分别检查冻结文件、对象变化和局部特征，再审阅总装 |
| *“就用这个，造型定稿”* | 保留设计选择和待写回项，不自动改模或锁定文件 |
| *“生成试打文件 / 更新包装”* | 按[同步协议](references/project_record_protocol.md)核对版本、配置与已确认决定，说明差异，回读后更新状态 |
| *“锁定这批成品”* | 核对验收和文件范围，按授权锁定，生产另行确认 |
| *“收工复盘，顺便同步工作流”* | 具体结论留在当前项目，仅按授权同步跨项目通用经验 |

---

## 项目文件夹

**只有用户明确要求，才新开版本。** 默认在「02 成果」查看当前成果。获准修改时，沿用已有目录和文件名，验后原位更新。金属版、塑料版等已有产品分别维护，日常迭代不另出一套。

新项目完整建档时自动建立 **01 参考资料、02 成果、03 技术文件、04 历史版本、05 临时文件**。成果按已有版本和用途展开。比如金属版的 CNC 模型与同名 DWG 配对，塑料版的可编辑工程与切片分开，共用物料表只放一处。工作流在 Windows 新项目用 `--clean-root` 隐藏根级管理项，直接调用脚本时可省略该选项以兼容需要覆盖写入的工具。旧项目保留原件和引用。详见[文件夹约定](references/project_record_protocol.md#项目文件夹)。

## 按三维形体自动匹配建模路线

不同三维形体不再硬套单一工具，详细选型与非破坏规范见 [references/modeling_routes_by_form.md](references/modeling_routes_by_form.md)：

| 三维形体与项目类型 | 推荐建模软件路线 | 源头架构 |
|---|---|---|
| 自由曲面 / 建筑缩比模型 / 复杂工业曲面 | **Rhino 原生 `.3dm`**（RhinoCommon / 按需 Grasshopper） | 单主模型持续增量（分层隔离 + `05 临时文件/` 试算） |
| 规则机械结构件 / 精密支架壳体 / 钣金 | **参数化 B-Rep CAD**（FreeCAD / SolidWorks / Fusion / Build123d） | 尺寸链约束驱动 / 原生 `STEP` |
| GIS 地形 / 数据驱动分块 / 算法阵列 | **Python 代码几何管线**（`manifold3d` + `shapely` + `trimesh`） | `params.json` + `--only` 白名单局部重算 |
| 人物生物雕塑 / 有机肌理摆件 | **Blender `bpy` / 数字雕刻**（可与 Rhino/CAD 混合作分件配合） | 纯净雕塑层 + 独立工程配合层 |
| 空间推敲 / 家具木作 / 平面套料开料 | **SketchUp + AutoCAD（DWG/DXF）** | 体块草图 + 1:1 展开刀路 |
| 隐式曲面 / 晶格 / 有机多孔结构 | **隐式场建模（SDF）**（如 `text-to-cad` `implicits` / nTop） | 连续数学场 + 水密网格导出 |

> **按需可选的自动化 Text-to-CAD 与中立下游工具**：≤12 件的滑块交互式桌面 3DP 原型可按需选用 [Open Maker](https://github.com/afterlight-engineering/open-maker)（AGPL-3.0）；规则机械单件、标准运动副装配或需导出 `URDF` 仿真的项目可按需选用 [Multi-Agent-CAD / MAC](https://github.com/Pan-Chera/Multi-Agent-CAD)（MIT）；规则 B-Rep / SDF 隐式造型及**任意软件导出的中立 `STEP` / `DXF` 下游自动化 DFM、CalculiX 线性静力学 FEA 与 PDF 工程图**可按需选用 [text-to-cad](https://github.com/earthtojake/text-to-cad)（MIT）。三者均不绑定主工作流，输出仍须回到本流程完成实测、小样标定、DFM 与冻结门控。

---

## 核心解决的 6 大硬件研发痛点

1. **跨会话失忆**：每次新开 AI 会话都要重讲一遍尺寸、工艺和已定档结论。
2. **误改已定稿零件**：局部改一个特征，全局脚本重跑把未提意见的成品悄无声息改坏。
3. **副作用开倒车回退**：新方案出现偏差时一刀切退回有已知缺陷的旧结构，而非正向参数补偿。
4. **外购件标称值虚标翻车**：盲信商品标称厚度/孔径画死槽宽与盲孔，到货装不进或顶底。
5. **多会话并发撞车**：并行探索时同时修改主线参数与成品文件，覆盖彼此成果。
6. **图纸 / BOM 与模型数字打架**：手动维护说明与工程图，迭代几次后参数、克重、公差全部漂移。

---

## 三层解耦架构与七阶段门控流程

- **通用工作流层**（本仓库 `3d-workflow`）：跨项目复用的阶段门控、角色隔离、守门检查与工艺 DFM 清单，绝不混入单个项目的具体尺寸。
- **单项目记录层**：已有项目复用 README 等记录和原有参数源。空白项目按需使用 `PROJECT_RECORD.md`、`AGENTS.md`、`params.json`、`calibration_history.json`、`freeze_manifest.json` 与 `_changes/`。
- **品类专项层**（按需扩展）：存放特定品类的独有工艺细节（如地图、外壳、机械传动专项 Skill）。

```mermaid
flowchart TD
    S0["Stage 0: 项目分析与参考资料深挖"] --> S1["Stage 1: 技术路线选型(软件+工艺)与先图后模"]
    S1 --> S2["Stage 2: 关键参数小样标定"]
    S1 --> S3["Stage 3: 建模与局部迭代"]
    S2 --> S4
    S3 --> S4["Stage 4: 几何、总装视觉与工艺 DFM"]
    S4 --> S5["Stage 5: 试生产与 FAI 首件归因"]
    S5 --> S6["Stage 6: 交付复核与按授权锁定成品"]
```

造型可与独立小样并行，待测配合先隔离。建筑改形以同投影叠图、剖面和关键接口为主。设计阶段只标记受影响的下游失效，试制按需更新，生产放行前完成相关工艺验证。
---

## 仓库目录结构

| 路径 | 用途 |
|---|---|
| [SKILL.md](SKILL.md) | 技能主入口（提醒时机、意图判断、阶段要求与复盘） |
| [references/modeling_routes_by_form.md](references/modeling_routes_by_form.md) | 按三维形体选建模软件路线（Rhino 单主模型 / CAD / Blender / 代码管线）与曲面/建筑门禁 |
| [references/project_record_protocol.md](references/project_record_protocol.md) | 项目记录、冻结锁、实验账本、批量拆单与多会话合流协议 |
| [references/process_fdm_desktop.md](references/process_fdm_desktop.md) | 桌面 FDM 工艺、起始公差表、朝向/切片即公差与真切片 G-code 核验 |
| [references/process_factory_3dp_cnc_sheetmetal.md](references/process_factory_3dp_cnc_sheetmetal.md) | 工艺选型表与外发 DFM（工业 3D 打印 / CNC / 钣金 / 平面切割板材 / FAI 验收） |
| [resources/PROJECT_RECORD.template.md](resources/PROJECT_RECORD.template.md) | 单项目一页总览记录模板 |
| [resources/PROJECT_AGENTS.template.md](resources/PROJECT_AGENTS.template.md) | 新项目根目录 `AGENTS.md` 常驻守门规则模板 |
| [resources/CHANGE_REQUEST.template.md](resources/CHANGE_REQUEST.template.md) | 并行「设计」会话待执行清单 `_changes/*.md` 模板 |
| [resources/params.template.json](resources/params.template.json) | 单一参数与 BOM 真源模板（含 `nominal_mm` / `measured_mm` 及可选 `parts` / `mates` 多件契约） |
| [resources/calibration_history.template.json](resources/calibration_history.template.json) | 持久化实验账本模板（兼容桌面切片与外发工艺参数） |
| [resources/freeze_manifest.template.json](resources/freeze_manifest.template.json) | 资产级 SHA-256 固化锁清单模板 |
| [scripts/freeze_guard.py](scripts/freeze_guard.py) | 零依赖 Python 自动开局与资产冻结守门 CLI（支持二进制 STL 体积/包围盒采集） |

---

## 维护与升级

- 持续维护时只在一个工作仓库编辑。更新前核对实际加载路径、远端、分支、提交和未提交差异。项目固定版本单独管理。发布后在干净安装目录快进并核对提交与内容，避免两处独立演进。
- 跨窗生成资料，用 `freeze_guard.py review` 在派生前后比对决策记录和实际输入。用法与盲区见[记录协议 §1.2](references/project_record_protocol.md)。不要求 Git 或冻结清单。

- 旧项目无需重新建档。请核对旧模板的示例实测记录和配件数据。新模板留空，`bootstrap --force` 仅覆盖 Markdown。
- `verify` 遇到空清单默认失败。开发期可显式加 `--allow-empty`，此时返回 SKIP。核验时独立对照预期文件列表，脚本只检查已登记的文件。
- `--check-git` 现在会拦截未提交修改、未跟踪文件、待处理的 `_changes/*.md` 和不可用的 Git。合流中可运行普通 `verify`，另行核对本轮差异、待办和被忽略的模型。
- 重复 `lock` 拒绝整批。已锁文件要先获授权并 `unlock` 留痕，重新验收后再锁。相对清单路径现在与资产一样，以 `--root` 为基准，省略时使用当前目录。
- 运行 `python -m unittest discover -s tests -v` 检查脚本行为。

<details>
<summary><b>附录：AI Agent 自动调用的底层脚本参考（人类无需手动执行）</b></summary>

`scripts/freeze_guard.py` 仅依赖 Python 标准库，由 AI Agent 在后台自动调用：

```bash
# 新项目一键无感开局（自动替换项目名与当天日期，已存在文件默认跳过）
python <skill_dir>/scripts/freeze_guard.py bootstrap --root <project_dir> --project "<name>" --clean-root [--lite] [--init-git]

# 锁定已验收成品资产（自动采集二进制 STL 三角面数、体积与包围盒）
python <skill_dir>/scripts/freeze_guard.py lock --manifest freeze_manifest.json --reason "实物试装通过" "02 成果/打印/*.stl"

# 只验证已锁文件时用 verify。加 --check-git 会额外要求 Git 干净且无待处理清单
python <skill_dir>/scripts/freeze_guard.py verify --manifest freeze_manifest.json --check-git

# 授权修改时显式解锁并写入 unlock_log 审计日志
python <skill_dir>/scripts/freeze_guard.py unlock --manifest freeze_manifest.json --reason "V2 改模" "02 成果/打印/case.stl"

# 查看当前锁定状态与待合流清单
python <skill_dir>/scripts/freeze_guard.py status --manifest freeze_manifest.json
```

团队需要把工作流随项目仓库版本锁定时，也可直接让 AI 通过 `git submodule add https://github.com/tinswangtao-web/3d-workflow.git .agents/skills/3d-workflow` 内嵌到项目中。

</details>

---

## License

[MIT](LICENSE) © 2026 tinswangtao-web

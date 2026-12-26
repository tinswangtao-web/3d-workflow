# 3D-workflow

> Voice-first, gate-driven physical product & 3D manufacturing Agent Skill workflow — auto-routes 3D modeling tools by geometry (Rhino `.3dm`, parametric B-Rep CAD, Blender, SketchUp/AutoCAD, or Python pipelines) and downstream manufacturing (Desktop FDM, Industrial 3DP, CNC, Sheet Metal, 2D Laser/CNC Flat-Cutting).

面向所有实体研发与制造项目的通用 **Agent Skill** 工作流（不绑定单一产品品类、单一建模软件或单一加工平台）：按三维形体自动匹配最合适的建模软件路线，下游覆盖桌面 3D 打印及嘉立创等平台的工业 3D 打印、CNC、钣金与平面切割。

**设计哲学：你只管动嘴，AI 全自动干活。** 你只需用自然语言聊想法、看图拍板、报卡尺与试打手感；建档、初始化 `AGENTS.md` 与 JSON 真源、锁 SHA-256、跑校验、写待执行清单与 Git 同步，全部由具备文件与命令能力的 AI Agent 自动完成，全程零手敲命令。

---

## 换新电脑或新 AI 工具？复制这一句话发给 AI

```text
请帮我把 https://github.com/tinswangtao-web/3d-workflow 安装到本机的全局 Agent Skills 目录（~/.agents/skills/3d-workflow，若已存在则 git pull 更新），并在全局常驻规则里挂上：以后凡涉及 3D 打印、CNC、钣金、平面切割或实体结构件项目，动手前先读取 3d-workflow 的 SKILL.md 并由你自动完成项目开局建档与维护。
```

---

## 日常使用：5 句大白话走完全流程

| 你对 AI 说什么 | AI 在后台自动替你完成什么 |
|---|---|
| *“我想做个 XXX，帮我开个新项目”* | 自动 `bootstrap` 建档（含 `References/`），**先查现实中是否有该项目并找齐完整参考资料（没有则找类似标杆项目参考），先分析项目，再给出建模软件 + 制造工艺技术路线建议，确认后再动手** |
| *直接聊方案或报实测（如“磁铁实厚 1.68，中档有点松”）* | 保持默认「设计」角色（绝不碰正式主模与主 `params.json`）：在 `Temp/` 或独立小样目录试算、出对比图或复测小样，拍板后把实测数据与变更自动记入 `_changes/` 待执行清单 |
| *“正式改模吧 / 按执行角色合入主线”* | 切换「执行」角色，扫 `_changes/` 做耦合审计，按白名单逐单改模 → `verify` 校验零误改 → 3D Diff + 45° 局部近景对比图 → 小步 `git commit` → 输出合并总装检查模型 |
| *“这几个没问题，锁死 / 定稿”* | 自动调用 `freeze_guard.py lock` 把成品文件的 SHA-256（及 STL 体积/包围盒）锁入 `freeze_manifest.json`，并同步更新 `PROJECT_RECORD.md` |
| *“收工复盘，顺便同步工作流”* | 把当日结论归档回当前项目，只提炼可跨项目复用的规律进化本仓库，并自动提交推送到 GitHub |

---

## 按三维形体自动匹配建模路线

不同三维形体不再硬套单一工具，详细选型与非破坏规范见 [references/modeling_routes_by_form.md](references/modeling_routes_by_form.md)：

| 三维形体与项目类型 | 推荐建模软件路线 | 源头架构 |
|---|---|---|
| 自由曲面 / 建筑缩比模型 / 复杂工业曲面 | **Rhino 原生 `.3dm`**（RhinoCommon / 按需 Grasshopper） | 单主模型持续增量（分层隔离 + `Temp/` 试算） |
| 规则机械结构件 / 精密支架壳体 / 钣金 | **参数化 B-Rep CAD**（FreeCAD / SolidWorks / Fusion / Build123d） | 尺寸链约束驱动 / 原生 `STEP` |
| GIS 地形 / 数据驱动分块 / 算法阵列 | **Python 代码几何管线**（`manifold3d` + `shapely` + `trimesh`） | `params.json` + `--only` 白名单局部重算 |
| 人物生物雕塑 / 有机肌理摆件 | **Blender `bpy` / 数字雕刻**（可与 Rhino/CAD 混合作分件配合） | 纯净雕塑层 + 独立工程配合层 |
| 空间推敲 / 家具木作 / 平面套料开料 | **SketchUp + AutoCAD（DWG/DXF）** | 体块草图 + 1:1 展开刀路 |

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
- **单项目记录层**（由 AI 在各项目根目录自动维护）：`PROJECT_RECORD.md` + `AGENTS.md` + `params.json` + `calibration_history.json` + `freeze_manifest.json` + `_changes/`。
- **品类专项层**（按需扩展）：存放特定品类的独有工艺细节（如地图、外壳、机械传动专项 Skill）。

```mermaid
flowchart LR
    S0["Stage 0: 项目分析与参考资料深挖"] --> S1["Stage 1: 技术路线选型(软件+工艺)与先图后模"]
    S1 --> S2["Stage 2: 关键参数小样标定"]
    S2 --> S3["Stage 3: 参数化建模与原子迭代"]
    S3 --> S4["Stage 4: 几何、总装视觉与工艺 DFM"]
    S4 --> S5["Stage 5: 试生产与 FAI 首件归因"]
    S5 --> S6["Stage 6: SHA-256 冻结与定稿交付"]
```

---

## 仓库目录结构

| 路径 | 用途 |
|---|---|
| [SKILL.md](SKILL.md) | 技能主入口（交互铁律、六大核心原则、七阶段门控、自然语言路由、收工自进化协议） |
| [references/modeling_routes_by_form.md](references/modeling_routes_by_form.md) | 按三维形体选建模软件路线（Rhino 单主模型 / CAD / Blender / 代码管线）与曲面/建筑门禁 |
| [references/project_record_protocol.md](references/project_record_protocol.md) | 项目记录、冻结锁、实验账本、批量拆单与多会话合流协议 |
| [references/process_fdm_desktop.md](references/process_fdm_desktop.md) | 桌面 FDM 工艺、起始公差表、朝向/切片即公差与真切片 G-code 核验 |
| [references/process_factory_3dp_cnc_sheetmetal.md](references/process_factory_3dp_cnc_sheetmetal.md) | 工艺选型表与外发 DFM（工业 3D 打印 / CNC / 钣金 / 平面切割板材 / FAI 验收） |
| [resources/PROJECT_RECORD.template.md](resources/PROJECT_RECORD.template.md) | 单项目一页总览记录模板 |
| [resources/PROJECT_AGENTS.template.md](resources/PROJECT_AGENTS.template.md) | 新项目根目录 `AGENTS.md` 常驻守门规则模板 |
| [resources/CHANGE_REQUEST.template.md](resources/CHANGE_REQUEST.template.md) | 并行「设计」会话待执行清单 `_changes/*.md` 模板 |
| [resources/params.template.json](resources/params.template.json) | 单一参数与 BOM 真源模板（含 `nominal_mm` / `measured_mm`） |
| [resources/calibration_history.template.json](resources/calibration_history.template.json) | 持久化实验账本模板（兼容桌面切片与外发工艺参数） |
| [resources/freeze_manifest.template.json](resources/freeze_manifest.template.json) | 资产级 SHA-256 固化锁清单模板 |
| [scripts/freeze_guard.py](scripts/freeze_guard.py) | 零依赖 Python 自动开局与资产冻结守门 CLI（支持二进制 STL 体积/包围盒采集） |

---

<details>
<summary><b>附录：AI Agent 自动调用的底层脚本参考（人类无需手动执行）</b></summary>

`scripts/freeze_guard.py` 仅依赖 Python 标准库，由 AI Agent 在后台自动调用：

```bash
# 新项目一键无感开局（自动替换项目名与当天日期，已存在文件默认跳过）
python <skill_dir>/scripts/freeze_guard.py bootstrap --root <project_dir> --project "<name>" [--lite] [--init-git]

# 锁定已验收成品资产（自动采集二进制 STL 三角面数、体积与包围盒）
python <skill_dir>/scripts/freeze_guard.py lock --manifest freeze_manifest.json --reason "实物试装通过" dist/*.stl

# 校验锁定资产零字节变动（可选联查 git status 与未合流 _changes/）
python <skill_dir>/scripts/freeze_guard.py verify --manifest freeze_manifest.json --check-git

# 授权修改时显式解锁并写入 unlock_log 审计日志
python <skill_dir>/scripts/freeze_guard.py unlock --manifest freeze_manifest.json --reason "V2 改模" dist/case.stl

# 查看当前锁定状态与待合流清单
python <skill_dir>/scripts/freeze_guard.py status --manifest freeze_manifest.json
```

团队需要把工作流随项目仓库版本锁定时，也可直接让 AI 通过 `git submodule add https://github.com/tinswangtao-web/3d-workflow.git .agents/skills/3d-workflow` 内嵌到项目中。

</details>

---

## License

[MIT](LICENSE) © 2026 tinswangtao-web

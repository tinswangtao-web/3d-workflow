# 3D-workflow

> Universal gate-driven physical product & 3D manufacturing Agent Skill workflow (Desktop FDM, Industrial 3DP, CNC, Sheet Metal, 2D Laser/CNC Flat-Cutting).

面向所有实体研发与制造项目的通用 **Agent Skill** 工作流（不绑定单一产品品类，也不绑定单一加工平台）。既适合个人桌面 3D 打印项目，也覆盖嘉立创及其他云制造平台的工业 3D 打印、CNC 机加工、钣金与非金属板材平面切割。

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
- **单项目记录层**（各项目根目录）：`PROJECT_RECORD.md` + `AGENTS.md` + `params.json` + `calibration_history.json` + `freeze_manifest.json` + `_changes/`。
- **品类专项层**（按需扩展）：存放特定品类的独有工艺细节（如地图、外壳、机械传动专项 Skill）。

```mermaid
flowchart LR
    S0["Stage 0: 立项与工艺选型"] --> S1["Stage 1: 调研、来料实测与先图后模"]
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
| [SKILL.md](SKILL.md) | 技能主入口（六大核心原则、七阶段门控、收工自进化协议） |
| [references/project_record_protocol.md](references/project_record_protocol.md) | 项目记录、冻结锁、实验账本、批量拆单与多会话合流协议 |
| [references/process_fdm_desktop.md](references/process_fdm_desktop.md) | 桌面 FDM 工艺、起始公差表、朝向/切片即公差与真切片 G-code 核验 |
| [references/process_factory_3dp_cnc_sheetmetal.md](references/process_factory_3dp_cnc_sheetmetal.md) | 工艺选型表与外发 DFM（工业 3D 打印 / CNC / 钣金 / 平面切割板材 / FAI 验收） |
| [resources/PROJECT_RECORD.template.md](resources/PROJECT_RECORD.template.md) | 单项目一页总览记录模板 |
| [resources/PROJECT_AGENTS.template.md](resources/PROJECT_AGENTS.template.md) | 新项目根目录 `AGENTS.md` 常驻守门规则模板 |
| [resources/CHANGE_REQUEST.template.md](resources/CHANGE_REQUEST.template.md) | 并行「设计」会话待执行清单 `_changes/*.md` 模板 |
| [resources/params.template.json](resources/params.template.json) | 单一参数与 BOM 真源模板（含 `nominal_mm` / `measured_mm`） |
| [resources/calibration_history.template.json](resources/calibration_history.template.json) | 持久化实验账本模板（兼容桌面切片与外发工艺参数） |
| [resources/freeze_manifest.template.json](resources/freeze_manifest.template.json) | 资产级 SHA-256 固化锁清单模板 |
| [scripts/freeze_guard.py](scripts/freeze_guard.py) | 零依赖 Python 资产冻结守门 CLI（支持二进制 STL 体积/包围盒采集） |

---

## 跨项目安装与复用指南

### 方式 A：全局安装（推荐，本机所有项目共享）

支持 Claude Code、Cursor、Codex、Antigravity 等 Agent 工具：

```bash
npx skills add tinswangtao-web/3d-workflow -g
```

或直接克隆到全局技能目录：

```bash
git clone https://github.com/tinswangtao-web/3d-workflow.git ~/.agents/skills/3d-workflow
```

### 方式 B：单项目内嵌（团队共享 / 版本锁定）

```bash
git submodule add https://github.com/tinswangtao-web/3d-workflow.git .agents/skills/3d-workflow
```

### 新实体项目 1 分钟开局初始化

在新项目根目录复制以下模板并按项目填写：

```bash
cp <skill_dir>/resources/PROJECT_RECORD.template.md PROJECT_RECORD.md
cp <skill_dir>/resources/PROJECT_AGENTS.template.md AGENTS.md
# 多零件或高频迭代项目按需初始化 JSON 真源与冻结锁：
cp <skill_dir>/resources/params.template.json params.json
cp <skill_dir>/resources/calibration_history.template.json calibration_history.json
cp <skill_dir>/resources/freeze_manifest.template.json freeze_manifest.json
```

---

## 冻结守门脚本 `scripts/freeze_guard.py`

纯 Python 标准库实现（无第三方依赖），支持跨平台校验任意成品文件（STL / STEP / DXF / 3MF / Gerber / 图纸等）并在二进制 STL 上自动记录三角面数、体积与包围盒：

```bash
# 初始化清单
python <skill_dir>/scripts/freeze_guard.py init --manifest freeze_manifest.json --project my-part

# 验收通过后锁定成品资产（支持通配符）
python <skill_dir>/scripts/freeze_guard.py lock --manifest freeze_manifest.json --reason "实物试装通过" dist/*.stl

# 每次改模后校验锁定资产零字节变动，并附带 git status 与 _changes/ 检查
python <skill_dir>/scripts/freeze_guard.py verify --manifest freeze_manifest.json --check-git

# 授权修改时显式解锁并自动记入 unlock_log 审计日志
python <skill_dir>/scripts/freeze_guard.py unlock --manifest freeze_manifest.json --reason "V2 改模" dist/case.stl

# 查看当前锁定状态与待合流清单
python <skill_dir>/scripts/freeze_guard.py status --manifest freeze_manifest.json
```

---

## 每日收工复盘与跨设备同步

在任意实体项目中完成阶段迭代后，可触发收工复盘：

1. 将当日具体尺寸、实测结果与明日待办沉淀回该项目的 `PROJECT_RECORD.md` 与 `calibration_history.json`。
2. 仅把**可跨项目复用**的工作模式改进合入本仓库（不写死单项目参数）。
3. 在本仓库提交并推送更新：

```bash
git -C ~/.agents/skills/3d-workflow add -A
git -C ~/.agents/skills/3d-workflow commit -m "chore: refine workflow checklist"
git -C ~/.agents/skills/3d-workflow push
```

其他设备或团队成员执行 `git pull` 即可同步最新工作流。

---

## License

[MIT](LICENSE) © 2026 tinswangtao-web

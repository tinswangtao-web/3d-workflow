# 项目记录、冻结锁与防失忆协议

用于把任意实体项目的“哪些已确定、哪些已定稿、哪些待实测、哪些暂存待改”落盘为清晰真源，根治跨会话失忆、误改已确认项、一刀切回退与顾头不顾尾。

---

## 1. 每个项目的记录文档体系

空白项目由 Agent 建档。已有项目先定位原生主模、项目记录和参数源，沿用现有结构，例如 README 兼作项目记录。按缺口补充，避免自动覆盖或维护两套相同信息。以下命令用于新项目。

```text
python <skill_dir>/scripts/freeze_guard.py bootstrap --root <project_dir> --project "<name>"
```

`--lite` 只生成两份 Markdown。默认跳过现有文件，`--force` 只覆盖 Markdown，须先核实内容与授权。JSON 初始为空值或空集合。旧模板中的示例配件、测试结果和冻结项须核对原始证据，不能当成实测，也不要自动删除历史记录。

| 文件 | 面向谁 | 核心作用 |
|---|---|---|
| `PROJECT_RECORD.md` | 人眼（一页总览） | 记录目标、选定工艺/平台、外设约束、已确定/已冻结项、待实测项、跨会话暂存待改池与定稿交付清单（模板见 [../resources/PROJECT_RECORD.template.md](../resources/PROJECT_RECORD.template.md)） |
| `AGENTS.md`（推荐） | AI 会话（常驻规则） | 挂载默认「设计」角色、冻结锁与待实测隔离、外购件实测口径与批处理原子化常驻约束（模板见 [../resources/PROJECT_AGENTS.template.md](../resources/PROJECT_AGENTS.template.md)） |
| `params.json` | 参数化脚本 / BOM | 代码路线的参数源。单主模由 CAD 管几何，只另存必要的工艺、配件和外部参数（见 [模板](../resources/params.template.json)） |
| `calibration_history.json` | 实验追溯（只增不删） | 持久化记录每轮试打/打样的几何参数、工艺参数、实测结论与根因；清理旧版本目录时绝不删账本（模板见 [../resources/calibration_history.template.json](../resources/calibration_history.template.json)） |
| `freeze_manifest.json` | 自动化守门脚本 | 锁定已定稿/已确认成品文件（STL / STEP / DXF / 3MF / Gerber 等）的 SHA-256 哈希与关键度量（如体积、包围盒）（模板见 [../resources/freeze_manifest.template.json](../resources/freeze_manifest.template.json)） |
| `_changes/*.md` | 并行「设计」会话 → 唯一「执行」会话 | 一会话一文件的独立待执行清单（模板见 [../resources/CHANGE_REQUEST.template.md](../resources/CHANGE_REQUEST.template.md)），从物理上避免多会话同时抢写总文档；合入后移至 `_changes/merged/` |

### 核心 JSON 字段约定

- **`params.json`**：外购件（`buy`）同时保留 `nominal_mm`（标称值）与卡尺实测 `measured_mm`（及测量方式 `measurement_method`），配合孔深/槽宽一律基于实测值设计。
- **`calibration_history.json`**：`entries` 每条记录含 `id`、`date`、`version`、`feature`、`process_or_hardware`、`material`、`slicer_or_process_params`、`geometry_params`、`verdict`、`frozen`、`root_cause` 和 `notes`。在 `frozen_parameters` 以特征名记录 `source_entry`、`reason` 和 `snapshot`，关联已确认的实测结果。未知值留空。
- **`freeze_manifest.json`**：每项锁定资产记录 `sha256`、`size_bytes`、`locked_at` 与 `reason`；二进制 STL 自动附带 `triangles`、`vol_mm3`、`bbox_mm`；解锁操作须记录进 `unlock_log`。

### 实验账本 `verdict` 状态枚举

- `CONFIRMED_OK`：实测合格（用户确认后将 `frozen` 置为 `true` 并写入快照）
- `PENDING_PHYSICAL_TEST`：正在打样/待实物验证（**隔离保护：无关改动严禁触碰**）
- `APPROVED_PENDING_BATCH_APPLY`：用户已拍板方案，暂缓改模、等待合并执行
- `TOO_LOOSE` / `TOO_TIGHT` / `DEFECT`：实测不合格或存在明确缺陷，必须记录 `root_cause`
- `SUPERSEDED` / `SUPERSEDED_HAS_DEFECT`：已被新方案替代（保留作历史对照，含缺陷的旧方案严禁退回）

---

## 2. 五条防失忆铁律

1. **冻结保护（Frozen Lock）**：`frozen == true` 的参数及 `freeze_manifest.json` 中的锁定资产，未经用户明确点名修改，保持 **0 字节变动**。用户已手工指定并锁定的参数覆盖值（`pinned` / `frozen`）优先级一律高于代码默认值，严禁在重构脚本或批量更新时静默还原为代码默认参数。
2. **增量延续（Delta-Only Evolution）**：优化任何配合或参数前，先读取最近一次实测基线，显式列出 `基线 → 新值` diff 与预期物理影响；禁止跳过小样标定直接整族替换已定档结构。
3. **禁止开倒车式回退（No Regressive Revert）**：新优化出现副作用时，保留优化意图并在当前方向做正向参数补偿或定向标定；严禁为了掩盖副作用一刀切退回已有已知缺陷的旧方案。
4. **工艺参数即公差（Process Settings Are Tolerances）**：耗材牌号、层高、墙圈、墙序、象脚补偿、接缝模式，以及外发加工的表面处理（阳极氧化/喷砂/电镀/染色）、公差等级与后处理变化，一律视同 CAD 公差变更，写入账本并经确认/标定。
5. **清理不删账本（Preserve Ledger on Cleanup）**：整理或删除历史大文件目录前，先把定档结论与教训沉淀进 `PROJECT_RECORD.md` 与 `calibration_history.json`，再清理二进制文件。

---

## 3. 分开核查交付资产、修改范围和造型

1. **交付资产**。从项目根运行 `python <skill_dir>/scripts/freeze_guard.py` 加以下子命令。使用 `--root` 时相对清单和资产路径都相对该目录。
   - `init` 只创建空清单。首次锁定前核对交付列表、验收记录与实际文件。`lock --reason "实物验收通过" dist/case.stl` 遇到已锁路径会拒绝整批。获授权后先 `unlock --reason "修改接口" dist/case.stl`，复验合格再锁。写入期间使用清单同名的 `.lock` 文件。遇到遗留锁，先查进程和文件状态，禁止直接抢写。
   - `verify` 比较已登记文件。另对照预期交付清单和版本历史，检查漏锁、清单被改或资产被漏删。空清单默认失败，开发阶段可用 `verify --allow-empty` 返回 SKIP。无清单且从未冻结时记录“尚未冻结”。已有清单丢失必须查明原因。
   - `verify --check-git` 用于要求干净工作区的检查点。Git 不可用、存在已暂存或未暂存修改、未跟踪文件、待处理的 `_changes/*.md` 均会失败。合流途中预期有改动，改用普通 `verify` 加逐项核对差异、待办和锁。Git 无法检查被忽略的模型和未保存的窗口。
2. **范围**。修改前记录源文件哈希、对象 ID、允许修改的局部特征、保留截面及接口。代码管线比较非目标成品和目标内部变化区域。原生主模按稳定 ID 比较所有对象集合、几何、属性、块定义及实例变换，检查图层和命名视图。拆并记录新旧映射。整文件哈希用于识别基线。对象记录一致也须核查外部依赖，变动对象内部另查非目标区域。
3. **造型**。按问题选择相同投影、剖面、反射线、装配视角或局部近景。45° 仅在能清晰显示变化时使用。记录取样位置、数量、容差与实测偏差，不把抽查结果写成全域零位移。详见 [建筑与曲面验收](modeling_routes_by_form.md)。

**发版前附加守门（Limits & Verify）**：涉及核心可调参数结构修改或发版前，补充执行两项自动化检查：（a）**参数边界压测（Limits）**——验证核心参数 min/max 组合不引发倒角/布尔报错；（b）**导出文件回读复核（Verify）**——重新读回导出的 STEP / STL / 3MF / DXF 校验闭合性、单位与包围盒/体积一致性。

---

## 4. 对外批处理、对内原子化

当用户审图后一次性提出多个问题时：

1. **批量接单**：一次接收 `#1 ~ #N` 全部意见（建议附截图或大致部位）。
2. **拆单锁白名单**：在内部逐项列出允许变动的文件/零件与特征区域；白名单外全部保持只读。
3. **逐项执行**：按建模路线局部替换或重算，完成第 3 节检查，按仓库约定小步提交本轮改动。
4. **汇总**：列出变更、依据、未验证项和失效产物。单主模直接审阅，生成管线按需合并检查。确认设计特征时记录保护范围，交付文件通过验收后再锁定。

---

## 5. 多会话并行与「设计 / 执行」合流协议

### 5.1 双角色边界（严格二分，默认 = 设计）

除**正式主线产物的落盘修改与下游正式派生**归「执行」角色外，其余所有调研、考证、路线规划、方案图、`Temp/` 候选试算、独立小样标定与问题诊断**全部归「设计」角色**：

- **「设计」角色（默认，允许任意多开并行）**：负责参考考证（`References/`）、物理计算、出对比图/方案图、`Temp/` 候选副本试算，以及在**独立隔离目录**（如 `XX_xxx测试小样/`）制作测试小样；**严禁直接修改任何正式主线产物**——包括**唯一正式主模型（`.3dm` / `.FCStd` / `.blend`）**、主 `params.json`、主产建模脚本、正式成品 STL/STEP/DXF、主产 3MF 与正式工程图/BOM（唯一例外是空白新项目首次 `bootstrap` 建档）。并行或延期方案拍板后，仅在 `_changes/` 下新建或更新**自己专属的待执行清单**（标记 `status: APPROVED`，附实测结论与 `params_delta`）。
- **「执行」角色（同一仓库同一时间仅允许 1 个）**：由用户明确下令进入（如“正式改模吧 / 按执行角色把待执行清单合入正式产物”——既可以是单独的合流会话，也可以在用户明确要求写回后同窗口切换），**专门负责**改写正式主线产物、按阶段验证、标记失效或更新相关下游与项目记录，并在验收后调用 `freeze_guard.py lock` 固化正式资产。

### 5.2 动写前 1 秒防撞自检 & 双写红线

- 写前查 `git status -sb`、待办与实际模型。识别自己预期的改动，保留他人改动。有重叠或归属不明时暂停冲突部分。各会话候选路径互相隔离，单一执行会话写回正式模型。
- 若确需两个会话同时改代码：改动目录完全无交集（如独立小样目录 vs 纯包装文档）可在声明独占目录后并行；凡同时触碰正式主线代码，**必须先有干净基线 `git commit`，并用 `git branch` / `git worktree` 物理隔离**，禁止同一工作区并发改主线。

### 5.3 「执行」角色 5 步合流协议（重型下游只跑 1 次）

1. **锁基线**：记录文件时间和 SHA-256、未保存状态及锁。核对已冻结资产，禁止把他人改动一并提交。
2. **核对依赖**：检查所有待办，只合入本轮授权的直接任务或 `APPROVED` 项。基线变化时从最新文件重验。参数冲突或关键小样未定时暂停相关项。
3. **按拓扑依赖排序**：`总体尺寸/外框 → 通用配合与五金参数 → 局部几何修整 → 工艺/切片配置`。
4. **逐单验证**：执行第 3 节核查，写回前再次检查原件与已验候选的哈希和文件锁。按约定提交，已完成的清单标记 `MERGED` 并移入 `_changes/merged/`。
5. **按阶段收敛**：造型阶段更新项目记录，将相关旧网格、窗表、支撑、切片、CAM、图纸及 BOM 标为 `STALE`。试制按需派生。正式交付统一刷新受影响的下游，回读导出文件，核对工艺及验收状态。

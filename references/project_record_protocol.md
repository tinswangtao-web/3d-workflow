# 项目记录、冻结锁与防失忆协议

用于把任意实体项目的“哪些已确定、哪些已定稿、哪些待实测、哪些暂存待改”落盘为清晰真源，根治跨会话失忆、误改已确认项、一刀切回退与顾头不顾尾。

---

## 1. 每个项目的记录文档体系

以下全部文档与 JSON 真源均由 Agent 在立项或迭代中**自动创建与维护**，无需用户手动复制或编辑。新项目开局时，Agent 直接运行：

```text
python <skill_dir>/scripts/freeze_guard.py bootstrap --root <project_dir> --project "<name>"
```

即可一键生成填好项目名与当天日期的全套文件及 `_changes/` 目录（极简小单件加 `--lite`；已有文件默认跳过不覆盖）。按项目复杂度渐进配置：

| 文件 | 面向谁 | 核心作用 |
|---|---|---|
| `PROJECT_RECORD.md` | 人眼（一页总览） | 记录目标、选定工艺/平台、外设约束、已确定/已冻结项、待实测项、跨会话暂存待改池与定稿交付清单（模板见 [../resources/PROJECT_RECORD.template.md](../resources/PROJECT_RECORD.template.md)） |
| `AGENTS.md`（推荐） | AI 会话（常驻规则） | 挂载默认「设计」角色、冻结锁与待实测隔离、外购件实测口径与批处理原子化常驻约束（模板见 [../resources/PROJECT_AGENTS.template.md](../resources/PROJECT_AGENTS.template.md)） |
| `params.json` | 脚本 / 图纸 / 文档 | 单一参数与 BOM 真源，所有建模、打包、出图与说明全部从中读取，禁止硬编码（模板见 [../resources/params.template.json](../resources/params.template.json)） |
| `calibration_history.json` | 实验追溯（只增不删） | 持久化记录每轮试打/打样的几何参数、工艺参数、实测结论与根因；清理旧版本目录时绝不删账本（模板见 [../resources/calibration_history.template.json](../resources/calibration_history.template.json)） |
| `freeze_manifest.json` | 自动化守门脚本 | 锁定已定稿/已确认成品文件（STL / STEP / DXF / 3MF / Gerber 等）的 SHA-256 哈希与关键度量（如体积、包围盒）（模板见 [../resources/freeze_manifest.template.json](../resources/freeze_manifest.template.json)） |
| `_changes/*.md` | 并行「设计」会话 → 唯一「执行」会话 | 一会话一文件的独立待执行清单（模板见 [../resources/CHANGE_REQUEST.template.md](../resources/CHANGE_REQUEST.template.md)），从物理上避免多会话同时抢写总文档；合入后移至 `_changes/merged/` |

### 核心 JSON 字段约定

- **`params.json`**：外购件（`buy`）同时保留 `nominal_mm`（标称值）与卡尺实测 `measured_mm`（及测量方式 `measurement_method`），配合孔深/槽宽一律基于实测值设计。
- **`calibration_history.json`**：每条记录的 `slicer_or_process_params` 同时兼容桌面 FDM 切片参数（`layer_height`、`wall_loops`、`seam_slope_type` 等）与外发加工工艺参数（材料牌号、表面处理、公差等级等）。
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

## 3. 守门检查三件套（每次改模必跑）

1. **冻结资产零字节变动**：校验 `freeze_manifest.json` 中所有锁定文件的 SHA-256 与清单完全一致，改动 1 字节即拦截报错。可用内置零依赖脚本执行：
   - 锁定资产：`python <skill_dir>/scripts/freeze_guard.py lock --manifest freeze_manifest.json --reason "实物验收通过" <files...>`
   - 校验零变动与工作区防撞：`python <skill_dir>/scripts/freeze_guard.py verify --manifest freeze_manifest.json --check-git`
2. **改动零件 3D Diff 范围核查**：对白名单内允许修改的零件做新旧三维差分（体积差、变化区域包围盒），确认**非目标区域最大位移 = 0.000 mm**。
3. **改动部位 45° 近景对比图**：不唯 `is_watertight` / `0 干涉` 论；对每个改动点自动输出改前 vs 改后 45° 局部近景对比图并先做视觉自检。

**发版前附加守门（Limits & Verify）**：涉及核心可调参数结构修改或发版前，补充执行两项自动化检查：（a）**参数边界压测（Limits）**——验证核心参数 min/max 组合不引发倒角/布尔报错；（b）**导出文件回读复核（Verify）**——重新读回导出的 STEP / STL / 3MF / DXF 校验闭合性、单位与包围盒/体积一致性。

---

## 4. 对外批处理、对内原子化

当用户审图后一次性提出多个问题时：

1. **批量接单**：一次接收 `#1 ~ #N` 全部意见（建议附截图或大致部位）。
2. **拆单锁白名单**：在内部逐项列出允许变动的文件/零件与特征区域；白名单外全部保持只读。
3. **原子施工 + 小步提交**：逐项用 `--only <target>` 等局部重算方式施工 → 跑守门检查三件套 → 通过即独立 `git commit`，避免混提交难回滚。
4. **统一交卷 + 选择性固化**：一次性交付 `#1 ~ #N` 汇总表、逐项近景对比图及同步更新的合并总装检查模型；用户确认通过项后，立即写入 `freeze_manifest.json` 与 `PROJECT_RECORD.md` 锁死。

---

## 5. 多会话并行与「设计 / 执行」合流协议

### 5.1 双角色边界（严格二分，默认 = 设计）

除**正式主线产物的落盘修改与下游正式派生**归「执行」角色外，其余所有调研、考证、路线规划、方案图、`Temp/` 候选试算、独立小样标定与问题诊断**全部归「设计」角色**：

- **「设计」角色（默认，允许任意多开并行）**：负责参考考证（`References/`）、物理计算、出对比图/方案图、`Temp/` 候选副本试算，以及在**独立隔离目录**（如 `XX_xxx测试小样/`）制作测试小样；**严禁直接修改任何正式主线产物**——包括**唯一正式主模型（`.3dm` / `.FCStd` / `.blend`）**、主 `params.json`、主产建模脚本、正式成品 STL/STEP/DXF、主产 3MF 与正式工程图/BOM（唯一例外是空白新项目首次 `bootstrap` 建档）。方案拍板后，仅在 `_changes/` 下新建或更新**自己专属的待执行清单**（标记 `status: APPROVED`，附实测结论与 `params_delta`）。
- **「执行」角色（同一仓库同一时间仅允许 1 个）**：由用户明确下令进入（如“正式改模吧 / 按执行角色把待执行清单合入正式产物”——既可以是单独的合流会话，也可以是单窗口对话中用户拍板后同窗口切换），**专门负责**改写正式主线产物、跑全套守门与重算、统一刷新下游与总账，并在验收后调用 `freeze_guard.py lock` 固化正式资产。

### 5.2 动写前 1 秒防撞自检 & 双写红线

- 任何会话在落盘写入前先查 `git status -sb` 与 `_changes/`；若发现其他会话遗留的未提交改动或同区域进行中的变更，必须先停下提示用户确认，严禁静默覆盖。
- 若确需两个会话同时改代码：改动目录完全无交集（如独立小样目录 vs 纯包装文档）可在声明独占目录后并行；凡同时触碰正式主线代码，**必须先有干净基线 `git commit`，并用 `git branch` / `git worktree` 物理隔离**，禁止同一工作区并发改主线。

### 5.3 「执行」角色 5 步合流协议（重型下游只跑 1 次）

1. **锁基线**：核对工作区干净或先打基线 `git commit`，校验 `freeze_manifest.json` 冻结锁。
2. **扫箱与交叉耦合审计**：读取 `_changes/` 下全部 `APPROVED` 待执行清单，输出**「跨单耦合冲突表」**，发现参数打架或前置小样未定档时先请用户拍板。
3. **按拓扑依赖排序**：`总体尺寸/外框 → 通用配合与五金参数 → 局部几何修整 → 工艺/切片配置`。
4. **逐单原子落地 + 守门**：每合完 1 张清单 → 跑守门检查三件套 + `Limits` 边界压测 → 独立 `git commit` → 将该清单标记 `MERGED`（写明 commit 号）并归档进 `_changes/merged/`。
5. **统一收敛重型下游**：全部几何清单合完后，**统一执行 1 次**合并总装检查模型导出、全量 `Verify` 回读复核、真切片 G-code / 工艺 DFM 核验、工程图与 BOM 刷新，并同步更新 `PROJECT_RECORD.md` 与 `calibration_history.json` 一次性交付审图。

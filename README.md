# OpenAlex 科研分析平台

**全球高被引学者的机构隶属与空间流动轨迹重建** — 数据基建 · 政策研究 · AI 科研工具平台

> **项目定义**：本仓库是「OpenAlex 科研分析平台」的工程与研究归档。平台由**科学家空间流动数据库**（合同标的研究子系统）、实验数据分析、文献管理、论文写作与本地化部署构成；「科学家空间流动数据库」是其中负责数据与证据地基的子系统，在合同与交付文档中沿用其正式名称。

> **项目状态**：第一期方法可行性验证（Proof of Concept）已完成；1,000 人试跑已全量抓取并完成落库，队列筛选、外部出生国证据核查与 DID（含聚类稳健 SE）均已跑通。**第二期 Demo 已完成并发布在线**（深色主题，`web/platform.html`，见「在线演示」与「第二期建设进度」章节），提供统计分析、空间可视化、DID、队列证据、文献管理、本地软件协同与**客户交付维度（26 个工作表逐项对齐）**；全部基于 1,000 人试跑快照，不代表全量交付。**5,000 人扩容跑批自 2026-12-13 起以每日自动续跑方式推进**（截至 12-13 08:25 完成 346 / 5,000，详见「5,000 人扩容跑批」章节）；10.5 万 / 20 万全量跑批仍未启动，跨库文献检索、第三期论文写作与第四期本地化部署尚未实施。

## 目录

- [项目背景](#项目背景)
- [核心方法](#核心方法)
- [目录结构](#目录结构)
- [数据资产](#数据资产)
- [技术架构](#技术架构)
- [快速开始](#快速开始)
- [项目状态](#项目状态)
- [在线演示](#在线演示)
- [第二期建设进度](#第二期建设进度2026-11-23)
- [文档分发边界](#文档分发边界)
- [技术栈](#技术栈)

## 项目背景

这是一个甲方委托、分四期付款的研究项目。终点不只是建库，而是一个科研政策问题：

1. 建立全球高被引科学家的历年机构迁移轨迹库；
2. 从中筛出「中国出生、现居美国」的学者；
3. 用双重差分（DID）检验 2017–2018 中美科技战对在美学者流动的影响；
4. 把整套能力做成科研 Agent 平台：AI 统计、地图/热力/流线可视化、调度本地 SPSS/Stata/ArcGIS、文献管理、论文写作，最终本地化部署交付。

数据源以 **OpenAlex** 为核心，辅以 **ROR**（机构标准化）、**ORCID**（身份消歧）、**Crossref**（履历佐证）。原始样本来自 Elsevier 2017 高被引名单，共 **105,026** 名学者（Excel 表 105,027 行含 1 行表头）。

**分期范围（据原始《（需求清单）.doc》确认）**：项目分四期付款。第一期＝数据获取、清洗、校正与多源验证（已完成 1,000 人 POC）；**第二期＝实验数据分析板块**（智能统计分析；专题地图/热力图/流线图/三维可视化；调度 SPSS/Stata/ArcGIS；DID 检验）＋**文献板块**（跨库语义检索、题录格式生成与转换、云盘式存储/分类/即时调用）；第三期＝论文写作（智能写作、结构辅助、Humanizer 去机器化）；第四期＝本地化部署与独立运行。此前「按合同约定属后续期次」的笼统表述已据此细化。

## 核心方法

技术内核是一套 **C1–C5 事件引擎**，专门解决「论文署名变化 ≠ 真实职业迁移」这个难题：

| 事件 | 含义 | 处理 |
|------|------|------|
| **C1** | 国内换机构 | 机构变、国家不变 |
| **C2** | 跨国迁移 | 优先级高于 C1，同年 C1 被抑制，避免重复计数 |
| **C3** | 新增次级国家 | 兼职/多重隶属 |
| **C4** | 原主国降级为次级并持续 | pending → confirmed / not_sustained 三态 |
| **C5** | 机构改名但 ID 不变 | 排除伪迁移，不生成事件 |

主机构与主国家**分别独立按年度众数计算**，允许并列不强选；明确禁止用 LOCF 填充年充当事件证据。候选事件需过三道自动验证（连续两年主导、署名占比 ≥ 60%、累计 ≥ 3 篇），再查官方 CV / ORCID 履历，允许论文年与履历年 ±2 年偏差并以履历为准，最终授予 Confirmed / Probable / Possible / Rejected 证据等级。汇总为 **D/I/S 三维 → M1–M8 八类学者**。

A/B 双轨设计：A 为基线（60% 阈值），B 为敏感性实验（50%/70%），**独立重算、不覆盖 A**。

## 目录结构

```
OpenAlex/
├── reference/                        # 甲方原始资料与样本数据（只读参考）
│   ├── （需求清单）.doc
│   ├── 科学家空间流动数据库建立操作1030.docx
│   ├── Table-S1-career-2017.xlsx
│   ├── 1030版_新三学者基线与增量对照数据.xlsx
│   ├── 1030版测试报告.pdf
│   ├── 1030版满足度说明.pdf
│   └── 1030版逐人轨迹核查报告.pdf
├── design/                           # 数据库设计与原型部署
│   ├── 关系库+AGE_图模式设计.md
│   ├── schema.sql
│   ├── 三人小样_seed.sql / 三人小样_AGE投影.sql
│   ├── api_request_seed.sql / api_request_crossref_seed.sql   # 64 基线 + 156 Crossref 留痕
│   ├── event_evidence_seed.sql / rule_test_seed.sql           # 30 事件证据 + 19 规则测试
│   ├── class_rule_85_seed.sql / cohort_did_seed.sql
│   ├── external_evidence_seed.sql / did_robust_seed.sql
│   ├── verify_poc.sql                    # 导入后可执行的一致性/完整性核对
│   ├── 三人小样原型_部署文档.md
│   └── 三人小样原型_部署文档_Docker_WSL版.md
├── pipeline/                         # 全量跑批、落库与分析层（WP0–WP16）
│   ├── README.md                         # key/额度、环境、工作包总览、运行顺序、实机结果
│   ├── config.py                         # 环境变量/路径/限速
│   ├── oa_client.py                      # 认证、限速、429 额度保护、请求留痕
│   ├── wp0_import.py                     # WP0：105,026 人名单 + 1,000 人子集
│   ├── wp12_fetch.py                     # WP1+WP2：作者检索 + 作品抓取（断点续跑）
│   ├── wp3_import_works.py               # WP3：作品去重导入 work（865,111 篇）
│   ├── wp4_analyze_candidates.py         # WP4a：候选信号分析
│   ├── wp4_disambiguate.py               # WP4b：消歧分级 A/B/HOLD/DUP
│   ├── wp4_load_decisions.py             # WP4c：定案幂等落库
│   ├── wp5_import_authorship.py          # WP5：署名落库（846,012 条）
│   ├── wp6_extract_institutions.py       # WP6：从 works 抽机构/ROR/别名
│   ├── wp7_load_institutions.py          # WP7：国家/机构/ROR 入库
│   ├── wp8_backfill_institution.py       # WP8：回填 matched_institution_id
│   ├── wp9_build_panel.py                # WP9：年度面板 + 机构占比
│   ├── wp10_event_engine.py              # WP10：C1–C5 事件 + 三指标证据
│   ├── wp11_classify.py                  # WP11：D/I/S → M1–M8 分类 + 三类次数视图
│   ├── wp13_cohort_screen.py             # WP13：中国背景候选队列 + 逐信号证据
│   ├── wp14_did.py                       # WP14：2018 DID 面板、估计与 CSV 导出（v2 外部证据口径）
│   ├── wp15_external_evidence.py          # WP15：外部出生国证据（公开来源逐条留痕）+ 定案
│   ├── wp16_did_robust.py                 # WP16：学者层聚类稳健 SE + 平行趋势联合 F 检验
│   ├── dbutil.py                         # psql 封装（检查退出码）
│   ├── cohort_rules.py                   # 队列筛选纯规则（姓名拼音/机构署名/在美面板）
│   ├── external_evidence_rules.py        # 外部证据分级与 verdict 纯规则
│   ├── external_evidence_seed.py         # 7 人公开来源证据种子（URL + 原文摘录）
│   ├── did_stats.py                      # OLS + 聚类稳健 SE + Wald F（纯标准库）
│   ├── tests/                            # 55 项 unittest 回归测试（不访问 API/DB）
│   │   ├── test_pipeline_safety.py       # P0 静默丢数（7）
│   │   ├── test_wp11_classification.py   # 8.5 分类口径（6）
│   │   ├── test_cohort_did.py            # 队列与 DID（14）
│   │   ├── test_external_evidence.py     # 证据分级与 7 人定案（15）
│   │   └── test_did_stats.py             # 聚类 SE/F 数值（13）
│   ├── export_requests_sql.py            # 请求留痕导入数据库
│   ├── export_platform_snapshot.py       # 第二期：导出平台聚合快照 → web/data/snapshot.*
│   ├── export_client_workbook.py         # 按客户认可的 26-sheet 结构反向导出交付工作簿
│   ├── export_local_tools.py             # 第二期：导出 SPSS/Stata/ArcGIS 数据与脚本模板
│   └── data/batch_001/                   # 试跑产物（gitignored，不上传）
├── web/                              # 纯前端页面
│   ├── index.html                        # 学者作品自助抓取网站（独立工具，已上线）
│   ├── roster.txt                        # 预置名单（105,026 人，一行一姓名）
│   ├── platform.html                     # 第二期科研分析平台 Demo（可 file:// 打开）
│   ├── data/snapshot.{js,json}           # 平台只读聚合快照
│   ├── data/workbook.{js,json}           # 26-sheet 交付维度索引（含逐表预览）
│   └── download/*.xlsx                   # 两份客户认可结构的 Excel 交付工作簿
├── deliver/                          # 本地软件协同数据与旧自助抓取遗留
│   ├── local_tools/                      # 第二期：CSV + run_spss.sps / run_stata.do / arcgis_publish.py
│   ├── fetch_service.py / self_serve.html / wp12_fetch.py  # 旧本地抓取方案（保留存档，线上以 web/ 为准）
│   └── requirements.txt                  # 旧本地方案依赖（flask/requests/openpyxl）
└── output/                           # 分析与交付物（见「文档分发边界」章节）
    ├── client_workbook/                  # ✅ 对外：客户认可维度的交付工作簿 + 落地说明
    │   ├── 新三学者基线与增量对照数据_数据库复现版.xlsx   # 三人小样，可逐格核对
    │   ├── 学者流动分析成果_1000人试跑版.xlsx             # 同结构，1,000 人放大成果
    │   └── 维度落地说明.md                                # 26 sheet → 数据库表映射与口径
    └── openalex_audit_20261121/
        ├── 第一期交付说明与待确认事项.md      # 对外文档源稿
        ├── 数据维度说明_致委托方.md           # 对外文档源稿（维度关系澄清）
        ├── stage2/第一期交付说明.html         # 对外 docx 的母版
        ├── stage2/数据维度说明.html           # 对外 docx 的母版
        ├── stage3/第一期交付说明与待确认事项.docx             # ✅ 对外，发这份
        ├── stage3/数据维度说明_致委托方.docx                   # ✅ 对外，发这份
        └── internal/                          # ⚠️ 内部底稿，物理隔离，勿整包外发
            ├── organized_draft.md / materials_digest.md
            ├── formatted-验收质疑清单.html
            └── 验收质疑清单.docx
```

## 数据资产

| 文件 | 内容 |
|------|------|
| `Table-S1-career-2017.xlsx` | Elsevier 2017 高被引名单：105,026 名学者（Career 表 105,027 行含 1 行表头）× 42 列，含排名、引用、h 指数、学科等；Key 表为 43 字段说明 |
| `1030版_新三学者基线与增量对照数据.xlsx` | 25 个工作表，仅对 3 名学者跑通全链路；含身份映射、年度面板、事件审计、证据卡、请求日志与逐人轨迹矩阵 |
| 三份 1030 版 PDF 报告 | 测试报告、满足度说明、逐人轨迹核查报告；结论均带「结果与证据边界」声明 |

## 技术架构

**关系库为唯一真相源，AGE 图是可丢弃的派生投影**：

- **PostgreSQL + PostGIS**：`schema.sql` 25 张表 + WP15/WP16 增量 4 张（外部出生证据、定案、稳健 DID 估计与逐年效应）覆盖身份、作品署名、机构地理、年度面板、事件证据分类、队列/DID 与请求日志。同一 schema 已导入两处——AGE 图容器（PG16）与原生落库（PG17:5432，承载 1,000 人试跑）。`rule_version` 进入事件/分类表唯一约束，A 轨以触发器锁定不可变。
- **Apache AGE**：目标模式为 7 类节点 / 14 种边；三人小样投影实际实现 5 类节点 / 9 种边（暂不含 `Work`/`Alias` 节点及 `AUTHORED`/`SIGNED_AT`/`RENAMED_TO`/`IN_COHORT` 边）。时间作为 `AFFILIATED` 边属性、规则版本作版本属性。图随时可重建，不影响原始数据。
- **分工**：统计判定（众数、占比、C2 抑制、阈值敏感性）全在 SQL；迁移轨迹、改名链、合作网络等路径查询走图；DID 回归用纯标准库 OLS + 聚类稳健 SE（`did_stats.py`）实现并导出可读 CSV，不依赖 pandas/statsmodels。

## 快速开始

三人小样原型已备好可执行的建表、种子与图投影脚本。Docker + WSL 环境：

```bash
# 旧 tag PG16_latest 已失效；直连 Docker Hub 超时可用镜像站
docker pull docker.1ms.run/apache/age:release_PG16_1.6.0
docker tag docker.1ms.run/apache/age:release_PG16_1.6.0 apache/age:release_PG16_1.6.0

export OPENALEX_DB_PASSWORD='<请设置强密码>'
docker run -d --name openalex-pg -e POSTGRES_PASSWORD="$OPENALEX_DB_PASSWORD" \
  -e POSTGRES_DB=openalex -p 5433:5432 apache/age:release_PG16_1.6.0

# AGE 官方镜像不含 PostGIS；schema.sql 用到 GEOGRAPHY，需补装兼容版本
docker exec openalex-pg bash -lc 'sed -i "s|http://deb.debian.org/debian|http://mirrors.aliyun.com/debian|g; s|http://deb.debian.org/debian-security|http://mirrors.aliyun.com/debian-security|g" /etc/apt/sources.list.d/debian.sources && apt-get update -y && DEBIAN_FRONTEND=noninteractive apt-get install -y postgresql-16-postgis-3=3.6.4+dfsg-2.pgdg13+1 postgresql-16-postgis-3-scripts=3.6.4+dfsg-2.pgdg13+1'
docker exec -e PGPASSWORD="$OPENALEX_DB_PASSWORD" openalex-pg psql -U postgres -d openalex -c 'CREATE EXTENSION IF NOT EXISTS age; CREATE EXTENSION IF NOT EXISTS postgis;'

docker cp design/schema.sql               openalex-pg:/tmp/schema.sql
docker cp design/三人小样_seed.sql          openalex-pg:/tmp/seed.sql
docker cp design/三人小样_AGE投影.sql        openalex-pg:/tmp/graph.sql
docker cp design/verify_poc.sql            openalex-pg:/tmp/verify.sql
docker cp design/api_request_seed.sql      openalex-pg:/tmp/api_seed.sql
docker cp design/api_request_crossref_seed.sql openalex-pg:/tmp/crossref_seed.sql
docker cp design/event_evidence_seed.sql  openalex-pg:/tmp/ee_seed.sql
docker cp design/rule_test_seed.sql       openalex-pg:/tmp/rt_seed.sql

docker exec -e PGPASSWORD="$OPENALEX_DB_PASSWORD" openalex-pg psql -U postgres -d openalex -v ON_ERROR_STOP=1 -f /tmp/schema.sql
docker exec -e PGPASSWORD="$OPENALEX_DB_PASSWORD" openalex-pg psql -U postgres -d openalex -v ON_ERROR_STOP=1 -f /tmp/seed.sql
docker exec -e PGPASSWORD="$OPENALEX_DB_PASSWORD" openalex-pg psql -U postgres -d openalex -v ON_ERROR_STOP=1 -f /tmp/graph.sql
docker exec -e PGPASSWORD="$OPENALEX_DB_PASSWORD" openalex-pg psql -U postgres -d openalex -v ON_ERROR_STOP=1 -f /tmp/api_seed.sql
docker exec -e PGPASSWORD="$OPENALEX_DB_PASSWORD" openalex-pg psql -U postgres -d openalex -v ON_ERROR_STOP=1 -f /tmp/crossref_seed.sql
docker exec -e PGPASSWORD="$OPENALEX_DB_PASSWORD" openalex-pg psql -U postgres -d openalex -v ON_ERROR_STOP=1 -f /tmp/ee_seed.sql
docker exec -e PGPASSWORD="$OPENALEX_DB_PASSWORD" openalex-pg psql -U postgres -d openalex -v ON_ERROR_STOP=1 -f /tmp/rt_seed.sql
docker exec -e PGPASSWORD="$OPENALEX_DB_PASSWORD" openalex-pg psql -U postgres -d openalex -v ON_ERROR_STOP=1 -f /tmp/verify.sql
```

导入后种子数据为：3 条原始名单行 / 3 学者 / 11 机构 / 139 年度面板 / 126 署名占比 / 6 条迁移事件 / 4 条外部履历 / 9 条分类结果 / 30 条事件证据 / 19 项规则测试 / 220 条 API 请求日志（64 基线 + 156 Crossref 补查）。跑 `三人小样原型_部署文档_Docker_WSL版.md` 第 7.1 节的 V1–V5 图查询，应看到 Newman 的完整轨迹与三人分类现状。

## 项目状态

**已完成**：

- 三人小样的全链路验证（身份匹配 → 抓取留痕 → 机构标准化 → 年度面板 → C1–C5 事件 → 履历佐证 → 轨迹矩阵）。原始 Excel 中的留痕数据现已全部迁入 SQL：`api_request` 220 条（64 基线 + 156 Crossref 补查）、`event_evidence` 30 条（6 事件 × 5 判据）、`rule_test` 19 项（全部 passed）。三张留痕表不再是空表。
- **1,000 人试跑已全部完成落库并跑通分析层**（详见 `pipeline/README.md`）：抓取 922,627 篇作品（请求 10,760 次），去重入库 865,111 篇 work；消歧定案 scholar=896 / identity_map=1,700；署名 846,012 条；机构 31,388（全带 ROR）+ 别名 181.6 万；已回填 646,069 条署名的 `matched_institution_id`。分析层已建 42,056 个学者年面板、13,355 个 C1–C5 事件、53,425 行判据证据，并按原始方案 8.5 完成 D/I/S→M1–M8 分类（896 人，631 可正式定类 / 265 标不确定）。中国背景候选队列（7 high / 104 low）、外部出生国证据定案（5 eligible / 2 剔除）、2018 DID 面板（3,359 组-年、5 treated / 428 control）与聚类稳健估计均已落库。数据库约 2.1 GB。

**未完成 / 边界**：

- 规模仍为抽样验证：三人小样占目标约 **0.003%**，1,000 人试跑占 105,026 人约 **0.95%**；5,000 人扩容跑批自 2026-12-13 起进行中（截至 12-13 08:25 完成 346 / 5,000，占名单约 0.33%），10.5 万 / 20 万全量跑批尚未开始，整体仍属 Proof of Concept 而非全量成果。
- Newman 证据完整、判为 M8；Becke / Perdew 因任职年份缺失与并列年，`mobility_class` 正式字段留空。
- 6 条有效迁移中，2 条用署名年代理、无真实任职年份；70% 阈值下部分事件从 Probable 降为 Possible。1,000 人试跑中有 13,350 条事件以署名年代理真实任职年，265 人正式分类留空。
- 「中国背景、在美」候选队列 + 外部出生国证据 + DID 已在 1,000 人子集跑通。WP13 算法 high 7 人经 WP15 逐人核对公开来源后：5 人证实/高度可能中国出生（treated）、1 人算法假阳性（Joseph Wang，Technion 博士、无中国段）、1 人身份无法锚定（Jie Liu，B 级消歧）；428 名对照。证据只来自机构官网/CV/百科并逐条留 URL 与原文，仍建议人工复核，不能当官方出生证明；`birth_country` 全为 NULL。文献模块、论文写作、本地化部署尚未实施。
- **treated 仅 5 人，统计功效极低，DID 两套口径相互矛盾（2x2 p=0.005 vs 事件研究 p=0.35），只作流程验证，不出政策结论**。
- 消歧按严格 A 级执行，HOLD（98 人）与 B 级（178 人）待人工复核。
- 未做用户人工抽样审计；报告作者主动声明「只完成小样本，不可宣称全方案通过」。

因此本仓库的材料定位为**可审计的小样施工成果 + 证据边界声明**，而非验收通过报告。

> **2026-11-21 修复记录**：补齐 `source_scholar` 种子以解除外键阻塞；修正 C5 消解 SQL 的列名、证据枚举与主键描述；给图脚本加上可重复执行保护；清理种子中的履历来源类型与 URL 污染；移除硬编码口令和他人绝对路径；新增 `design/verify_poc.sql` 供导入后逐项核对。详见 `design/关系库+AGE_图模式设计.md` 的版本说明。

### 本机 WSL 环境（已安装并验证）

- Docker Engine 26.1.5（WSL Debian 内，`docker` 组已包含当前用户）；原生 PostgreSQL 17.12 + PostGIS 3.5 占用端口 5432，`psql` 17.12。
- 数据库 `openalex`（原生 PG 17）已导入 `schema.sql` + 三人小样种子 + 四份留痕种子（220 条 API 请求 / 30 条事件证据 / 19 项规则测试）；`verify_poc.sql` 全部检查为 `OK`。
- AGE 容器 `openalex-pg` 已启动，镜像 `apache/age:release_PG16_1.6.0`（479 MB），端口 **5433→5432**，容器内补装 PostGIS 3.6.4（3.7 与 PG16 二进制不兼容）。`schema.sql` + 种子 + 图投影 + 四份留痕种子 + `verify_poc.sql` 全部执行成功，V1–V5 图查询输出与文档预期一致。
- 口令保存在 WSL 的 `/home/v/.openalex_db_pass`（权限 600）。连接示例：
  `PGPASSWORD=$(cat ~/.openalex_db_pass) psql -h 127.0.0.1 -U postgres -d openalex`（原生 5432），
  `PGPASSWORD=$(cat ~/.openalex_db_pass) psql -h 127.0.0.1 -p 5433 -U postgres -d openalex`（AGE 容器）。
- AGE 镜像的旧 tag `PG16_latest` 已失效，正确 tag 为 `release_PG16_1.6.0`。若 Docker Hub 直连超时，用 `docker.1ms.run` 镜像站拉取后 `docker tag`。

### 1,000 人试跑落库与分析层（原生 PG17:5432，2026-11-22）

`pipeline/`（WP0–WP16）已在原生 PG17 的 `openalex` 库完成 1,000 人试跑落库并跑通分析层，规模约 2.1 GB：

| 表 | 行数 | 说明 |
|---|---|---|
| `work` | 865,111 | 抓取 922,627 篇按 openalex_id 去重 |
| `scholar` | 896 | 3 种子 + 893 新（严格 A 级定案） |
| `identity_map` | 1,700 | openalex 896（A718/B178）+ orcid 804 |
| `authorship` | 846,012 | 覆盖全部 896 学者 |
| `country` / `institution` | 203 / 31,388 | 机构全部带 ROR |
| `institution_alias` | 1,815,799 | 全 confirmed |
| 已回填 `matched_institution_id` | 646,069 | 占署名 76.37%、占有署名串者 95.85%，孤儿外键 0 |
| `annual_panel` / `affiliation_share` | 42,056 / 96,481 | 年度众数主机构、并列标记、机构署名占比 |
| `mobility_event` / `event_evidence` | 13,355 / 53,425 | C1–C5 事件与四判据 + external_cv 证据，规则版本 `A_1000_v1` |
| `class_rule` / `mobility_class` | 8 / 896 | 8.5.2 权威 D/I/S→M1..M8 映射；631 可正式定类 / 265 标不确定 |
| `cohort_member` / `cohort_evidence` | 111 / 819 | 中国背景候选队列：7 high、104 low，逐信号证据；`birth_country` 全 NULL |
| `external_birth_evidence` / `cohort_external_review` | 15 / 7 | 公开来源逐条留 URL+原文；5 证实/可能中国出生、1 假阳性、1 身份未定 |
| `did_panel` / `did_estimate` / `did_annual_effect` | 3,359 / 4 / 28 | 2018 DID v2：5 treated、428 control；四个结果变量与 2014–2021 逐年效应 |
| `did_robust_estimate` / `did_robust_annual_effect` | 8 / 28 | 学者层聚类 CR1 SE + 平行趋势联合 F；2x2 与事件研究双口径 |

分析层边界：13,350 条事件无真实任职年份（签名为代理年），5 条 Confirmed 借用 3 人小样履历；八类分类依据原始 Word `科学家空间流动数据库建立操作1030.docx` 8.5.2 节，D/I 只认 Confirmed/Probable，阴性维度有 Possible 未决候选者 `formal_class` 留空（265 人）。WP13 按姓名拼音 + 中国机构署名 + 2017 在美面板生成"中国背景候选"（7 high / 104 low），不写 `birth_country`。WP15 对 7 名 high 逐人核对公开来源（机构官网/CV/维基/百科，每条留 URL 与原文）：4 人 verified（Yang Peidong / Zhu Jian-Kang / Hu Frank B. / Peng Fang Z.）、1 人 probable（Sun Shouheng，官方 CV 载川大本科+南大硕士但无出生地原文）、1 人算法假阳性（Joseph Wang，UCSD 官方与维基载 Technion 博士、全美职业，无中国段）、1 人身份未定（Jie Liu，B 级消歧+机构空白+同名众多）。`cohort_external_review.eligible_treated` 只放行前 5 人。WP14 v2 据此重建 DID（3,359 组-年，5 treated / 428 control）；WP16 加学者层聚类 CR1 SE 与平行趋势联合 F 检验。结果：聚类 2x2 下 `moves_any` +0.155（SE 0.055、p 0.005）但事件研究 post 均值 +0.154（p 0.35）不显著、逐年 lag 系数跳跃，两者矛盾；`cn_link` 的 lead 协方差退化（处理组二值变量零方差），F 检验降级标注为非真 F。**treated 仅 5 人、聚类小簇偏倚，全部结论只证明流程可跑，不能作政策解读**。运行顺序、断点续跑、回归测试、额度自查与全部踩坑详见 `pipeline/README.md`。

### 5,000 人扩容跑批（2026-12-13 起，进行中）

> 本节记录 12 月中旬新启动的扩容工作，与上面 2026-11-22 的 1,000 人试跑快照分开陈述。事实来源：`design/auto_continue_5000.sh`、`design/run_rerun_5000.sh`、`design/check_quota.py`、`pipeline/report_distribution.py`（脚本头注释均为 2026-12-13），`output/distribution/latest.md`（2026-12-13 08:25），git 提交 `8bb6f3d` / `b18b7c7` / `ec0e7db`。

目标是在 1,000 人验收通过后把学者数扩到客户终态 **5,000 人**（10.5 万全量由客户另购服务器）。这一轮不重写管道，而是把规模与成本参数锁定后复用同一套引擎，形成四层调度链：

1. `design/auto_continue_5000.sh` — 每日定时触发的无人值守调度。四道闸门依次判定：`5000_DONE.flag` 是否已完成 → wp2 完成数是否 ≥ 5000 → 是否已有抓取进程（进程锁，防并发写同一 checkpoint）→ 两把 key 是否还有额度；命中则分别走完成退出、落库、跳过等待额度。退出钩子 `trap EXIT` 无条件刷新分布日报。
2. `design/run_rerun_5000.sh` — 编排层，把规模锁到 `OA_SUBSET_SIZE=5000`、成本闸门抬到 `$13`；跑前先过 55 项离线回归测试，并备份已发布的 `web/data` 与 `output/client_workbook`。
3. `pipeline/rerun_1000.py` — 执行引擎（脚本名沿用 1000，已参数化）。`--stage fetch` 抓数据，`--stage db` 按 24 步 `DB_STEPS` 落库、分析并重导出交付物。
4. WP0→WP16 工作包，与 1,000 人试跑完全共用 `pipeline/data/batch_001/` 的断点与产物格式。

**进度与口径（截至 2026-12-13 08:25:55）**：完成 **346 / 5,000**。主机构国家分布 US 236（68.2%）、GB 36（10.4%）、CN 10（2.9%）；含兼职机构后 US 245（70.8%）、CN 20（5.8%）；多机构任职 218 人（63.0%）；命中作者无机构信息 0 人、主机构缺国家码 0 人。主机构 Top2 为 Brigham and Women's Hospital 与 Harvard University（各 14 人）。国家/机构取命中作者 `last_known_institutions`，主机构取第一条、兼职单列，详见 `output/distribution/latest.md`。

**成本与额度**：闸门 `$13` 是为覆盖 `--fresh` 时从旧批次继承的 `$1.9621` 账本而抬高，确保 5,000 人全量跑满（旧 1,000 人实测人均约 $0.002）。额度耗尽时脚本返回退出码 3 干净暂停，次日重置（北京时间 08:00）后重跑同一命令即可续抓。`design/check_quota.py` 只读查询两把 key 的当日额度与本地进度，不写文件、不回显 key。

**每日分布日报**：`pipeline/report_distribution.py`（提交 `ec0e7db` 固化）只读 checkpoint，产出 `output/distribution/` 下 `latest.md`、`country_distribution.csv`、`institution_distribution.csv`，并往 `history.csv` 每日追加一行快照。该目录已在 `.gitignore` 中，由脚本再生成、不入库。

**边界**：`--fresh` 会重建子集并全量重抓 5,000 人（含原 1,000 人），不是只补 4,000 人；本轮走 `--no-fresh --no-backup` 续跑模式。落库与交付物重导出须等抓取全部完成后才触发。当前卡点是服务器与域名备案等云资源，而非开发——详见 `design/客户答复_开发周期与服务器方案.md`（2026-12-13）。

## 在线演示

第二期 Demo 已发布为在线应用（深色主题，2026-11-23），访问须带 `sharecode`。**分享链接（含 sharecode）由项目负责人通过内部渠道单独分发，不写入公开仓库**——提交到公开 Git 仓库等于让任何人都能访问，与该应用的访问控制初衷相悖。

- Demo 入口为 `/web/platform.html`；根路径打开的是**学者作品自助抓取**工具，不是本 Demo。未带 sharecode 的路径返回 403。
- 重新发布时须同步更新本地 `deploy_phase2/` 与线上应用；Demo 与自助抓取共用同一个已发布应用，注意不要互相覆盖。
- 地图 Key 未在公开前端硬编码，需自行申请腾讯位置服务 Key 并由后端代理；境外属非默认场景。
- 本地可用 `file://` 直接打开 `web/platform.html`，无需联网或 sharecode，适合离线演示。

## 第二期建设进度（2026-11-23）

依据原始需求清单，第二期范围＝**实验数据分析板块**＋**文献板块**。已落地一版可离线运行、也已上线演示的 Demo，默认深色主题（打印/导出 PDF 时自动回退浅色），全部基于 1,000 人试跑数据，**不冒充全量交付**：

| 模块 | 合同要求 | 本次已实现 | 未完成 / 边界 |
|------|----------|------------|---------------|
| 智能统计分析 | 描述统计、相关/回归、方法推荐、操作留痕 | `platform.html`「统计分析总览」：KPI、M1–M8 分类、C1–C5 证据等级、事件年份曲线、结果摘要导出 | 交互式回归建模、AI 方法推荐、操作日志回写数据库 |
| 空间可视化 | 专题地图、热力图、流线图、三维可视化 | 国家/地区流向（条形/**热力矩阵**/**流线关系**/**三维柱状**四种非地图视图）、机构 Top20、腾讯位置服务 GL 地图（含 WGS84→GCJ-02 转换）；合规底图，**未用 Leaflet/OSM** | 地图上的热力/流线/三维图层尚需配置 Key 后扩展；非地图视图不冒充地图图层；境外地图属非默认场景，Key 须自行申请并由后端代理 |
| 本地软件协同 | 调度 SPSS / Stata / ArcGIS | `deliver/local_tools/`：标准 CSV + `run_spss.sps` / `run_stata.do` / `arcgis_publish.py` 模板；Demo 提供**执行回传通道**（上传本机输出 CSV 即展示），模拟回传明确标注来自平台标准库复算 | 模板只准备输入与调用方式；不远程调用软件，模拟回传不冒充软件实际运行 |
| 客户认可维度 | 客户认可的 1030 版 Excel 全维度：身份映射 / D·I·S→M1–M8 / C1–C5 事件 / 逐人轨迹 / 证据 / 请求留痕 / 规则测试 | `platform.html`「客户交付维度」页签：按七类维度分组展示 26 个工作表、行数/列数/来源表/明细预览/筛选；`pipeline/export_client_workbook.py` 从数据库反向导出**表头逐格一致**的两份 Excel（三人小样复现版可逐格核对、1,000 人试跑版为同结构放大成果） | 明细超 3,000 行的 sheet 为抽样展示，完整数据见下载 Excel；跨库检索、地图图层与全量跑批不属本次范围 |
| 实验数据分析（DID） | 2017–2018 中美科技战 DID 检验 | 系数森林图、逐年效应曲线、聚类稳健估计明细，均标注矛盾口径边界 | 全量后正式推断、匹配/权重、安慰剂检验 |
| 文献板块 | 跨库语义检索、格式转换、云盘式存储/分类/即时调用 | BibTeX 导入 + **24 条 OpenAlex 真实题录（单库，快照自带）** → 自动标签 → 本地检索 → GB/T 7714 / APA / MLA 转换与导出（localStorage） | 跨库 API 检索、多用户云盘同步待合法授权；单库题录不冒充跨库 |
| 论文写作（第三期） | 智能写作、结构辅助、Humanizer | 仅提供结果摘要文本导出作为过渡 | 属第三期，本次不建设 |

**运行方式**（WSL，需数据库口令，不调用 OpenAlex API）：

```bash
cd /mnt/c/Users/quith/Desktop/OpenAlex
export PGPASSWORD=$(cat ~/.openalex_db_pass)
$HOME/.venvs/openalex/bin/python pipeline/export_platform_snapshot.py
$HOME/.venvs/openalex/bin/python pipeline/export_local_tools.py
# 客户认可维度工作簿（两份，产物在 output/client_workbook/ 并同步到 web/download/）
$HOME/.venvs/openalex/bin/python pipeline/export_client_workbook.py --scope sample --max-rows 0 --no-index
$HOME/.venvs/openalex/bin/python pipeline/export_client_workbook.py --scope trial  --max-rows 3000
```

然后用浏览器打开 `web/platform.html`（纯静态，可 `file://` 直接打开）。地图页需自行申请腾讯位置服务 Key 并替换 `platform.html` 中的 `TMAP_KEY` 占位符；不得把真实 Key 硬编码进公开前端。

## 文档分发边界

`output/openalex_audit_20261121/` 下的文档**内外有别，发给甲方前务必区分**：

| 文档 | 可否发甲方 | 用途 |
|------|-----------|------|
| `stage3/第一期交付说明与待确认事项.docx` | ✅ **对外** | 一页纸交付说明：已完成工作 / 交付边界 / 6 项待甲方书面确认 / 建议下一步。语气是推动验收，已确认内部字样无残留。 |
| `stage3/数据维度说明_致委托方.docx` | ✅ **对外** | 澄清"抓取工具＝原始层、1030 版样例＝分析层"的上下游关系，解释数据维度差异、后续衔接与两点待确认。用于回应客户对维度差异的疑问。 |
| `output/client_workbook/` 下全部文件（两份 xlsx + 维度落地说明.md） | ✅ **对外** | 客户认可维度的实际交付成果：26 个工作表与原版表头逐格一致，附逐 sheet 映射与口径边界说明。 |
| `internal/` 下全部文件（验收质疑清单 docx/html、organized_draft.md、materials_digest.md） | ❌ **仅内部，勿发** | 内部验收答辩底稿，已物理隔离到 `internal/` 子目录，不随对外资料包分发。 |
| `第一期交付说明与待确认事项.md`、`stage2/第一期交付说明.html`、`数据维度说明_致委托方.md`、`stage2/数据维度说明.html` | 内部源稿 | 对外 docx 的 md 源稿与转换母版。 |

**原则**：对外只发标注 ✅ 的文档与交付工作簿；标 ❌ 的文档一律留作内部资料，不随资料包外发。`output/client_workbook/` 与 `output/openalex_audit_20261121/` 分属两个目录，打包对外资料时只取前者与 `stage3/` 的两份 docx，不要整目录打包 `output/`。

## 技术栈

| 层次 | 工具 |
|------|------|
| 抓取 | Python (requests/httpx)、OpenAlex API、ROR、ORCID、Crossref |
| 存储 | PostgreSQL 17（原生落库）+ PostgreSQL 16 + PostGIS / Apache AGE（图容器） |
| 计算 | Python 标准库为主：DID 用纯标准库 OLS + 聚类稳健 SE（`did_stats.py`，不依赖 numpy/statsmodels） |
| 测试 | Python unittest（55 项静态回归，不访问 API/数据库） |
| 可视化 | 原生 SVG 图表 + 腾讯位置服务 GL JS（合规底图；禁止 Leaflet/OSM 直连境外瓦片） |
| 交付 | Word、LaTeX、Zotero/BibTeX、SPSS/Stata/ArcGIS 脚本模板、Docker |

---

*本仓库为项目研究资料归档，原始数据与文档版权归委托方所有。*

# 龙城之王（King of Dragon Pass）汉化项目

![龙城之王 子非鱼汉化](Dispatch/Artwork/title.jpg)

**启动中文版：解压到原游戏EXE所在目录，双击“龙城之王_中文版.exe”。首次自动安装，以后直接启动；直接运行原游戏EXE不能启用本汉化。**

> 本文档记录本项目的初始化与后续汉化方案；游戏原始文件只通过 `Game/` junction 引用，不纳入版本控制。

## 游戏信息
- 原名：King of Dragon Pass
- 中文名：龙城之王
- 开发商：A Sharp
- 发行商：HeroCraft PC（Steam 版）
- 发行平台：Steam（Windows、macOS）
- Steam 发行日期：2015-07-28
- 引擎：Marmalade SDK / S3E；本机 `README.txt` 确认 Steam 版使用 Marmalade SDK 8.8.0（build 487222q），游戏版本 2.4.0。
- 原语言：英语（Steam 商店仅列英语）
- 参考资料：[Steam 商店页](https://store.steampowered.com/app/352220/King_of_Dragon_Pass/)；[A Sharp 官方页面](https://www.a-sharp.com/kodp/)

## 游戏简介

玩家在神话世界 Glorantha 中领导一个氏族，通过资源管理、外交、战争、信仰与大量分支事件，逐步壮大为部族乃至龙城之王。游戏将互动叙事与策略管理结合，Steam 版约有近 600 个手绘事件场景。[Steam 商店页](https://store.steampowered.com/app/352220/King_of_Dragon_Pass/)；[开发商介绍](https://www.a-sharp.com/kodp/)

## 汉化目标
- 范围：剧情事件、程序内置文本、UI、开场/教程、帮助、内置手册和地图标签。
- 目标语言：简体中文

## 技术栈
| 环节 | 工具 | 版本 |
|------|------|------|
| 提取 | IDA Pro + IDA MCP；项目脚本 `extract_text.js`；Node.js | Node.js v25.8.0 |
| 翻译 | custom/API 共用流程 + 标准档争议裁决 + 项目专用校验；旧版曾使用 AINiee | 本次定向 API：deepseek-v4.1-flash（按优先级由 yjapi 路由）；标准档 gpt-6-sol |
| 回填 | x86 启动器 + 注入 DLL + `CIwUIDrawableText`/底层字体准备双层 Hook + Marmalade 内存 TTF 渲染 | MSVC 19.50 |

## 文本提取
- 输出：`king-of-dragon-pass_text.csv`，无表头、单列，共 34,421 条去重文本；标准 CSV 引号用于保护逗号和双引号。
- 来源目录：`Game/KoDp/scenes.dat`、`Game/King of Dragon Pass.s86`、`Game/KoDp/Map.opalmap`、`Game/KoDp/uiFiles/*.ui`、`Game/KoDp/*.plist`、`Game/KoDp/Text.xml`、`Game/KoDp/Help/*.txt`、`Game/KoDp/{Manual,Text}/**/*.html`。
- 来源目录表：`king-of-dragon-pass_text_catalog.tsv`，共 45,268 条来源记录，保存语料索引、源文件、场景号/文件偏移和文本类别。
- 工具/命令：在项目目录运行 `node .\extract_text.js`。
- `scenes.dat` 格式：文件含 1760 个场景块；文件头保存 32 位场景偏移表，每块先读 16 位 Opal 字节码字数，再读取 `2 × 字数` 字节。字符串记录为 `uint16 UTF-8字节数 + 文本 + NUL + 16位对齐填充`。
- 提取结果：从 `scenes.dat` 定位 38,320 条文本记录；另定位 `.s86` 硬编码候选 3,560 条、HTML 文本 2,626 条、UI caption 348 条、plist 文本 333 条、帮助文本 43 条、本地化 XML 25 条和地图标签 13 条。各来源去重后合并为最终 34,421 条。
- 控制码：剧情文本中的 `0x01`、`0x02` 等动态替换/随机短语控制码按 `\xNN` 写入 CSV；实际反斜杠、换行和制表符也采用可逆转义。翻译时必须完整保留。
- 验证：脚本连续运行两次生成相同 SHA-256：`DC925E1A2C6DC054BC6E10F0D08E2646894F00262D545A78F3C83C24073B420E`。
- 注意事项：`.s86` 中仍可能混有少量运行时键名，翻译阶段应结合目录表制作禁翻表。当前 `.gxfont` + `.tga` 位图字体不含完整中文字符，回填前必须解决中文字库。

## 翻译
- **2026-11-26 主译文润色完成**。沿用项目 API 优先级，实际由 Codex 路由的 gpt-6-luna 润色全部 34,421 条主译文。按记录 ID 逐条比较，仅对实际改动的 2,573 条做独立复审，31,848 条沿用原审校证据。复审后 3 条恢复为润色前译文，正式 CSV 较基线净改 2,570 条。冻结术语沿用第 3 版，共用流程验收及项目专用校验均通过，专用校验报告 0 处问题。实机状态为待回填验证。译文 SHA-256 为 `471dbacab3711c3dd7a8e1185352e41fc9ab9c099eb5ca3ede296dfde4cc77e3`。见 [润色范围核验](TranslateFiles/reports/polish_scope_20261125.json)和[正式导出报告](TranslateFiles/reports/final_validation.json)。
- **本次重汉化文本已完成（2026-10-28）**：34,421 条全部完成独立审校，最终标准档第 2 轮批准，已由共用程序 `export` 正式更新根目录译文。全量结构/术语验收通过，另经项目专用校验器复查 0 问题；SHA-256：`cd90ffc6a0dc395535f244709bd99ef171ae0d0884c1c280d54f2be29d193e50`。交付验收见 `TranslateFiles/reports/final_validation.json`。本次未更新旧 release/Dispatch，实机状态为 `pending_repack`。
- **接手恢复进展（2026-10-28）**：第 10 轮 `review-scan` 已通过全部 4 条停止项，34,421 条均完成独立审校。28 条历史请求保留预算计数并记为 `interrupted_unknown`，用量未知；3 条 Humakti 改写通过本句术语例外，未改冻结表。最终标准档检查轮 1 已打开，共 23 条明确遗留争议（含保守保留的 Opal 实机提示），尚未批准导出。见 `Analysis/RECOVERY_20261028.md`。
- **接手时的历史状态（2026-10-28，已恢复）**：以下 AINiee 完成情况及历史回填/发布记录属于旧版成果。接手时根目录译文与数据库有 31,048 条不同，本次导出已更新正式译文；旧 CSV 由导出程序自动备份。接手审计见 `Analysis/TAKEOVER_AUDIT_20261028.md`。
- 历史旧版状态：AINiee 全量翻译及格式校验已完成。
- 译文：`king-of-dragon-pass_text_translated.csv`，34,421 条、无表头、单列标准 CSV。
- 工具：AINiee；具体接口/模型待补充。
- 操作文档：`TranslateDoc.md`。
- 占位符报告：`placeholder_report.md`。
- 禁翻表：`ainiee_exclusion_list.json`，包含 Opal `\x01` 命令、通用 `\xNN` 控制字节、printf、字面转义和高置信度内部键。
- 规模：34,421 条文本；6,315 行含 Opal 控制码，共 14,217 个 `\xNN` 标记。
- 策略：AINiee 禁翻表与“自动处理文本代码段”同时开启；先小批试译并校验，再执行全量翻译。
- 术语：初版建议收录于 `TranslateDoc.md`；后续游戏内校对时继续统一神名、社会阶层、季节及资源名称。
- 格式修复：首轮发现 32 行异常；已恢复被改写/遗漏/重复的 Opal 命令与控制字节，将随机短语中的全角斜杠还原为半角，并修复被吞掉或错误拆分的分支。另修正了 `\x01@%` 被误判为 printf 的校验器假阳性。
- 校验：项目专用 `validate_translation_kodp.py --fix-newlines` 检查 CSV 对齐、Opal 命令、控制字节、随机短语分支、printf、内部键、残留 `[P数字]`、`textarea` 包装与异常字符；最终结果为 0 个问题。
- 译文 SHA-256：`3997974294D29060C1DA2F4FF46E55C2CB3E2F525E043B663ADE73D3521AB1EF`。
- 特别注意：不得加入通用方括号禁翻规则，玩家可见的 `[click “Proceed”]` 需要翻译。
- 语义校审断点（2026-10-28）：`review` 轮次跑到第 9 轮后停止，未通过 4 条，全部 `standard_no_progress`，无待派修复任务。其余 34,417 条已 `stage=review`，4 条留在 `translate`。
- 这 4 条的现有译文（`records.translation`）同时通过结构门禁与术语门禁：`R0015011_3ed5cd1f0c` 保留 `\x01@\x0B`、`\x01Á,`、`\x04`；`R0022351`、`R0022352`、`R0024905` 保留 required 术语「胡马科特信徒」。被拒的都是审校候选的改写：改动 `\x01` 后当前规则保护的标点，或把「胡马科特信徒战士」简化为「胡马科特战士」而丢掉 required 字面。非 `@` 命令的真实长度仍待引擎证据确认，不能把标点已属于操作数写成定论。
- 上述 4 条未经人工改判，`reports/review_round_status.json` 仍为 `needs_attention`；保留现译或调整术语条目需人工决定，程序不自动改写审校结论。

## 回填
- **v1.5（2027-01-01）**。在 [hook/src/hook.cpp](hook/src/hook.cpp) 新增 `BaseController::BaseController()`（RVA `0xF8420`）内联 Hook 将未初始化成员 `[this + 0x104]` 清零，根除知识界面连续浏览“历史与文化”`CultureController` 词条时在 `CIwPropertySet::GetProperty/SetProperty`（`0x93D08`/`0xF1B56`）触发的悬空指针闪退；同步修复启动期词典与 Hook 安装竞争、字体对象头部浅拷贝、`HookWriteFile` 句柄复用、VEH 跨页边界、`HookCaptionDraw` 换行标志与 `WriteLog` 栈缓冲，并让 [hook/src/launcher.cpp](hook/src/launcher.cpp) 在 Hook 安装完成后停止高频远程线程轮询。同步改进 [hook/build_runtime_payload.py](hook/build_runtime_payload.py)，完整恢复全部 226 个规范 HTML（部署至 348 个目标，净更新 103 个）中的原版 `<img>` 图标（含 `Runes.html` 27 个符文图标与手册图标）和 `<a href>` 交叉内链（含 `Manual/toc.html` 22 个目录链接）并加入构建期全量断言。本机 Steam Windows 2.4.0 已同步，30 条原生离线样例与 12 项隔离安装/升级（含 v1.4→v1.5）/卸载回放全部通过。见 [v1.5 验证报告](ReleaseConfig/validation_v1.5.json)。
- **v1.4（2026-11-26）**。用 Python 3.12 和既有 MSVC x86 Hook 回填正式润色稿。按 226 个原始 HTML 的标签定位和哈希重建页面，再通过既有 `Text` 和 `_Text` 对照部署至 348 个目标，其中 171 个页面内容有变化。运行时词库保留 v1.3 的 46,862 个匹配键，新增 6 个。按唯一分支数恢复改过语序的 12 种随机短语展开。
- 本机 Steam Windows 2.4.0 安装目录已同步。校验了 371 个补丁文件和 361 个资源目标，安装器保留原件备份。原生 Hook 的 30 条离线样例、4 项 Opal 回归测试及 12 项隔离安装检查全部通过。实机显示和存档场景待验证。见 [v1.4 验证报告](ReleaseConfig/validation_v1.4.json)。
- **本次测试载荷（2026-10-29）**：已生成 `Repack/Test_20261029/KoDPCNHook/`。双击 `启动测试.cmd` 安装并启动，退出游戏后用 `恢复测试前状态.cmd` 恢复。含新词库、348 个 HTML 目标、12 张 v15 贴图和低分辨率 Logo 的等长 RGBA 资源包补丁；共 361 个目标。原生 Hook 自检及隔离安装/重复安装/恢复/损坏载荷拒绝通过；本次实机状态仍待用户测试。详见 `TEST_GUIDE_20261029.md`、`Analysis/repack_test_verification_20261029.json`。
- 正文方案：采用外置启动器与注入 DLL，不改原始 EXE/.s86；HTML 与图片按测试清单备份回填。`KoDPCNLauncher.exe` 正常启动游戏，检测到可见窗口并等待 2.5 秒后注入 `KoDPCNHook.dll`，避免过早注入干扰 Marmalade 字体缓存。
- 文字接管：DLL 在 `.s86` 映像稳定后 Hook `CIwUIDrawableText::Prepare/Draw`，并补充 Hook Marmalade 底层字体字符串准备入口；普通 UI caption 与绕过控件层的地图标签均在游戏计算字宽、换行和裁剪前替换，再交回原生 UI 流程绘制。
- 中文字体：Hook 从 Windows `simhei.ttf` 读取字体数据到内存，通过 Marmalade 的内存 TTF renderer 创建按字号缓存的 `CIwGxFont`；不再依赖外置 GDI 叠加窗口，也无需向游戏目录复制字体。
- 字号映射：Steam 2.4.0 的旧位图字体高度映射为约三分之一的 Marmalade TTF 点值（实测 18–30 → 6–10），由原 drawable 保持锚点、边界、对齐、裁剪和自动换行。
- 字体复用：底层地图路径可能在中文字体仍处于选中状态时继续准备下一条标签；Hook 会识别该指针已是替换字体并直接复用，禁止再次执行三分之一字号映射，避免 6–10 号字体递归缩成 5 号并污染后续 UI。
- 译文匹配：加载 33,726 条有变化的精确/运行时别名译文及 57 条格式模式，并支持空白归一化、末尾冒号变体、“年份 + 换行正文”复合 caption，以及氏族名后的 `N/ɴ` 邻近标记（显示为“（邻近）”）。
- 动态组合：对顾问提示中由多个语料片段、数字、单复数词或动态名称拼接的完整 caption，优先匹配自然语言 `%d` 模板，并以“所有英文字母必须由已知译文片段完整覆盖”的组合规则兜底；加载词库时还会从 Opal 控制码语料自动派生“以……闻名”的 45 个氏族描述别名。数字、空白和标点可原样保留，出现任何未知英文单词则整句不替换，避免内部键或半句话被误翻。
- Opal 正文模板：加载时将保留于原文/译文中的 `\x01@X` 控制码自动编译为运行时通配模板；当前生成 2,786 条。剧情引擎展开氏族名、人名或动态短语后，Hook 重新匹配完整正文，并对每个展开值再次执行离线词库翻译。模板按首字节分桶，避免逐帧遍历全部剧情语料。
- 氏族摘要：将“闻名原因”首句与后续任意数量的已知字段分开处理，再由组合器翻译“主神 / 酋长 / 所属部族 / 外交关系”等句子，不再假定字段顺序；同时为带前导空格的语料片段生成去空格别名，避免组合器先消费空白后无法命中 `They're in the`、`tribe.` 等片段。
- 半翻译输入：游戏可能在最终 Hook 前先翻译氏族摘要中的个别关系句，形成“英文前段 + 中文后段”。组合器现会索引并接受词库内已有中文译文片段，同时在结构解析前折叠隐藏换行和连续空格，避免整段错误回退。
- 外置资源：曾生成重建版 `scenes.dat`、UI 资源和透明 GDI 叠加层用于试验；最终发布版均不启用。除下述 HTML 白名单外，文本统一走游戏原生文字管线。
- HTML 插图页：神话故事和内置手册由独立 HTML viewer 渲染，不经过 Marmalade caption/字体管线；实机确认它会绕过已记录的 CreateFile 重定向并继续读取原文，因此最终改用带备份的静态 HTML 回填。安装脚本仅覆盖游戏中实际存在的 `KoDp/Text`、`KoDp/_Text`、`KoDp/Manual` 同名页面，共 348 个；其他场景、UI、plist、group 文件仍保持原版并走运行时 Hook。
- 构建命令：`powershell -ExecutionPolicy Bypass -File .\hook\build_hook.ps1`。
- 验证：已在 1368×793 窗口实机验证主菜单与氏族管理页；“游玩 / 设置 / 信息”、人口分类和资源标签均由游戏原生绘制，按钮内居中、字号和 UI 锚点正常，窗口缩放后无叠加层漂移。新增版本已通过猪群、农夫/耕牛、氏族邻近标记及“巨石战争力量/酋长/关系”完整拼接句内置自检，并完成启动稳定性检查。
- 产物：`release/KoDPCNHook/`。双击 `KoDPCNLauncher.exe` 启动汉化；直接从 Steam 启动即可恢复英文原版。

## 已知问题
- 本次已重建 Hook 词库、HTML 和图片测试载荷，尚未真实安装或实机签收。冻结表中部分单复数及复合神名的全局译法差异未整表治理，本次仅以有据逐句例外修复明确争议。Opal 非 @ 命令边界、动态所有格和数词实际展开仍须回填验证。混合拉丁文字审计有 463 条候选，候选不等于确认漏译；内部键及缩写不能机械汉化。
- 旧版透明 overlay 在窗口缩放时会出现坐标二次变换和 UI 错位；最终版已停用 overlay，改由游戏原生 drawable 排版和绘制。
- 中文译文通常比英文占用更多 UTF-8 字节；回填 `scenes.dat` 时不能原位覆盖，必须重算字符串长度、场景字数及所有后续场景偏移。
- `.s86` 中的硬编码字符串需要区分显示文本与内部键名，并评估定长引用或重新定位。
- 中文显示依赖 Windows 的 SimHei（`simhei.ttf`）；字体缺失时 Hook 会保留英文并在 `KoDPCNHook.log` 记录错误。
- 贴图内文字以及翻译库未收录的动态键仍可能保留英文；地图矢量标签已纳入底层字体准备 Hook，词库已收录的地图专名会动态替换。
- inline Hook 依赖当前 Steam 2.4.0 版 `.s86` 布局（原文件 SHA-256：`BDC90ADACDE29B6E86ECE3886F28BA60C97A7A67F0E3BAB7A1D2BB1B641138C5`）；游戏更新后需要重新确认 RVA。

## 图片文字汉化（进行中）

- **当前测试版 v15（2026-10-29）**：12 图/108 区域已逐图查看，静态状态 `reviewed_for_testing`。修正地图自动误取底色，显式墨色/角度，按分辨率扩张原字描边掩膜，局部使用 LaMa；改进透明 Logo。v15 已接入测试包，但实机及最终美观签收仍待测试。地图原语料遗漏的 `Storm Mts.` 仍英文、部分地形修补偏软，已列入测试说明。

- 2026-10-29 最新流程试建：已用 `image_workflow.py build --look matched` 生成 `ImagePatch/build-v11/`（12 图 / 108 区域），采用 NotoSerifSC/NotoSansSC 可变字体；独立配置与映射快照在 `ImagePatch/matched-20261029/`，移除了所有触发 legacy 的旧样式字段。初步联系表复核发现地图修补斑块，**未通过视觉验收、未安装**。Logo 黑色英文轮廓问题较 v10 改善，但不因此签收全套图片。详细记录见该目录 `REVIEW.md`。以下 v10 记录为旧版历史。

- 范围：先从 2,121 张贴图中挑出 14 张关键贴图（地图 4 个分辨率、Logo 4 个尺寸、占位图 2 张、Clan 按钮、MapArch、两张按钮底板）做精确重确认，人工/视觉确认 30 条原文，其中 2 张（`M/RecruitCaption.png`、`M/DismissCaption.png`）经放大核对为**无烘焙文字的纯色底板**，已排除，实际重绘 12 张 / 108 个区域。
- 坐标：区域框存 `king-of-dragon-pass_image_text.mapping.json`；地图标签框按 640×480 基准核过，其余分辨率各自存像素框（变体之间归一化值相差可达 13/1000，不能只用一套换算）。
- 错框修正：`M/ClanButton.png` 原框覆盖了绘制图标（导致图标被擦除），已收窄为 `[49,11,92,28]`；`M/MapArch.png` 原框落在右侧空白，英文完全未覆盖，已改为 `[46,15,87,51]`。
- 重绘方式：**笔画级掩膜 + inpaint**（地图深色字用 black-hat、Logo/浅色字用 top-hat），mask 全透明，不做整块高斯模糊或不透明色块；避免早期版本出现的灰带与遮图。
- Logo：文字位于纯黑底，按亮度清除拉丁字母（含抗锯齿边缘），再用宋体重排"龙隘 / 之王"并保留原有白色装饰框。
- 字体：正文 `simhei.ttf`，标题 `simsun.ttc`；与回填阶段 Hook 使用的中文字体不同源，贴图为静态位图，不受运行时字体影响。
- 产物：`ImagePatch/build-v10/`（12 张 PNG、108 条区域清单、`preview.html`、`compare/` 原图对照）。`status=ready_for_engine_adapter`，`installed=false`。
- 已知问题：地图中文在深色森林地形上对比仍偏弱；`DAGORI`/`INKARTH`、`Spider Mt.` 等相邻标签存在挤压；少数标签残留淡英文痕迹；Logo 的宋体字形与原手绘衬线风格差异明显，属可读但不等同原设计。
- 未完成：引擎侧导入（Marmalade 无通用贴图适配器，需运行时 PNG 替换或 overlay 方案）；视觉复核尚未逐图签收。

## 开发与构建

- 工程位于 [StaticHanHua 工作区](https://github.com/zfyu222/StaticHanHua) 的 `Projects/king-of-dragon-pass` 子目录。将本机 Steam Windows 2.4.0 安装目录联接为 `Game/`。共用脚本需要工作区的 Python 3.12 环境。提取使用 Node.js，重编译原生 Hook 或运行原生离线检查需要 Visual Studio 的 MSVC x86 工具链。
- 原文、译文和资源定位见 [原文 CSV](king-of-dragon-pass_text.csv)、[正式译文 CSV](king-of-dragon-pass_text_translated.csv) 和 [文本目录表](king-of-dragon-pass_text_catalog.tsv)。提取入口为 [extract_text.js](extract_text.js)，译文结构验证见 [validate_translation_kodp.py](validate_translation_kodp.py)。
- 运行时源码在 [hook/src](hook/src)。使用 [词库和 HTML 构建器](hook/build_runtime_payload.py) 读取正式导出、本机原始 HTML 和三份增量导出及其资源映射。指定 `--output Repack/PolishRuntime_v1.4`，再用三个 `--supplement` 参数指向 `TranslateFiles/` 下的 `feedback-20261029`、`opal-complete-20261030` 和 `runtime-composites-20261030`。运行验证见 [原生匹配检查](hook/build_runtime_check.ps1) 和 [Opal 字节测试](hook/test_opal_bytes.py)。
- [v1.5 组包脚本](ReleaseConfig/build_v15.py)（及前版 [v1.4 组包脚本](ReleaseConfig/build_v14.py)）基于上版 `Dispatch/Files`、重建后的 `release/KoDPCNHook/` 原生组件与 `Repack/RuntimeFix_20270101/` 重建 HTML 生成新一版分发目录。安装回放和 ZIP 校验分别由 [verify_release.py](ReleaseConfig/verify_release.py) 与 [finalize_zip.py](ReleaseConfig/finalize_zip.py) 执行。共用发布门禁需要本地工作流数据库和当前载荷的实机证据或对应发布授权。成品在 [GitHub Releases](https://github.com/zfyu222/king-of-dragon-pass-hanhua/releases/) 下载。

## 对外发布
- **v1.5（2027-01-01）**。补丁为 `龙城之王_子非鱼汉化1.5.zip`，适用 Steam Windows 2.4.0。修复知识界面连续浏览历史与文化词条时的悬空指针闪退，恢复符文图标、手册图标与词条/手册目录交叉跳转链接，优化启动器与运行时稳定性；继续使用同一个中文版 EXE 安装和启动。ZIP 共 371 个文件，CRC 和全部清单哈希通过。
- [v1.5 发布页](https://github.com/zfyu222/king-of-dragon-pass-hanhua/releases/tag/v1.5)。SHA-256 为 `bf1a97e7f057ae194dd92b262ed944178574e36697b7be134c503d3f22f526d1`。沿用 [现有封面](Dispatch/Artwork/title.jpg) 与 [来源记录](Dispatch/Artwork/sources.json)。结果见 [发布检查摘要](ReleaseConfig/validation_v1.5.json) 和 [公开下载核验](ReleaseConfig/publication.json)。

- **v1.4（2026-11-26）**。补丁为 `龙城之王_子非鱼汉化1.4.zip`，适用 Steam Windows 2.4.0。包含新版运行时词库、更新的 HTML 页面和沿用的贴图，使用同一个中文版 EXE 安装和启动。ZIP 共 371 个文件，CRC 和全部清单哈希通过。
- [v1.4 发布页](https://github.com/zfyu222/king-of-dragon-pass-hanhua/releases/tag/v1.4)。SHA-256 为 `57f1962b69018ae2bd25bfb6ffd0778389eb3aa5019ff2abfe824f46cde15382`。沿用 [现有封面](Dispatch/Artwork/title.jpg) 与 [来源记录](Dispatch/Artwork/sources.json)。结果见 [发布检查摘要](ReleaseConfig/validation_v1.4.json) 和 [公开下载核验](ReleaseConfig/publication.json)。

- 当前版本：`Dispatch/龙城之王_子非鱼汉化1.3.zip`；中文名称统一为“龙城之王”。历史 v1.0、v1.1、v1.2 保留。
- 支持：Steam v2.4.0，Windows。
- 发布页：https://github.com/zfyu222/king-of-dragon-pass-hanhua/releases/tag/v1.3
- v1.3 发布时的匿名下载校验已通过。SHA-256 为 `619788d768b84c81cd583d7a4fddcc60f00206f426ec3116c3ad91bc023a9777`。GitHub 下载资产使用 `King-of-Dragon-Pass_CN_1.3.zip`，显示名和本地 ZIP 使用中文名。
- 百度网盘分享 King-of-Dragon-Pass：https://pan.baidu.com/s/5xKG8bFszi_wB9yFgSxNV9g
- 腾讯文档反馈：https://docs.qq.com/sheet/DTkxSTUVQS1Ntd1FR?tab=BB08J2
- 载荷：3个原生运行文件、348个已译HTML目标、12张汉化贴图及一个等长Logo像素补丁；ZIP内共368个载荷/脚本文件，另附说明、清单与校验和。原始游戏文件、备份和开发日志不分发。
- 安装适配器：`ReleaseConfig/install.ps1`。解压游戏根目录后双击启动；自动校验全部文件、保存原件并在异常时回滚。旧中文页面没有原件备份时，卸载调用Steam恢复。原生资源包只分发替换像素，严格校验版本、偏移、长度与最终哈希，不分发完整原资源包。
- v1.3构建入口：`ReleaseConfig/build_v13.py`；发布启动适配器：`ReleaseConfig/launch.ps1`，无需本机工程目录或开发运行环境，等待旧启动器自然退出并用Toolhelp核验实际DLL。公开发布证据见 `ReleaseConfig/publication.json`，四份正式导出的发布检查见 `ReleaseConfig/release_checks_v1.3.json`。汉化封面位于 `Dispatch/Artwork/title.jpg`，以Steam官方主视觉为参考，主对话内置绘图制作并检查“龙城之王 子非鱼汉化”文字；来源和视觉检查见同目录sources.json。封面用于仓库首页与发布页，不进入补丁安装载荷。
- 验证：30个完整运行时样例及变量、完整性与边界断言通过；本次发布适配器在隔离副本完成全新安装、重复安装、恢复、旧版升级和异常内容拒绝。见 `ReleaseConfig/installation_validation.json`、`ReleaseConfig/zip_validation.json`。真实游戏目录未改动。
- 真实限制：本次实机复测仍pending，按单独发布授权经共同release-check；不伪造实机通过。6972处遗漏资源字段及20条完整组合句已正式翻译；219个同源多译键与67个派生变体因显示Hook缺少资源身份未强行合入；地图Storm Mts.仍英文；部分图片底纹和其他分辨率引擎引用保留此前待验证记录。
- 图片标题：人类提供的新名称作为产品标题覆盖，原正式图片CSV保持不变；仅四种Logo尺寸派生新载荷。使用新版清字→逐图检查→绘字→逐图检查，两阶段共用4个图片ID预算；记录位于ImagePatch/title-*-20261029。

## 截图漏翻修复（2026-10-29）

已生成 `Repack/Feedback_20261029/KoDPCNHook/`。修复人物提示、史书多句、婚礼氏族历史、劫牛/士气与战报混合标签；增量8个完整战报模板经过正式API流程与独立审校导出。22个离线样例和361目标的隔离安装/恢复通过，实机复测仍待用户测试。详见 `FEEDBACK_TEST_20261029.md` 与 `Analysis/FEEDBACK_FIX_20261029.md`。

2026-10-30 再次扫描1760个场景，修正旧提取器将变量操作数当UTF-8及NUL终止文本的问题，确认6972处遗漏资源字段（其中281处操作数含NUL），替代此前6692处不完整候选统计。字段保留场景、偏移、长度及原字节哈希；不是6972个独立句子。隔离项目 `TranslateFiles/opal-complete-20261030/` 已经API全文术语审校、试译、正文及完整独立审校，正式导出6972条，最终校验通过；源SHA-256 `1f4d9ec1fd18873bae9eba995d0e21a4e10da1d62d4987206de4d53421750bee`，译文SHA-256 `5bc5e1316572debb8490374ca6468f67d6d251d569ed9372e48a140317b3856a`。主语料34421条及主状态保持原样。运行时合入与新截图回归尚未完成，不能据此宣称游戏内全部修复。

REA + Ghidra原生证据见 `Analysis/native_opal_control_evidence_20261030.json`：`01`后两个字节为大端参数，`BAxx`只改变指代/性别、不输出文本，`03/04`为His/Her、his/her，`05/06`为He/She、he/she，`07`为man/woman，`08`为him/her。3条所有格争议据此定向复核，其余审校结论保留。

2026-10-30 新测试包已生成于 `Repack/LeakFix_20261030/`，双击 `开始测试.cmd` 安装并启动；没有自动启动或修改用户游戏。匹配器支持任意01操作数、03–08代词、BA零输出、开头变量、变量重排及完整句优先组合；增加有界回溯与运行时缓存。修正printf末尾占位符越界多写NUL造成整段后半截消失的问题。补充20条正式审校的完整医疗/史册模板，保护人数及氏族/季节顺序。

最终离线29个正向样例（含全部新截图英文）及完整战报人数/末尾、未知英文、错误数值、长文本边界、操作数NUL/高字节、变量重排和所有格断言通过；字节分支3项测试通过。测试包373个文件校验通过，361个资源目标的8项隔离安装/升级/恢复与拒绝损坏检查通过，当前v1.1资源均是安装器可接受输入。实机字体、排版和存档仍待用户测试，未重新发布。详细结果见 `Analysis/feedback_delivery_20261030.json`、`Analysis/runtime_matcher_20261030.txt`、`Analysis/feedback_install_validation_20261030.json`。

当前构建使用40313个无歧义源键及6549个随机分支变体。显示Hook没有场景/字段身份，219个同源多译键和67个冲突派生变体未强行选择译文，见 `Analysis/DICTIONARY_CONFLICTS_20261030.json`；因此不能承诺全游戏零漏翻。图片、标题和安装资源沿用v1.1已制作载荷；公开v1.1 ZIP哈希保持 `90f52db229051f14ab0248ffcec6b594a24e4baa346b687fa7a8a1d40ae2af8a`。

## 版本记录
- 2027-01-01 - v1.5 修复 `BaseController + 0x104` 未初始化导致的知识界面“历史与文化”闪退，消除 Hook 安装/字体/句柄/VEH/启动器多处并发与稳定性隐患；重建 103 个 HTML 恢复全部符文图标、手册图标与交叉内链；完成 12 项隔离安装/升级回放、本地同步与公开正式发布。
- 2026-11-26 - v1.4 回填净修改的 2,570 条主译文，更新词库和 171 个 HTML，完成隔离升级回放并同步本机 Steam 安装。
- 2026-10-30 - 制作v1.3发布包，根目录统一使用“龙城之王_中文版.exe”；首次自动安装，已完整安装则直接启动。安装/启动CMD不再作为玩家主入口，保留卸载CMD。368个载荷和脚本、371个ZIP条目校验通过；实际安装器8项隔离回放、生产安装判定分支5项假游戏回放通过。既有文本不改写；实机检查仍按真实记录保留pending，不把隔离回放当作游戏实测。
- 2026-10-30 - 按新发布规范生成统一入口候选 `Repack/UnifiedEntry_20261030/龙城之王_中文版.exe`，位于包根目录，与原游戏EXE同级。按当前资源哈希判定是否需要自动安装，已完整安装则跳过安装直接启动；候选说明突出必须使用中文版EXE。通用生成器位于发布技能scripts/build_chinese_launcher.ps1。编译、中文/空格路径调用及缺失/完整/变化资源状态的隔离检测通过，未启动真实游戏；候选没有重新发布，当前公开v1.2 ZIP保持原样。配置见ReleaseConfig/launcher.json，验证见Analysis/unified_entry_validation.json。
- 2026-10-30 - 制作v1.2对外发布补丁，纳入6972处遗漏语料、20条组合句、动态匹配与截断修复；便携启动入口核验实际DLL，安装回放及ZIP校验通过。
- 2026-10-30 - 新截图8032定位为旧补丁仍在运行：进程16888实载Feedback_20261029 DLL，非LeakFix_20261030。新增统一入口“开始汉化测试.cmd”，旧/新测试CMD均转向此入口；校验载荷、拒绝已有游戏、等待旧watcher自然退出，启动后按Toolhelp SNAPMODULE32核验DLL路径（兼容Windows PowerShell 5.1读取WOW64模块）。只执行CheckOnly诊断，没有关闭、注入或启动用户游戏。截图整段双段正文加入离线回归，30个正向样例通过，当前新版游戏实载仍待用户重启确认。
- 2026-10-30 - 完成6972处遗漏字段与20条完整组合句正式翻译；修复Opal变量、代词、随机分支字节和printf截断，交付LeakFix_20261030本地测试包，29样例及隔离安装通过，实机待测。
- 2026-10-30 - 发布v1.1，名称改为龙城之王；更新四尺寸Logo、漏翻修复词库和可升级/卸载的玩家安装脚本。
- 2026-10-29 - 完成新版回填测试包：正文/HTML 重建、图片 v12–v15 美化、动态图文适配与原生自检、361 个目标的隔离安装和恢复验证；交付双击测试与恢复入口，未发布 ZIP、未冒充实机通过。
- 2026-10-28 - 接手重汉化：核清 28 次历史中断请求，保留未知用量与预算；正规恢复 4 条停止项，完成 23 条标准档争议裁决及 8 条定向复审，正式导出 34,421 条重译并通过全量及项目专用校验。旧发布包未更新。
- 2026-07-29 - 初始化汉化项目工作区（start-translate skill）。
- 2026-07-29 - 补充 Steam / 官方资料、本机资源布局与初步技术判断。
- 2026-07-29 - 完成剧情、程序、UI、帮助、手册和地图文本提取，共 34,421 条唯一文本。
- 2026-07-30 - 完成 AINiee 全量翻译，修复 32 行格式异常并通过项目专用校验。
- 2026-07-30 - 生成外挂式技术测试包：外置重建 `scenes.dat`，并以 x86 硬件断点 Hook `.s86` 运行时显示文本；原游戏文件零修改。
- 2026-07-31 - 完成透明 GDI 中文层、Marmalade 坐标/裁剪适配和多行正文匹配；实机验证主菜单、游戏管理、地图与传说页面。
- 2026-07-31 - 修复中文 overlay 界面持续闪烁：`RunCaptionOverlay` 改为仅在窗口位置/可见性变化时 `SetWindowPos`、仅 caption 实际变化时重绘，并将过期清理移出 `WM_PAINT`；重新构建 `KoDPCNHook.dll`。
- 2026-08-09 - 停用透明 overlay，改为 `CIwUIDrawableText` 排版前替换译文并使用 Marmalade 内存 TTF 原生绘制；修正 TTF 字号比例，在 1368×793 窗口验证 UI 对齐。
- 2026-08-09 - 修复农业页顾问动态提示漏译：新增多数字运行时模板和安全的数字/已知片段组合匹配，内置示例自检通过。
- 2026-08-09 - 将动态提示兜底升级为完整覆盖组合器，支持译文片段间的数字、空白、标点及纯文本组合；为农夫/耕牛需求提示增加自然中文模板，复数、单数和无数字组合自检通过。
- 2026-08-10 - 增加 Marmalade 底层字体准备 Hook，覆盖地图标签等绕过 UI caption 的文本；自动派生氏族描述别名并处理 `N/ɴ` 邻近标记，修复袭击页氏族列表、地图专名及“以……闻名/酋长/关系”动态介绍残留英文。
- 2026-08-10 - 为内置 HTML viewer 增加白名单文件重定向，仅覆盖 `Text/Manual` 的 226 个已翻译 HTML 页面，修复神话插图与手册页面不经过文字 Hook 而保留英文的问题。
- 2026-08-10 - 增加 Opal 控制码运行时模板匹配，覆盖剧情正文在氏族名、人名等变量展开后无法精确命中静态词库的问题；展开值必须能被离线词库完整翻译，否则保留整段原文以避免中英混排。
- 2026-08-10 - 修复地图底层文字生成后过早恢复英文位图字体导致的彩色乱码；中文 TTF 保持到地图批次绘制完成。新增氏族摘要结构化翻译及前导空格片段别名，覆盖“旧亲族关系/酋长/所属部族/恩惠”等多句组合。
- 2026-08-10 - 将氏族摘要解析改为“闻名首句 + 任意后续字段”，兼容主神位于酋长之前、无部族关系句等排列；新增“良马/埃尔马尔/哈兰”完整运行时自检。
- 2026-08-10 - 修复氏族摘要已被上游部分翻译时整段回退的问题：组合器接受现成中文译文片段，并以“旧亲族/埃卢苏/科利马尔/中文恩惠句”的实机混合输入进行自检。
- 2026-08-10 - 修复地图中文字体被再次当作原始位图字体处理、字号重复除以三的问题；替换字体现在按指针反向识别并复用，重启后不再生成异常的 5 号字体。
- 2026-08-10 - 放弃对 HTML viewer 不可靠的文件 Hook，改为自动备份后静态回填 348 个 `Text/_Text/Manual` 页面；验证 StormTribe mini/full 四个实际来源均为中文且无英文标题残留，并提供 `-Restore` 恢复参数。
- 2026-08-20 - 生成对外补丁 v1.0；ZIP 经解压、清单与 SHA-256 校验通过。

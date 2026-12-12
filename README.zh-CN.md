# KumiChem Skills

[English](README.md) · [安装说明](SETUP.md) · [使用示例](docs/examples.md) · [许可范围](LICENSE)

在 Codex、Claude Code 等 Agent 中使用 RNA 工具和完整研究流程。你的 Agent
负责交互、记忆、解释和本地研究文件；KumiChem 提供经过账号验证的工具与模型 API，
也支持把完整研究委托给云端 Agent。

**整套安装一次，然后直接描述任务。**你可以只调用一个工具，也可以自由组合。
API 调用不需要本地 GPU、模型权重或模型供应商 SDK，Python 客户端只用标准库。
选择本地计算或报告导出时，按相应 Skill 安装少量所需依赖。

## 让 Agent 安装

把下面这段发给 Codex 或 Claude Code：

> 阅读 https://github.com/DLeader-Inc/kumichem-skills/blob/main/SETUP.md，
> 为当前 Agent 安装完整 KumiChem Skills。保留已有凭证、本地修改和运行中的研究。
> 如果需要配置连接，问我私有配置文件的路径，不要让我粘贴 API key。

在 [KumiChem API & Skills](https://www.kumichem.ai/api-skills) 注册并生成自己的 key。
下载和安装免费；云端调用需要账号和 credits。使用本地 Agent 的订阅或 token
费用另计；委托云端 Agent 时会产生对应的模型和工具费用。开始前查询真实报价。

## 怎样提问

- **结构：**“预测 GGGAAACCC 的 RNA 二级结构，保存结构并说明使用的方法。”
- **检索：**“把我的 20 nt ASO 同时检索人类成熟 RNA 和前体 RNA，编辑距离最多 3，
  默认只返回计数；需要查看命中时我再提出。”
- **活性：**“比较我提供的几种 gapmer 化学修饰。先检查模型支持的 sugar、backbone、
  用药浓度和递送条件，然后预测活性并保留证据。”
- **完整研究：**“使用完整 ASO 研究 Skill，交互式设计人 MAP4K1 的 LNA gapmer。
  先确认转录本、修饰、模型支持的条件和预算。候选数量采用可修改的默认值。”
- **重新计算：**“按指定历史研究的输入和方法 replay，在新目录计算并记录差异。
  已退役的模型不能悄悄替换后声称精确复现。”

MAP4K1、LNA 和候选数量都只是示例，可以修改。完整研究默认交付 PDF，按要求交付
Word，保留 Markdown 源稿、证据、图片和审阅记录。完整模板的商业使用受下述许可约束。

## 有哪些工具

共 26 个 Skills，能力清单见 [English README](README.md#included-capabilities)。
包括 ASO 活性、双库序列检索、RNA 二级结构、siRNA 候选、CDS 优化、寡核苷酸 QC
与修饰表达、GWAS/gnomAD、DNA 约束优化、SHAPE/DMS 数据处理，以及 Orthrus、
NA-MPNN、structRFM、RiboDiffusion、mRNABERT、DERNA、RhoDesign、ClinASO、eSkip2、Saluki、Optimus5Prime、Orthrus+MLM6-track 和 UTR-LM 的接口。
还包含 ASO／siRNA／mRNA 的完整研究流程和可委托托管 Agent 的 API 客户端。

Agent 必须先发现在线工具和 schema。安装 Skill 不代表账号自动获得所有模型或托管
研究权限。预测值的单位、方向和适用范围分别说明；活性／毒性排序不等于绝对安全或
疗效判断，序列互补命中也不等于已实验证明的脱靶。

## 商业使用与许可

- **单工具 Skills、客户端和 Python 辅助代码：MIT，允许商业使用。**
- **完整研究指令与模板文档：CC BY-NC 4.0，商业使用需另行获得 DLeader 授权。**
  包括三个完整研究入口、replay 方法和历史模板快照；同目录 Python 代码仍为 MIT。
- API credits 用于购买计算，不自动包含完整模板的商业许可。云端托管服务另外遵循
  平台服务条款和账号授权。

逐文件范围见 [LICENSE](LICENSE)、[licensing.json](licensing.json) 和各包 manifest。
这是一套混合许可发布，不能把整个仓库宣传为允许商用的 MIT 项目。模型权重和服务端
实现不在本仓库中，第三方依赖仍遵循其原许可证。

## 更新与隐私

官网安装的套件每天在新任务前检查兼容更新。通过 GitHub、Skills CLI 或插件安装的副本由原
管理器更新，API 更新器不会覆盖它们；插件是否自动更新取决于宿主设置。运行中的
研究冻结版本，不覆盖本地修改，不更改已接受任务的来源地址。

API key 存在私有配置／环境中，不写入 prompt 或报告。云端计算会接收必要输入；
本地记忆由宿主管理。委托托管 Agent 时使用服务端既有存储策略。详情见
[PRIVACY.md](PRIVACY.md) 和 [平台条款](https://api.kumichem.ai/api/terms)。

安装与客户端问题可在 [Issues](https://github.com/DLeader-Inc/kumichem-skills/issues)
提交；商业模板授权联系 [DLeader](https://www.dleader.co.jp/)。

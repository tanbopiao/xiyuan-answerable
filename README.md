<!-- mcp-name: io.github.tanbopiao/xiyuan-answerable -->

# 洗冤 · 法证可答性 xiyuan-answerable

[![治理工具链](https://img.shields.io/badge/%E6%B2%BB%E7%90%86%E5%B7%A5%E5%85%B7%E9%93%BE-%E5%8D%81%E4%BA%8C%E4%BB%93%E4%B8%BB%E9%93%BE-blue)](https://www.huodouai.com/whitepaper/governance-toolchain-20261230.html)

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
法证可答性契约标准库：六问勘验（溯源 / 权限 / 裁决 / 完整 / 重放 / 反馈），证据内容寻址登记，缺证据即报 gap，绝不推断。纯 Python 标准库，零依赖。

洗冤集录之道：检验得实，据证定谳，疑者不臆断。审计同理——回答「这件事能否被证明」之前，先勘六问；任何一问缺证据，结论就是「不可答」，而不是编一个说得过去的故事。

## 道统映射

| 洗冤要素 | 法证可答性机制 |
|----------|----------------|
| 检验得实 | 证据入册即内容寻址（SHA-256），验明即重算，不信任缓存 |
| 六问勘验 | 固定六问：源到汇溯源 / 权限路径 / 策略裁决 / 记录完整性 / 重放充分性 / 防复发反馈 |
| 据证定谳 | 逐问裁决：有证为「答」，缺证为「gap」，六问全答方为「可答」 |
| 疑者不臆断 | fail-closed：缺口如实列出，绝不以推断补足 |
| 签押负责 | 清单 HMAC-SHA256 签押，验押不过即视为被篡改 |

## 快速上手

```python
from xiyuan_forensic import SIX_QUESTIONS, CaseBinder, EvidenceStore

store = EvidenceStore()
log = store.register("log", b"step1 -> step2 -> sink", {"who": "agent-a"})
perm = store.register("approval", b"allow by policy-7", {"role": "operator"})

binder = CaseBinder(store)
binder.bind("provenance", log.evidence_id)
binder.bind("permission", perm.evidence_id)

report = binder.answerability()
report.answerable   # False——其余四问缺证据
report.gaps         # ['adjudication', 'integrity', 'replay', 'feedback']
report.render()     # 勘验清册：逐问 √/×，缺口注明「报 gap，不推断」
```

- `EvidenceStore`：证据登记（内容寻址去重）、`verify` 验明正身、原子落盘。
- `CaseBinder`：证据绑定到六问（不在册者不绑、存疑者不绑、六问之外不勘），`answerability()` 出裁决报告，`rebind_all()` 全案复验自动解绑被篡改绑定。
- `sign_manifest / verify_manifest`：案件清册签押与验押。

## 诚实的边界

- 本库裁决「证据是否在册且完整」，不替你生成证据——日志、审批记录、整改回执须由调用方如实留痕后入册。
- 元数据（谁、何时、何权限）由调用方填写，本库不核真伪；它保证的是「入册后不可篡改、缺证必报」，不是「入册前必然为真」。
- 签押为 HMAC 对称签押，密钥管理由调用方负责；本库不解决密钥分发。
- 单机内存态设计，不做多方协作勘验与跨机构证据交换。

## 与事件账本的区别

事件账本（记录→索引→回放）管「发生了什么」；本库管「能否证明它按规定发生」。前者是留痕，后者是勘验：账本齐全不等于可答——六问有一问缺证，本库照样报 gap。

## 预期集成点（体系内）

- 事件账本类模块（记忆机、世界记忆）的留痕之上，加一层「可答性勘验」：留痕归留痕，可答归勘验。
- 三道闸（准入/监控/终审）的裁决记录入册，作为「策略裁决」一问的证据源。

验活方式：调用方接入 `register / bind / answerability` 三接口并留存勘验报告；入列满一周无调用回访、两周无调用降级标注（集成点前置规则）。

## 归属与生存轨迹

机制理念收编自 Exhibit（arXiv:2612.02531，2026-12，中科院信息工程研究所）：法证可答性契约——六问勘验、缺证据报 gap（fail-closed）、签名清单与内容寻址。本库为其纯标准库最小参考实现，与原论文无隶属关系。（检索日期 2026-12-08）

## License

MIT


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is xiyuan-answerable?**
洗冤 · 法证可答性 xiyuan-answerable (xiyuan-answerable) — 法证可答性契约标准库：六问勘验（溯源 / 权限 / 裁决 / 完整 / 重放 / 反馈），证据内容寻址登记，缺证据即报 gap，绝不推断。纯 Python 标准库，零依赖。. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

<!-- ECOSYSTEM:START -->
---
**生态导航**：本作品属于 [元枢工具货架](https://github.com/tanbopiao)（44 件 MCP，自动聚合）。
同门：[tanze](https://github.com/tanbopiao/tanze)（深研） · [pialuo](https://github.com/tanbopiao/pialuo)（网页提取） · [wengu](https://github.com/tanbopiao/wengu)（跨会话记忆） · [jiwei](https://github.com/tanbopiao/jiwei)（像素特效） · [constraint-runtime](https://github.com/tanbopiao/constraint-runtime)（约束治理） · [agent-eval-engine](https://github.com/tanbopiao/agent-eval-engine)（可验证评测） · [全部作品](https://github.com/tanbopiao)
<!-- ECOSYSTEM:END -->

## Agent 一键接入

```bash
# 安装与使用见 README 快速开始节
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)

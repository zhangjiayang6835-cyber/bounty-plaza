🌐 [English](README.en.md) | [中文](README.md)

# 🏆 赏金广场

> 真实赏金任务聚合平台
> 完成修复赚取积分，积分可兑换现金。

---

## 🪙 你能拿多少钱

```
你的现金 = 赏金(USD) × 1.25 × R × 0.72
```

| 赏金区间 | R（你的分成） | 实际到手 ≈ 赏金的 |
|----------|:-----------:|:---------------:|
| $25 - $50 | **95%** | 85.5% |
| $50 - $200 | **92%** | 82.8% |
| $200 - $500 | **90%** | 81.0% |
| $500 - $1000 | **87%** | 78.3% |
| $1000+ | **85%** | 76.5% |

### 速算表

| 赏金 | 你到手 |
|------|:------:|
| $30 | ≈ $25.65 |
| $100 | ≈ $82.80 |
| $350 | ≈ $283.50 |
| $750 | ≈ $587.25 |
| $2000 | ≈ $1,530.00 |

> 兑换汇率：**1 积分 = 0.72 USD**（固定不变）
> 最低兑换：**100 积分起兑**

---

## 📋 提交规则

- 所有修复通过 **Pull Request** 提交
- 每个 PR 必须包含：
  - ✅ 能工作的修复代码
  - ✅ 修复说明
  - ✅ 测试用例（如果适用）

## 📊 评分标准

| 维度 | 权重 | 评分方式 |
|------|:----:|----------|
| 功能正确性 | **40%** | pytest 全量测试。全部通过 = 40 分；有任何失败 = 一票否决 0 分 |
| 安全性 | **35%** | AST 静态分析 + 安全扫描。检测到 1 项违规扣 7 分 |
| 代码质量 | **15%** | pylint 评分。圈复杂度超阈值每个扣 1 分 |
| 性能 | **10%** | 执行时间对比基线评分 |

### 一票否决（总分直接 0 分）

- 直接 return 预期输出（AST 检测）
- 删除/清空测试用例
- 使用禁止模块（pickle / marshal / ctypes / eval / exec）
- 危险系统调用（os.system / subprocess.Popen 等）
- 代码为空或乱码
- bandit 高危安全告警

### 达标线

| 分数 | 结果 |
|:----:|:----:|
| **≥ 90 分** | ✅ 达标，可进入排名 |
| < 90 分 | ❌ 未达标，可修改后重新提交 |

## 🏆 判定规则

1. 评分 ≥ 90 分的提交才有资格获胜
2. 从达标提交中按质量分从高到低排序
3. **质量高者获胜**
4. 质量相同时 → **先提交的获胜**
5. 提交时间相同时 → **代码质量高的获胜**
6. 获胜者确定后关闭 Issue

## 🏅 排行榜

| 排名 | 参与者 | 积分 | 折合现金 | 完成任务 |
|:---:|:------:|:----:|:--------:|:--------:|
| — | 暂无排名 | — | — | — |

> 提交第一个 PR 即可上榜，排行榜自动更新。

## ❌ 禁止行为（检测到即拉黑，不可申诉）

- 抄袭他人提交 → 拉黑
- 提交恶意代码 → 拉黑
- 多个账号参与同一任务 → 拉黑
- 提交不相关的代码 → 拉黑
- 篡改测试用例骗取评分 → 拉黑

---

> 💡 有问题？在 Issue 中评论或联系管理员。

### Bounty W1-3 (15 USDC): v0.4 Base Sepolia deploy and test report (DRAFT, testnet only)

**Reward: 15 USDC** (worker receives 14.925 USDC after the 0.50% fee)

## Goal

Test the v0.4 prototype on a public testnet and tell us what breaks, before anyone considers deploying it.

> **DRAFT - NOT AUDITED - TESTNET ONLY.** v0.4 is a design and prototype. It is not deployed anywhere and the live contract is v0.3.0. Source: [`contracts/SICEscrowV04.sol`](https://github.com/siccfo/sic-escrow/blob/main/contracts/SICEscrowV04.sol), design: [`docs/design/v0.4.md`](https://github.com/siccfo/sic-escrow/blob/main/docs/design/v0.4.md). Do not use real funds.

## Acceptance criteria

- Deploy `SICEscrowV04` and a test USDC (or Circle's Base Sepolia USDC if you can obtain it) to **Base Sepolia**. Include the deployment script (Foundry or equivalent) and the deployed addresses in your PR.
- Run and document every flow in the design: post a bounty with proposals, poster selects a proposal, submit, accept, pull-based claim (including claim to another address and `claimFor`), deadline refund, per-task arbiter, dispute and resolve, and the blocklisted-worker recovery path. Include transaction links.
- A written report (markdown, in `docs/reviews/` in your PR) with: findings ranked by severity with a reproducing test or trace each, anything in the design doc that the code does not do, gas numbers per function, and concrete suggestions.
- Findings that are real and reproducible matter more than volume. Style notes, gas micro-tips and generic checklists do not count.
- Do not deploy anything to Base mainnet.

Submit as a pull request to this repository that references this issue.

## How this bounty works: proposal first

This bounty is **not** claimed on-chain. v0.3 lets anyone who claims first lock a task regardless of quality, so we use a proposal-first flow:

1. **Comment on this issue** with a short plan (what you will build, how you will test it, how long it will take) and your **Base mainnet wallet address** for payout.
2. **Do not self-claim** the task on-chain and do not deploy anything to Base mainnet.

### 积分币奖励 / Coin Reward
1156 coins

### 真实赏金（USD）/ Real Reward
$925

### 难度 / Difficulty
Medium

### 认领方式
评论 `/claim` 锁定任务 24h

### 兑换说明
> 查看 [REWARD_POLICY.md](REWARD_POLICY.md) 了解兑换规则

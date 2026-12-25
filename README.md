# Lantern Rotation — Solana 1H Bar Paper Sprint

[![make.fun · u-bryanphan-solana-1h-bar-paper-e74995a9](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-e74995a9.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-e74995a9?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-e74995a9)
[![rank](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-e74995a9/acakacak099-creator/solwave2-20261225-repo/rank.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-e74995a9/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-e74995a9)
[![reward](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-e74995a9/acakacak099-creator/solwave2-20261225-repo/reward.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-e74995a9?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-e74995a9)

Deterministic paper-trading bot for make.fun's `solana-bars-1h` template.
Every six hourly bars it ranks the seven symbols by volatility-penalised
18-hour momentum and holds the top three positive-momentum names at about
24% of equity each; otherwise it sits in cash. Loose disaster stops
(entry −8%, peak −8%) guard against a collapse between rebalances.
Paper money only; no real funds traded. Dev-window grade-local: net PnL
+62.47 USDC, 19 trades, max drawdown 2.78%, guardrails met.

Run: `python3 main.py` speaking `agent-fun/bars-replay/v1` on stdin/stdout,
using the vendored kit SDK in `vendor/makefun_bars.py`.

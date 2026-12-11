# 虚拟币价格行情监控 crypto-monitor

每小时自动抓一次主流虚拟币的价格，记进仓库，越过提醒价就报警。零依赖 Python，只用标准库。

## 监控什么

`coins.json` 里的 10 个币：BTC、ETH、SOL、BNB、XRP、DOGE、ADA、TRX、AVAX、LINK。数据来源是 CoinGecko 免费公开接口，无需注册、无需 API key。

每次运行记录：时间（UTC）、币种、美元价、人民币价、24 小时涨跌，全部追加到 `data/prices.csv`。

## 本地运行

```bash
python -m monitor.run         # 抓一次最新价，记下来，打印行情表和提醒
python -m monitor.run --show  # 只看上次保存的价格，不联网
```

## 价格提醒

`thresholds.json` 里可以改每个币的提醒价（美元）。价格高于 high 或低于 low 时，运行会打印提醒。现在的数字只是示例，按自己想法改。

## 自动运行

`.github/workflows/hourly.yml` 每小时自动运行一次，抓完自动提交回仓库。也可以在仓库的 Actions 页面点 **Run workflow** 手动触发一次。

注意：GitHub 会在仓库 60 天无人活动后自动停掉定时任务，偶尔动一下仓库就能保持它一直跑。

## 声明

价格只是市场行情信息，不是投资建议。虚拟币价格波动很大，请自己判断风险。

## 测试

```bash
python -m unittest discover -s tests -v
```

测试只测解析和提醒逻辑，不联网。

## License

MIT

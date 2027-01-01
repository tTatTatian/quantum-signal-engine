# FreqAI research environment

Manually dispatch the FreqAI research environment workflow with an exact published Freqtrade release. The job uses Python 3.12 in a separate virtual environment, installs the FreqAI extra, checks imports and dependency consistency, and records resolved dependencies. No trading command, exchange credentials, or market orders are used.

A successful smoke test is not model validation. The release and Python compatibility must be verified before pinning a production research environment. Exact ETH/USD and ETH/BTC availability and calendar-month alignment require separate checks. EUR/USD remains on the independent Forex adapter. Do not run Freqtrade trade, including dry-run, as part of this workflow.

Training, strategy implementation, historical datasets and model promotion remain separate tasks.

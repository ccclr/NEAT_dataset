# Overall Latency Data

This dataset combines cross-chain message records from Axelar, CCIP v1, CCIP v2, and LayerZero V2 with measurements from NEAT. It supports comparisons of median and tail latency across protocols for each of six destination chains.

## Repository layout

```text
NEAT_dataset/
├── README.md
├── restore.py
├── SHA256SUMS
├── raw/
│   ├── axelar/
│   │   ├── messages/
│   │   └── solana-transfers/
│   ├── ccip-v1/
│   │   ├── messages/
│   │   ├── commit-matches/
│   │   └── source-finality/
│   ├── ccip-v2/
│   │   ├── messages/
│   │   ├── import.json
│   │   └── receipt-timing.csv
│   ├── layerzero-v2/
│   │   └── messages/
│   └── neat/
│       ├── messages/
│       └── directions.csv
└── statistics/
    ├── destination_comparison.csv
    ├── cdf.csv
    └── cdf_summary.csv
```

[`raw/`](raw/) contains message records and supporting data grouped by protocol. The tables in [`statistics/`](statistics/) are ready to use directly.

## Restore the raw data

Download and extract the repository ZIP or clone the repository. Allow about 18 GB of additional free space for the restored CSVs. You need Python 3.8 or later and the Zstandard command-line tool (`zstd`). Install Zstandard with `brew install zstd` on macOS or `sudo apt install zstd` on Debian or Ubuntu.

From the repository root, run

```sh
python3 restore.py
```

The script restores all 26 compressed CSVs alongside their archives. It reads single `.csv.zst` files directly and joins numbered parts in order during decompression. For example, it combines `arbitrum__base.csv.zst.part-000` through `part-006` into `raw/layerzero-v2/messages/arbitrum__base.csv`.

The script checks each restored CSV against [`SHA256SUMS`](SHA256SUMS) before saving it. It keeps the archives and verifies existing CSVs on subsequent runs. A successful run ends with `Verified all 26 CSVs.`

If a part is missing or corrupt, download the affected archive or parts again and rerun the command. If an existing CSV fails verification, move it aside first. The script never overwrites an existing CSV.

## Latency statistics

| File | Contents |
| --- | --- |
| [`destination_comparison.csv`](statistics/destination_comparison.csv) | Sample counts, P50, and P95 by protocol and destination chain. |
| [`cdf.csv`](statistics/cdf.csv) | Empirical cumulative distribution functions (CDFs). Each row gives a latency, the number of samples at or below it, the group size, and the cumulative probability. |
| [`cdf_summary.csv`](statistics/cdf_summary.csv) | Sample counts, zero-latency counts, P50, P95, P99, and maximum latency by protocol and destination chain. |

Latency values are in seconds. The CSV label `binance` denotes BNB Chain. The `NEAT` series subtracts the measured interval from certificate generation to the start of submission from each message's proposer-to-acceptance latency.

# AWS Cost Analysis Tool

A CLI tool for analyzing AWS costs using the Cost Explorer API. Supports grouping by service, region, account, and Tag, with customizable time ranges.

## Prerequisites

- Python 3.8+
- AWS credentials configured (`~/.aws/credentials` or environment variables)
- IAM permissions: `ce:GetCostAndUsage`, `ce:GetCostForecast`, `ce:GetTags`
- [Cost Explorer enabled](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-enable.html) in your AWS account
- Cost Allocation Tags activated in AWS Billing console (for tag-based analysis)

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Default: cost by service (last 3 months)
python3 cost_analysis.py

# Custom time range
python3 cost_analysis.py --start 2026-01-01 --end 2026-04-01

# Full analysis (service + region + account + daily trend + forecast)
python3 cost_analysis.py --all --daily --forecast
```

### Tag-based Analysis

```bash
# List available Cost Allocation Tag keys
python3 cost_analysis.py --list-tags

# Group cost by a Tag key
python3 cost_analysis.py --tag-key Environment

# Filter by specific Tag value, show service breakdown
python3 cost_analysis.py --tag-key Environment --tag-value production

# Tag + Service dual-dimension analysis
python3 cost_analysis.py --tag-key Project --tag-service

# Analyze costs across ALL available tags
python3 cost_analysis.py --all-tags

# Analyze costs across all tags with custom date range
python3 cost_analysis.py --all-tags --start 2026-01-01 --end 2026-04-01
```

### Project-level Analysis

```bash
# Show all tag dimensions for a specific project
python3 cost_analysis.py --project my-app

# Project analysis with custom date range
python3 cost_analysis.py --project my-app --start 2026-01-01 --end 2026-04-01

# Project analysis with CSV export
python3 cost_analysis.py --project my-app --export project_cost.csv
```

### Export

```bash
# Export results to CSV
python3 cost_analysis.py --tag-key Environment --export cost_by_env.csv
```

## CLI Options

| Option | Description |
|---|---|
| `--start` | Start date (YYYY-MM-DD), default: 3 months ago |
| `--end` | End date (YYYY-MM-DD), default: today |
| `--tag-key` | Group costs by specified Tag key |
| `--tag-value` | Filter by Tag value (requires `--tag-key`) |
| `--tag-service` | Dual-dimension: Tag + Service (requires `--tag-key`) |
| `--list-tags` | List available Cost Allocation Tag keys |
| `--all-tags` | Analyze costs across all available Tag keys |
| `--project` | Filter by Project tag, show all tag dimensions for that project |
| `--daily` | Show daily cost trend (last 30 days) |
| `--forecast` | Show cost forecast |
| `--all` | Run all analyses (service, region, account) |
| `--export` | Export results to CSV file |

# AWS Cost Analysis Tool

A CLI tool for analyzing AWS costs using the Cost Explorer API (boto3). Supports grouping by service, region, account, and Cost Allocation Tags, with customizable date ranges.

## Features

- **Cost by Service** — breakdown by AWS service (EC2, S3, RDS, etc.)
- **Cost by Region** — see cost distribution across AWS regions
- **Cost by Account** — multi-account cost visibility
- **Cost by Tag** — group costs by any Cost Allocation Tag key
- **Tag + Service** — dual-dimension cross analysis
- **All Tags** — iterate all available tags and show cost per tag
- **Project Filter** — filter by `Project` tag, show service + all tag dimensions
- **Daily Trend** — last 30 days daily cost with visual bar chart
- **Cost Forecast** — future cost prediction via Cost Explorer API
- **CSV Export** — export results for further analysis
- **Custom Date Range** — flexible `--start` / `--end` date parameters

## Prerequisites

- Python 3.8+
- AWS credentials configured (`~/.aws/credentials`, environment variables, or IAM role)
- IAM permissions required:
  - `ce:GetCostAndUsage`
  - `ce:GetCostForecast`
  - `ce:GetTags`
- [Cost Explorer enabled](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-enable.html) in your AWS account
- Cost Allocation Tags [activated in AWS Billing console](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/activating-tags.html) (for tag-based analysis)

## Setup

```bash
git clone https://github.com/LiboMa/aws-example-cost-management.git
cd aws-example-cost-management
pip install -r requirements.txt
```

## Usage

### Basic Analysis

```bash
# Default: cost by service (last 3 months)
python3 cost_analysis.py

# Custom date range
python3 cost_analysis.py --start 2026-01-01 --end 2026-04-01

# Full analysis: service + region + account + daily trend + forecast
python3 cost_analysis.py --all --daily --forecast

# Full analysis with custom date range
python3 cost_analysis.py --all --daily --forecast --start 2026-01-01 --end 2026-04-01
```

### Tag-based Analysis

```bash
# List available Cost Allocation Tag keys
python3 cost_analysis.py --list-tags

# Group cost by a specific Tag key
python3 cost_analysis.py --tag-key Project
python3 cost_analysis.py --tag-key Environment
python3 cost_analysis.py --tag-key Owner

# Group by Tag with custom date range
python3 cost_analysis.py --tag-key Project --start 2026-01-01 --end 2026-04-01

# Filter by specific Tag value, show service breakdown
python3 cost_analysis.py --tag-key Environment --tag-value production

# Tag + Service dual-dimension analysis
python3 cost_analysis.py --tag-key Project --tag-service

# Analyze costs across ALL available tags
python3 cost_analysis.py --all-tags
python3 cost_analysis.py --all-tags --start 2026-01-01 --end 2026-04-01
```

### Project-level Analysis

```bash
# Filter by Project tag, show service + all tag dimensions
python3 cost_analysis.py --project my-app

# Project analysis with custom date range
python3 cost_analysis.py --project my-app --start 2026-01-01 --end 2026-04-01

# Project analysis with CSV export
python3 cost_analysis.py --project my-app --export project_cost.csv
```

### Export

```bash
# Export to CSV
python3 cost_analysis.py --export cost_report.csv
python3 cost_analysis.py --tag-key Environment --export cost_by_env.csv
python3 cost_analysis.py --all-tags --export cost_by_tags.csv
```

## CLI Options

| Option | Description |
|---|---|
| `--start` | Start date (`YYYY-MM-DD`), default: 3 months ago |
| `--end` | End date (`YYYY-MM-DD`), default: today |
| `--tag-key` | Group costs by specified Tag key |
| `--tag-value` | Filter by Tag value (requires `--tag-key`) |
| `--tag-service` | Dual-dimension: Tag + Service (requires `--tag-key`) |
| `--list-tags` | List available Cost Allocation Tag keys |
| `--all-tags` | Analyze costs across all available Tag keys |
| `--project` | Filter by `Project` tag, show service + all tag dimensions |
| `--daily` | Show daily cost trend (last 30 days) |
| `--forecast` | Show cost forecast (next ~2 months) |
| `--all` | Run all dimension analyses (service, region, account) |
| `--export` | Export results to CSV file |

## Important Notes on Tags

### Why are my tag values empty?

If you see output like `Project$` with no value, it means your resources are **not tagged** with that key. The tag exists as a Cost Allocation Tag, but no resources have been assigned a value.

### How to fix untagged resources

1. **AWS Tag Editor** (batch tagging):
   AWS Console → Resource Groups & Tag Editor → Tag Editor → select resources → add tags

2. **Enforce tagging via IAM Policy**:
   Use `aws:RequestTag` condition to require tags on resource creation

3. **Terraform default_tags**:
   ```hcl
   provider "aws" {
     default_tags {
       tags = {
         Project     = "my-app"
         Environment = "production"
         Owner       = "team-name"
       }
     }
   }
   ```

4. **AWS Organizations Tag Policy**:
   Enforce tag standards across all accounts

### Activating Cost Allocation Tags

Tags must be activated in the AWS Billing console before they appear in Cost Explorer:
1. Go to **AWS Billing** → **Cost Allocation Tags**
2. Select the tags you want to activate
3. Click **Activate**
4. Wait ~24 hours for data to populate

## License

MIT

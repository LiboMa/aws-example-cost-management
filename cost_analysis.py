#!/usr/bin/env python3
"""AWS Cost Analysis Script - 支持按服务/区域/账户/Tag分析，支持自定义时间范围"""

import argparse
import boto3
import csv
from datetime import datetime, timedelta


def get_ce_client(region="us-east-1"):
    return boto3.client("ce", region_name=region)


def query_cost(client, start, end, granularity="MONTHLY", group_by=None, filter_expr=None):
    """通用成本查询"""
    params = {
        "TimePeriod": {"Start": start, "End": end},
        "Granularity": granularity,
        "Metrics": ["UnblendedCost", "UsageQuantity"],
    }
    if group_by:
        params["GroupBy"] = group_by
    if filter_expr:
        params["Filter"] = filter_expr
    return client.get_cost_and_usage(**params)["ResultsByTime"]


def get_cost_by_service(client, start, end):
    return query_cost(client, start, end, group_by=[{"Type": "DIMENSION", "Key": "SERVICE"}])


def get_cost_by_region(client, start, end):
    return query_cost(client, start, end, group_by=[{"Type": "DIMENSION", "Key": "REGION"}])


def get_cost_by_account(client, start, end):
    return query_cost(client, start, end, group_by=[{"Type": "DIMENSION", "Key": "LINKED_ACCOUNT"}])


def get_cost_by_tag(client, start, end, tag_key):
    """按指定 Tag Key 分组查询成本"""
    return query_cost(client, start, end, group_by=[{"Type": "TAG", "Key": tag_key}])


def get_cost_by_tag_and_service(client, start, end, tag_key):
    """按 Tag + 服务双维度分组"""
    return query_cost(client, start, end, group_by=[
        {"Type": "TAG", "Key": tag_key},
        {"Type": "DIMENSION", "Key": "SERVICE"},
    ])


def get_cost_filtered_by_tag(client, start, end, tag_key, tag_value):
    """按特定 Tag Key=Value 过滤成本，再按服务分组"""
    filter_expr = {"Tags": {"Key": tag_key, "Values": [tag_value], "MatchOptions": ["EQUALS"]}}
    return query_cost(client, start, end, group_by=[{"Type": "DIMENSION", "Key": "SERVICE"}], filter_expr=filter_expr)


def get_daily_cost(client, start, end):
    return query_cost(client, start, end, granularity="DAILY")


def get_available_tags(client, start, end):
    """获取可用的 Tag Key 列表"""
    resp = client.get_tags(TimePeriod={"Start": start, "End": end})
    return resp.get("Tags", [])


def get_cost_forecast(client, start, end):
    try:
        resp = client.get_cost_forecast(
            TimePeriod={"Start": start, "End": end},
            Metric="UNBLENDED_COST",
            Granularity="MONTHLY",
        )
        return resp
    except Exception as e:
        print(f"  预测失败: {e}")
        return None


def print_grouped_results(results, title):
    print(f"\n{'='*70}")
    print(f" {title}")
    print(f"{'='*70}")
    for period in results:
        start = period["TimePeriod"]["Start"]
        end = period["TimePeriod"]["End"]
        print(f"\n  期间: {start} ~ {end}")
        print(f"  {'名称':<50} {'费用 (USD)':>12}")
        print(f"  {'-'*63}")
        items = []
        for group in period.get("Groups", []):
            name = " | ".join(group["Keys"])
            amount = float(group["Metrics"]["UnblendedCost"]["Amount"])
            if amount > 0.01:
                items.append((name, amount))
        items.sort(key=lambda x: x[1], reverse=True)
        total = 0
        for name, amount in items:
            print(f"  {name:<50} ${amount:>11.2f}")
            total += amount
        print(f"  {'TOTAL':<50} ${total:>11.2f}")


def print_daily_results(results):
    print(f"\n{'='*70}")
    print(f" 每日成本趋势")
    print(f"{'='*70}")
    print(f"  {'日期':<15} {'费用 (USD)':>12}")
    print(f"  {'-'*28}")
    for period in results:
        date = period["TimePeriod"]["Start"]
        amount = float(period["Total"]["UnblendedCost"]["Amount"])
        bar = "█" * int(amount / 5) if amount > 0 else ""
        print(f"  {date:<15} ${amount:>11.2f}  {bar}")


def export_to_csv(results, filename):
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Period Start", "Period End", "Group", "Cost (USD)"])
        for period in results:
            start = period["TimePeriod"]["Start"]
            end = period["TimePeriod"]["End"]
            for group in period.get("Groups", []):
                name = " | ".join(group["Keys"])
                amount = group["Metrics"]["UnblendedCost"]["Amount"]
                writer.writerow([start, end, name, amount])
    print(f"  已导出到: {filename}")


def parse_args():
    parser = argparse.ArgumentParser(description="AWS 成本分析工具")
    parser.add_argument("--start", help="开始日期 (YYYY-MM-DD)，默认3个月前")
    parser.add_argument("--end", help="结束日期 (YYYY-MM-DD)，默认今天")
    parser.add_argument("--tag-key", help="按指定 Tag Key 分组查询成本")
    parser.add_argument("--tag-value", help="过滤特定 Tag Value（需配合 --tag-key）")
    parser.add_argument("--tag-service", action="store_true", help="按 Tag + 服务双维度分析")
    parser.add_argument("--list-tags", action="store_true", help="列出可用的 Tag Key")
    parser.add_argument("--all-tags", action="store_true", help="按所有可用 Tag 逐一分析成本")
    parser.add_argument("--project", help="按 Project Tag 过滤，显示该项目下所有 Tag 维度的成本")
    parser.add_argument("--daily", action="store_true", help="显示每日成本趋势")
    parser.add_argument("--forecast", action="store_true", help="显示成本预测")
    parser.add_argument("--all", action="store_true", help="运行所有分析（服务/区域/账户）")
    parser.add_argument("--export", help="导出 CSV 文件名")
    return parser.parse_args()


def main():
    args = parse_args()
    today = datetime.utcnow().date()
    first_of_month = today.replace(day=1)

    start = args.start or (first_of_month - timedelta(days=90)).replace(day=1).strftime("%Y-%m-%d")
    end = args.end or today.strftime("%Y-%m-%d")

    print(f"AWS 成本分析报告")
    print(f"分析期间: {start} ~ {end}")

    client = get_ce_client()

    # 列出可用 Tags
    if args.list_tags:
        tags = get_available_tags(client, start, end)
        print(f"\n可用的 Tag Keys ({len(tags)} 个):")
        for t in tags:
            print(f"  - {t}")
        return

    # 按项目过滤，显示所有 Tag 维度的成本
    if args.project:
        project_filter = {"Tags": {"Key": "Project", "Values": [args.project], "MatchOptions": ["EQUALS"]}}
        tags = get_available_tags(client, start, end)
        print(f"\n项目 [{args.project}] 的成本分析:")

        # 按服务分组
        results = query_cost(client, start, end,
                             group_by=[{"Type": "DIMENSION", "Key": "SERVICE"}],
                             filter_expr=project_filter)
        print_grouped_results(results, f"项目 [{args.project}] - 按服务")

        # 按每个 Tag 分组
        for tag in tags:
            if tag == "Project":
                continue
            results = query_cost(client, start, end,
                                 group_by=[{"Type": "TAG", "Key": tag}],
                                 filter_expr=project_filter)
            print_grouped_results(results, f"项目 [{args.project}] - 按 Tag [{tag}]")

        if args.export:
            export_to_csv(results, args.export)
        return

    # 按所有 Tag 逐一分析
    if args.all_tags:
        tags = get_available_tags(client, start, end)
        print(f"\n发现 {len(tags)} 个 Cost Allocation Tags，逐一分析:")
        for tag in tags:
            results = get_cost_by_tag(client, start, end, tag)
            print_grouped_results(results, f"按 Tag [{tag}] 分类的成本")
            if args.export:
                export_to_csv(results, f"cost_by_tag_{tag}.csv")
        return

    # 按 Tag Key 分组
    if args.tag_key:
        if args.tag_value:
            # 按特定 Tag 值过滤，再按服务分组
            results = get_cost_filtered_by_tag(client, start, end, args.tag_key, args.tag_value)
            print_grouped_results(results, f"Tag [{args.tag_key}={args.tag_value}] 的服务成本明细")
        elif args.tag_service:
            # Tag + 服务双维度
            results = get_cost_by_tag_and_service(client, start, end, args.tag_key)
            print_grouped_results(results, f"按 Tag [{args.tag_key}] + 服务 双维度分析")
        else:
            # 仅按 Tag 分组
            results = get_cost_by_tag(client, start, end, args.tag_key)
            print_grouped_results(results, f"按 Tag [{args.tag_key}] 分类的成本")

        if args.export:
            export_to_csv(results, args.export)
        return

    # 默认：按服务分析
    results = get_cost_by_service(client, start, end)
    print_grouped_results(results, "按服务分类的成本")
    if args.export:
        export_to_csv(results, args.export)

    if args.all:
        print_grouped_results(get_cost_by_region(client, start, end), "按区域分类的成本")
        print_grouped_results(get_cost_by_account(client, start, end), "按账户分类的成本")

    if args.daily:
        daily_start = (today - timedelta(days=30)).strftime("%Y-%m-%d")
        print_daily_results(get_daily_cost(client, daily_start, end))

    if args.forecast:
        forecast_end = (first_of_month + timedelta(days=60)).strftime("%Y-%m-%d")
        forecast = get_cost_forecast(client, today.strftime("%Y-%m-%d"), forecast_end)
        if forecast:
            print(f"\n{'='*70}")
            print(f" 成本预测")
            print(f"{'='*70}")
            print(f"  预测总费用: ${float(forecast['Total']['Amount']):.2f}")
            for item in forecast.get("ForecastResultsByTime", []):
                s, e = item["TimePeriod"]["Start"], item["TimePeriod"]["End"]
                print(f"  {s} ~ {e}: ${float(item['MeanValue']):.2f}")


if __name__ == "__main__":
    main()

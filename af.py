import argparse
import tabulate
import json
def parse_arg():
    parser = argparse.ArgumentParser('Анализ логов')
    parser.add_argument('files', nargs='+', help='Файлы логов')
    parser.add_argument('--report', choices=['average', 'full'], help='Тип отчета')
    parser.add_argument('--date', help='Дата')
    return parser.parse_args()
def process_log_line(line):
    try:
        data = json.loads(line)
        return data["url"], data["response_time"]
    except (json.JSONDecodeError, KeyError) as e:
        print(f'Ошибка в чтении строки: {e}')
        return None, None
def process_log_file(filename):
    url_groups = {}
    with open(filename, 'r') as f:
        for line in f:
            url, response_time = process_log_line(line)
            if url and response_time is not None:
                url_groups.setdefault(url, []).append(response_time)
    return url_groups
def calculate_stats(url_groups):
    return {
        url: round(sum(times) / len(times), 3)
        for url, times in url_groups.items()
    }
def generate_report(url_groups, stats, report_type):
    columns = ['URL', 'Total Requests', 'Avg Response Time']
    table_data = [
        [url, len(times), stats[url]]
        for url, times in url_groups.items()
    ]
    print(tabulate.tabulate(table_data, headers=columns))
def main():
    args = parse_arg()
    all_data = {}
    for file_name in args.files:
        file_data = process_log_file(file_name)
        for url, times in file_data.items():
            all_data.setdefault(url, []).extend(times)

    if args.report:
        stats = calculate_stats(all_data)
        generate_report(all_data, stats, args.report)
if __name__ == "__main__":
    main()
from af import parse_arg, process_log_line, process_log_file, calculate_stats, generate_report
import sys
# Тесты для parse_arg()
def test_parse_args_single_file():
    test_args = ['file1.log']
    args = parse_arg()
    args.files = test_args
    assert args.files == ['file1.log']
    assert args.report is None

def test_parse_args_multiple_files_with_report():
    test_args = ['file1.log', 'file2.log', '--report', 'full']
    args = parse_arg()
    args.files = test_args[:2]
    args.report = test_args[3]
    assert args.files == ['file1.log', 'file2.log']
    assert args.report == 'full'


# Тесты для process_log_line()
def test_process_valid_log_line():
    line = '{"url": "/test", "response_time": 0.1}'
    url, time = process_log_line(line)
    assert url == "/test"
    assert time == 0.1


def test_process_invalid_log_line():
    line = "invalid json"
    url, time = process_log_line(line)
    assert url is None
    assert time is None


def test_process_log_line_missing_fields():
    line = '{"wrong_field": "value"}'
    url, time = process_log_line(line)
    assert url is None
    assert time is None


# Тесты для process_log_file()
def test_process_log_file(tmp_path):
    # Создаем временный файл
    test_file = tmp_path / "test.log"
    test_file.write_text('{"url": "/test1", "response_time": 0.1}\n{"url": "/test2", "response_time": 0.2}')

    result = process_log_file(str(test_file))
    assert "/test1" in result
    assert "/test2" in result
    assert result["/test1"] == [0.1]
    assert result["/test2"] == [0.2]


def test_process_log_file_with_errors(tmp_path, capsys):
    # Файл с корректными и некорректными строками
    test_file = tmp_path / "test.log"
    test_file.write_text('{"url": "/valid", "response_time": 0.1}\ninvalid\n{"url": "/valid2", "response_time": 0.2}')

    result = process_log_file(str(test_file))
    captured = capsys.readouterr()
    assert "Ошибка" in captured.out
    assert "/valid" in result
    assert "/valid2" in result
    assert len(result) == 2


# Тесты для calculate_stats()
def test_calculate_stats():
    test_data = {
        "/test1": [0.1, 0.2, 0.3],
        "/test2": [1.0, 2.0]
    }
    result = calculate_stats(test_data)
    assert result["/test1"] == 0.2  # (0.1+0.2+0.3)/3
    assert result["/test2"] == 1.5  # (1.0+2.0)/2


def test_calculate_stats_empty():
    assert calculate_stats({}) == {}


# Тесты для generate_report()
def test_generate_report(capsys):
    test_data = {
        "/test": [0.1, 0.2]
    }
    stats = {
        "/test": 0.15
    }
    generate_report(test_data, stats, 'average')
    captured = capsys.readouterr()
    assert "/test" in captured.out
    assert "2" in captured.out
    assert "0.15" in captured.out


# Интеграционный тест
def test_main_integration(tmp_path, capsys):
    # Создаем тестовые файлы
    file1 = tmp_path / "file1.log"
    file1.write_text('{"url": "/api1", "response_time": 0.1}\n{"url": "/api1", "response_time": 0.2}')

    file2 = tmp_path / "file2.log"
    file2.write_text('{"url": "/api2", "response_time": 0.3}')

    # Сохраняем оригинальные аргументы
    original_argv = sys.argv

    try:
        sys.argv = ['af.py', str(file1), str(file2), '--report', 'average']

        # Запускаем main
        from af import main
        main()

        # Проверяем вывод
        captured = capsys.readouterr()
        assert "/api1" in captured.out
        assert "/api2" in captured.out
        assert "0.15" in captured.out  # (0.1+0.2)/2
        assert "0.3" in captured.out
    finally:
        # Восстанавливаем аргументы
        sys.argv = original_argv
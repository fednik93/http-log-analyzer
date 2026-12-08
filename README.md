# HTTP Log Analysis CLI

A small Python command-line utility for analysing newline-delimited JSON request logs. The project focuses on parsing, aggregation, error handling and automated testing.

## Features

- Read one or more log files.
- Group requests by URL.
- Calculate request counts and mean response times.
- Report malformed JSON or missing fields and continue processing.
- Display results in a terminal table using `tabulate`.

## Quick start

```sh
python -m pip install tabulate
python af.py example1.log example2.log --report average
```

Each input line should be a JSON object containing `url` and a numeric `response_time`, for example:

```json
{"url":"/api/example","response_time":0.125}
```

## Tests

```sh
python -m pip install pytest
python -m pytest test.py
```

The repository includes tests for parsing, aggregation, malformed input, report output and an end-to-end command-line scenario. The tests have not been independently verified by this documentation update.

## Limitations

This is a learning project. The `--date` option is parsed but not implemented as a filter, and the two accepted report modes currently produce the same table. The argument-parsing tests also need improvement to exercise the parser with controlled inputs.

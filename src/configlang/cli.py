"""Read source from standard input and print translated YAML to stdout."""

import argparse
import sys

import yaml

from .parser import ConfigError, parse_config


def main() -> int:
    """Translate stdin input and report malformed configs on stderr."""
    parser = argparse.ArgumentParser(
        description="Транслятор конфигурации, вариант 3"
    )
    parser.parse_args()
    source = sys.stdin.read()
    try:
        value = parse_config(source)
        output = yaml.safe_dump(value, allow_unicode=True, sort_keys=False)
    except (ConfigError, yaml.YAMLError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

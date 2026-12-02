"""Parse the variant 3 configuration language with the Lark toolkit."""

from pathlib import Path

from lark import Lark, Transformer, UnexpectedInput
from lark.exceptions import VisitError

GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")


class ConfigError(ValueError):
    """Describe syntax and constant evaluation errors for CLI users."""


class ConfigTransformer(Transformer):
    """Evaluate syntax nodes and resolve constants in declaration order."""

    def __init__(self):
        """Create an empty symbol table for translation-time constants."""
        super().__init__()
        self.constants = {}

    def number(self, items):
        """Convert a signed integer token into a Python integer."""
        return int(items[0])

    def constant_ref(self, items):
        """Replace a constant reference with its previously declared value."""
        name = str(items[0])
        if name not in self.constants:
            raise ConfigError(f"Неизвестная константа: {name}")
        return self.constants[name]

    def pair(self, items):
        """Return one dictionary key and its evaluated value."""
        return str(items[0]), items[1]

    def dictionary(self, items):
        """Build a dictionary and reject duplicate keys."""
        result = {}
        for name, value in items:
            if name in result:
                raise ConfigError(f"Повторный ключ словаря: {name}")
            result[name] = value
        return result

    def constant_decl(self, items):
        """Store a new constant and reject a repeated declaration."""
        name = str(items[0])
        if name in self.constants:
            raise ConfigError(f"Константа уже объявлена: {name}")
        self.constants[name] = items[1]
        return None

    def start(self, items):
        """Return the final configuration dictionary after declarations."""
        for item in reversed(items):
            if item is not None:
                return item
        return {}


def parse_config(source: str) -> dict:
    """Parse source text and return its resolved nested dictionary."""
    grammar = GRAMMAR_PATH.read_text(encoding="utf-8")
    parser = Lark(grammar, parser="lalr", start="start")
    try:
        tree = parser.parse(source)
        result = ConfigTransformer().transform(tree)
    except UnexpectedInput as exc:
        message = (
            f"Синтаксическая ошибка около строки {exc.line}, "
            f"столбца {exc.column}"
        )
        raise ConfigError(message) from exc
    except VisitError as exc:
        if isinstance(exc.orig_exc, ConfigError):
            raise exc.orig_exc from exc
        raise
    if not isinstance(result, dict):
        raise ConfigError("После объявлений ожидается корневой dict(...).")
    return result

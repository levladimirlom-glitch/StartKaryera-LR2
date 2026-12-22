"""Консольный интерфейс; запуск: python -m lr3.cli."""
import argparse
import json
from pathlib import Path
from .catalog import CatalogError, CatalogService, JsonRepository


def main():
    parser = argparse.ArgumentParser(description="СтартКарьера")
    parser.add_argument("--data", default=Path(__file__).with_name("catalog.json"))
    sub = parser.add_subparsers(dest="operation", required=True)
    sub.add_parser("list")
    search = sub.add_parser("search")
    for key in ("q", "direction", "employment", "format", "experience"):
        search.add_argument("--" + key)
    get = sub.add_parser("get")
    get.add_argument("id", type=int)
    args = parser.parse_args()
    try:
        service = CatalogService(JsonRepository(args.data))
        if args.operation == "list":
            result = service.list_published()
        elif args.operation == "get":
            result = service.get_vacancy(args.id)
        else:
            filters = {k: getattr(args, k)
                       for k in ("q", "direction", "employment",
                                 "format", "experience")
                       if getattr(args, k) is not None}
            result = service.search(filters)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except CatalogError as exc:
        print(json.dumps({"error": exc.code, "message": str(exc)},
                         ensure_ascii=False))
        return 3 if exc.code == "DATA_ERROR" else 2
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"error": "DATA_ERROR", "message": str(exc)},
                         ensure_ascii=False))
        return 3


if __name__ == "__main__":
    raise SystemExit(main())

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path


def copy_database(source, target):
    source = Path(source).resolve()
    target = Path(target).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as original:
        with target.open("xb"):
            pass

        try:
            with closing(sqlite3.connect(target)) as copy:
                original.backup(copy)

                check = copy.execute("PRAGMA integrity_check").fetchone()[0]
                if check != "ok":
                    raise ValueError(f"Проверка целостности не пройдена: {check}")

                count, balance = copy.execute("""
                    SELECT COUNT(*), COALESCE(SUM(
                        CASE WHEN kind = 'income' THEN amount ELSE -amount END
                    ), 0)
                    FROM operations
                """).fetchone()
        except (OSError, sqlite3.Error, ValueError):
            target.unlink(missing_ok=True)
            raise

    print(f"Файл создан: {target}")
    print(f"Операций: {count}")
    print(f"Баланс в тиынах: {balance}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("target")
    args = parser.parse_args()
    copy_database(args.source, args.target)
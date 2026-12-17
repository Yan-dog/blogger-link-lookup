"""Query the bundled blogger index. Standard library only; no network access."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parent / "bloggers.json"


def normalized(value):
    return "".join(unicodedata.normalize("NFKC", str(value)).casefold().split())


def lookup(query, records):
    needle = normalized(query)
    if not needle:
        return {"status": "not_found", "query": query, "matches": []}
    numeric = re.fullmatch(r"v?(\d+)", needle)
    if numeric:
        wanted = int(numeric.group(1))
        hits = [r for r in records if int(r["id"]) == wanted]
        mode = "id"
    else:
        def names(record):
            return [normalized(record["name"])] + [normalized(a) for a in record.get("aliases", [])]
        hits = [r for r in records if needle in names(r)]
        mode = "exact"
        if not hits:
            hits = [r for r in records if any(needle in name for name in names(r))]
            mode = "partial"
    hits = sorted(hits, key=lambda r: int(r["id"]))
    status = "candidates" if hits and mode == "partial" else "found" if len(hits) == 1 else "ambiguous" if hits else "not_found"
    if status in ("ambiguous", "candidates"):
        hits = [{"id": r["id"], "name": r["name"]} for r in hits]
    result = {"status": status, "query": query, "match_type": mode, "matches": hits}
    if status == "found":
        result["archive_password"] = "letutang.com"
    return result


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="按博主名字或编号查询链接和提取码")
    parser.add_argument("query")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON")
    args = parser.parse_args()
    try:
        records = json.loads(DATA.read_text(encoding="utf-8"))["records"]
        result = lookup(args.query, records)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    elif result["status"] == "found":
        record = result["matches"][0]
        print(f'博主：{record["name"]}（{record["id"]}）\n链接：{record["url"]}\n提取码：{record["password"]}\n解压密码：{result["archive_password"]}')
    elif result["status"] in ("ambiguous", "candidates"):
        print("你要找的是以下哪位？请指定名字或编号：")
        for record in result["matches"]:
            print(f'{record["id"]}  {record["name"]}')
    else:
        print("未收录这个名字，请提供其他名字或编号。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

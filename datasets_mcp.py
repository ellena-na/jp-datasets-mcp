#!/usr/bin/env python3
"""jp-datasets-mcp: ask an AI where Japan's public data lives.

One file, standard library only, no login, no API key, read-only.
A curated catalog of official Japanese open-data portals and APIs,
searchable from the CLI or through MCP (stdio).

Usage:
  datasets_mcp.py list
  datasets_mcp.py search 不動産
  datasets_mcp.py categories
  datasets_mcp.py --mcp

License notes are pointers, not legal advice: always confirm the terms
on the source page before commercial use. Entries marked "要確認" have
not had their license verified by this catalog.
"""
import argparse
import json
import sys

# name, category, url, api, license_note, keywords
CATALOG = [
    ("DATA GO JP / e-Govデータポータル", "横断カタログ", "https://www.data.go.jp/",
     "CKAN API", "データセットごとに異なる（要確認）", "政府 オープンデータ カタログ 横断"),
    ("e-Stat 政府統計の総合窓口", "統計", "https://www.e-stat.go.jp/",
     "https://www.e-stat.go.jp/api/", "出典表示が基本（要確認）", "統計 人口 労働 家計 国勢調査"),
    ("e-Govポータル 行政API", "横断カタログ", "https://www.e-gov.go.jp/digital-government/api",
     "APIカタログ", "APIごとに異なる（要確認）", "行政 API 一覧"),
    ("統計LOD", "統計", "https://data.e-stat.go.jp/lodw/",
     "SPARQL / REST", "要確認", "統計 LOD SPARQL"),
    ("国土数値情報ダウンロードサービス", "地理・国土", "https://nlftp.mlit.go.jp/ksj/",
     "ダウンロード", "要確認", "国土 地理 GIS 行政区域 道路 河川"),
    ("PLATEAU 3D都市モデル", "地理・国土", "https://www.mlit.go.jp/plateau/",
     "ダウンロード / API", "要確認", "3D 都市モデル 建物"),
    ("G空間情報センター", "地理・国土", "https://front.geospatial.jp/",
     "カタログ", "データセットごとに異なる（要確認）", "地理空間 GIS"),
    ("不動産情報ライブラリ", "不動産", "https://www.reinfolib.mlit.go.jp/",
     "API（キー申請要）", "PDL1.0・出典表示必須と案内あり（要確認）", "不動産 取引価格 地価"),
    ("そらまめくん API（大気汚染）", "環境・気象", "https://soramame.env.go.jp/apiManual",
     "API", "要確認", "大気汚染 環境 PM2.5"),
    ("気象庁 利用規約・過去データ案内", "環境・気象", "https://www.jma.go.jp/jma/kishou/info/coment.html",
     "ダウンロード", "政府標準利用規約2.0・出典明記と案内あり（要確認）", "気象 気温 降水 アメダス"),
    ("データカタログ横断検索システム", "横断カタログ", "https://search.ckan.jp/",
     "横断検索", "データセットごとに異なる（要確認）", "横断検索 CKAN 自治体"),
    ("BODIK ODCS", "自治体", "https://odcs.bodik.jp/",
     "CKAN", "自治体ごとに異なる（要確認）", "自治体 オープンデータ"),
    ("オープンデータプラットフォーム (odp)", "自治体", "https://odp.jig.jp/",
     "プラットフォーム", "要確認", "自治体 オープンデータ"),
    ("LinkData", "横断カタログ", "https://linkdata.org/",
     "プラットフォーム", "データセットごとに異なる（要確認）", "LOD データ共有"),
    ("CityData", "自治体", "https://citydata.jp/",
     "データベース", "要確認", "地域 自治体"),
    ("政策データダッシュボード", "統計", "https://www.digital.go.jp/resources/govdashboard/",
     "ダッシュボード", "要確認", "政策 ダッシュボード"),
    ("オープンデータパッケージ（デジタル庁）", "横断カタログ", "https://www.digital.go.jp/resources/data_package/",
     "紹介ページ", "要確認", "入門 パッケージ"),
    ("CKAN（カタログ基盤OSS）", "基盤", "https://ckan.org/",
     "OSS", "要確認", "カタログ 基盤 OSS"),
]

FIELDS = ("name", "category", "url", "api", "license_note", "keywords")


def as_dicts(rows=CATALOG):
    return [dict(zip(FIELDS, row)) for row in rows]


def search(query):
    terms = query.lower().split()
    hits = []
    for entry in as_dicts():
        haystack = " ".join(entry.values()).lower()
        score = sum(1 for t in terms if t in haystack)
        if score:
            hits.append((score, entry))
    return [e for _, e in sorted(hits, key=lambda x: -x[0])]


TOOLS = [
    {"name": "jp_datasets_search",
     "description": "Search official Japanese open-data portals and APIs by keyword (Japanese or English). Returns name, category, URL, API and license note.",
     "inputSchema": {"type": "object",
                     "properties": {"query": {"type": "string"}},
                     "required": ["query"]}},
    {"name": "jp_datasets_list",
     "description": "List every catalog entry, optionally filtered by category.",
     "inputSchema": {"type": "object",
                     "properties": {"category": {"type": "string"}}}},
]


def mcp_serve(stdin=sys.stdin, stdout=sys.stdout):
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        method, mid = msg.get("method"), msg.get("id")
        if method == "initialize":
            result = {"protocolVersion": "2024-11-05",
                      "capabilities": {"tools": {}},
                      "serverInfo": {"name": "jp-datasets-mcp", "version": "0.1.0"}}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            params = msg.get("params", {})
            args = params.get("arguments", {})
            if params.get("name") == "jp_datasets_search":
                found = search(args.get("query", ""))
            else:
                found = [e for e in as_dicts()
                         if not args.get("category") or e["category"] == args["category"]]
            result = {"content": [{"type": "text",
                                   "text": json.dumps(found, ensure_ascii=False)}]}
        elif mid is None:
            continue
        else:
            result = {}
        stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "result": result},
                                ensure_ascii=False) + "\n")
        stdout.flush()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mcp", action="store_true")
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("list")
    p = sub.add_parser("search")
    p.add_argument("query")
    sub.add_parser("categories")
    args = parser.parse_args(argv)
    if args.mcp:
        mcp_serve()
        return 0
    if args.cmd == "search":
        rows = search(args.query)
    elif args.cmd == "categories":
        for cat in sorted({e["category"] for e in as_dicts()}):
            print(cat)
        return 0
    else:
        rows = as_dicts()
    for e in rows:
        print(f"[{e['category']}] {e['name']}\n  {e['url']}  API: {e['api']}\n  ライセンス: {e['license_note']}")
    print(f"{len(rows)} entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

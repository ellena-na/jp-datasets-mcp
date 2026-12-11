# jp-datasets-mcp

「日本の公開データ、どこにある？」公式入口18件をAIから検索できるMCPサーバー。
政府・自治体の公式オープンデータ入口（カタログ、統計、地理、不動産、気象、環境）を厳選して収録し、キーワードで検索できます。

- 単一Pythonファイル、標準ライブラリのみ、ログイン・APIキー不要、読み取り専用
- CLI検索とMCP（stdio）の両対応
- 各入口にAPI有無とライセンスの注意書き付き（商用利用前に必ず出典ページで規約確認）

## 使い方

```sh
python3 datasets_mcp.py search 不動産
python3 datasets_mcp.py list
python3 datasets_mcp.py categories
python3 datasets_mcp.py --mcp
```

MCPクライアントには `python3 /path/to/datasets_mcp.py --mcp` を登録してください。
ツールは `jp_datasets_search` と `jp_datasets_list` の2つです。

## 収録方針

公式入口だけを載せます。データそのものの再配布はしません。
ライセンス欄は「確認へのポインタ」で、法的助言ではありません。
「要確認」の項目は、このカタログでは規約を検証していません。

## ライセンス

MIT（カタログの記述部分。リンク先データの権利は各提供者に帰属）

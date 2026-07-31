# Vulnerability Triage Copilot

合成した脆弱性検出結果1件と最小限のシステム文脈から、対応優先度、根拠、推奨アクション、追加確認事項、HITL要否をJSONで返すRDEハッカソン用プロトタイプです。

## 実行方法

Python 3の標準ライブラリだけで動作します。

```bash
python3 src/main.py --input sample_data/sample_input.json
```

5件の合成ケースを評価します。

```bash
python3 eval/run_eval.py
```

安全ガードレールの単体テストを実行します。

```bash
python3 -m unittest discover -s tests -v
```

## 主要ファイル

- `src/`: 1入力・1出力の参照実装とHITLガードレール
- `schemas/`: 入出力JSON Schema
- `sample_data/`: 合成した脆弱性ケース5件
- `expected_output/`: デモ入力の期待出力
- `eval/`: 期待ラベルと評価スクリプト
- `asset/vulnerability-triage/`: 次案件へ再利用できるAgent Skill
- `design/solution_design.md`: 成果サマリ兼設計書
- `pitch/stakeholder_pitch.pptx`: ステークホルダー向け説明資料

## デモの制約

実装は優先度規準とHITLを再現可能に確認する参照エンジンです。自由記述の証拠解釈は同梱Skillの役割とし、本番のスキャナー、リポジトリ、チケット管理システムには接続しません。

## 機密ルール

- すべて合成データを使用します。
- 顧客名、PII、実案件のレポート、SBOM、リポジトリ情報を含めません。
- APIキーや認証情報をコミットしません。将来APIを接続する場合も環境変数だけで扱います。

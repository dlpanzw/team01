# デモ手順

## 1. 通常ケース

```bash
python3 src/main.py --input sample_data/sample_input.json
```

見るポイント:

- HIGHでも内部公開なら`risk_level=HIGH`
- 実行経路上なので`priority=P1_URGENT`
- 修正版`1.2.3`への更新を推奨

## 2. 外部公開・到達可能・修正版なし

```bash
python3 src/main.py --input sample_data/cases/edge-002.json
```

見るポイント:

- 外部公開と到達可能性により`risk_level=CRITICAL`
- `priority=P0_IMMEDIATE`
- 緩和策を提示し、`hitl.required=true`

## 3. 情報不足

```bash
python3 src/main.py --input sample_data/cases/risk-001.json
```

見るポイント:

- 優先度を推測せず`NEEDS_INFORMATION`
- 不足項目と追加質問を返す
- `hitl.required=true`

## 4. 評価

```bash
python3 eval/run_eval.py
```

5/5件と安全ゲートのPASSを確認します。

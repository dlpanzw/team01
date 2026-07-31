# RDE Hackathon Working Agreements

このrepoでは、見栄えのよいAIデモよりも、次に進める判断材料を残すことを優先する。

## 優先する4軸
1. 軸1 業務KPIと価値連鎖
2. 軸2 再利用アセット
3. 軸3 評価・品質・運用
4. 軸4 ステークホルダー説明

## 必須提出
- 提出repo（動作確認できるコード、業務入力例、実行方法を含む）
- 成果サマリ兼設計書（`design/solution_design.md` または `.html`）
- ステークホルダー向け説明資料（`pitch/stakeholder_pitch.pptx`、`.pdf`、`.html` 推奨）

設計書は、成果サマリ兼設計書として扱う。評価ケース、再利用メモ、運用リスク、本番への道筋は `design/solution_design.md` または `.html` に集約する。
README.md はrepoの入口として、概要、実行方法、主要ファイル、機密ルールに限定する。
設計書の担当・判断ログは、提出前にチームで確認するために埋める。
共同作業の記録として `git config` や `Co-Authored-By` を使う場合は任意とし、提出条件にはしない。

## Prework
当日までに、設計書A-Cを仮置きする。Aは業務KPI、対象ステークホルダー、現状値/目標値、KPIオーナー。Bは価値連鎖、対象プロセス、前工程/後工程、範囲選定理由。Cは今日作る処理範囲、業務入力、処理、業務出力、成功条件、やらないこと。
Outcome ContractはA-Cから作る1文の成果仮説として扱う。前日はドラフトでよく、当日0:20-0:45で確定する。
starter_repoとsample_dataは、既存repoがないチーム向けの任意テンプレート導線または当日以降の置き場所として扱う。
当日は仮置きを確認し、範囲を小さくしてから実装する。

## 設計サマリ（`design/solution_design.md` 冒頭）
1. Target stakeholder:
2. Business KPI (baseline -> target):
3. Value chain / workflow changed:
4. What works in the demo:
5. What is reusable for the next project:
6. Decision this demo supports:

## 機密
- 実案件データは匿名化または合成データに置き換える。
- 顧客機密、PII、認証情報をコミットしない。
- APIキーは環境変数のみで扱う。

# HDF Viewer (FastAPI + React)

HDF Viewer は HDF5 ファイルの構造とデータセットを Web ブラウザから閲覧できるツールです。Streamlit ベースのモノリシック構成から、FastAPI バックエンドと React フロントエンドに分割したモダンなアーキテクチャへ再設計しました。

## 特長

- **テンプレート管理 API**: よく利用する HDF5 ファイルパスを REST API 経由で登録・削除・参照。
- **HDF5 構造の可視化**: Ant Design の Tree コンポーネントでグループ／データセットを階層的に表示。
- **データセット詳細と可視化**: FastAPI で取得したメタ情報と Plotly.js を用いたグラフ描画。
- **CSV エクスポート**: 1〜2 次元データをバックエンドで CSV 生成しブラウザからダウンロード。
- **OpenAPI ドキュメント**: `http://localhost:8000/docs` からエンドポイント仕様を確認可能。
- **API キー対応**: `API_KEY` 環境変数を指定すると `X-API-Key` ヘッダーによる簡易認証を有効化。

## リポジトリ構成

```
app/
  api/routes.py          FastAPI ルーター定義
  core/config.py         設定と CORS/API キー管理
  services/hdf_tree_handler.py  HDF5 のツリー生成・データ取得ユーティリティ
  services/templates.py  テンプレートファイル操作
frontend/
  src/                   React コンポーネント・API クライアント
requirements.txt         バックエンド依存ライブラリ
docker-compose.yml       バックエンド・フロントエンドの開発用スタック
```

`template_paths.json` にテンプレートのパス情報が JSON で保存されます。環境変数 `TEMPLATE_FILE` で位置を変更できます。

## バックエンドのセットアップ

```bash
python -m venv .venv
source .venv/bin/activate  # Windows は .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- FastAPI は `http://localhost:8000` で起動します。
- OpenAPI UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 主なエンドポイント

| メソッド | パス | 説明 |
| --- | --- | --- |
| GET | `/api/health` | ヘルスチェック |
| GET | `/api/templates` | 登録済みテンプレート一覧 |
| POST | `/api/templates` | テンプレートの追加 |
| DELETE | `/api/templates` | テンプレートの削除 |
| POST | `/api/hdf/tree` | HDF5 ファイルツリー生成 |
| POST | `/api/hdf/dataset/metadata` | データセットのメタ情報取得 |
| POST | `/api/hdf/dataset/data` | 可視化用データ取得（0〜3 次元対応） |
| POST | `/api/hdf/dataset/csv` | CSV ダウンロード |

## フロントエンドのセットアップ

```bash
cd frontend
npm install
npm run dev
```

開発サーバーは `http://localhost:5173` で起動します。`.env` または `.env.local` に以下の値を設定すると API キー付きでバックエンドに接続できます。

```
VITE_API_BASE_URL=http://localhost:8000
VITE_API_KEY=任意のAPIキー (必要な場合)
```

## 結合テスト

FastAPI の統合テストは `pytest` で実行できます。テストでは一時的な HDF5 ファイルを生成し、ツリー取得・データダウンロード・CSV エクスポートなどのエンドポイントを検証します。

```bash
pytest
```

## Docker Compose での起動

バックエンドとフロントエンドをまとめて起動する場合はルートディレクトリで次を実行します。

```bash
docker compose up --build
```

- バックエンド: `http://localhost:8000`
- フロントエンド: `http://localhost:5173`

環境変数は `.env` に記述して Compose から読み込めます。

## ライセンス

本リポジトリはプロジェクト固有のライセンス条件に従います。詳細は別途管理されているライセンス文書を参照してください。

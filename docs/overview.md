# HDF Viewer ドキュメント

## アプリ概要
FastAPI バックエンドと React フロントエンドで構成された HDF Viewer は、ローカルの HDF5 ファイルを API 経由で解析し、ブラウザでツリー表示・メタデータ確認・可視化を行う Web アプリケーションです。

## 主要ディレクトリ
- **app/**: FastAPI アプリケーション本体。テンプレート管理、HDF5 ツリー生成、データセット取得などをエンドポイントとして提供します。
- **frontend/**: React + Ant Design + Plotly.js で構築した UI。テンプレート一覧、ファイルパス入力、ツリー表示、データセット可視化を担います。
- **tests/**: FastAPI の統合テスト。API を通じた HDF5 操作を検証します。

## API の責務
- **テンプレート管理**: `template_paths.json` を通じて HDF5 ファイルパスを登録／削除します。
- **HDF5 検証とツリー生成**: `HDFTreeHandler` をバックエンドユーティリティとして利用し、ツリー構造を JSON として返却します。
- **データ取得とダウンロード**: データセットのメタ情報、可視化用データ、CSV エクスポートを REST API 経由で提供します。

## フロントエンドの責務
- **テンプレート一覧**: Ant Design の `List` コンポーネントでテンプレートの追加・削除・選択をサポート。
- **ファイルパス入力**: 任意パスまたはテンプレートのパスを利用して HDF5 ファイルを読み込みます。
- **ツリー表示**: Ant Design の `Tree` でグループ／データセットを表示し、データセット選択時に API へリクエストします。
- **データセット詳細・可視化**: Ant Design の `Descriptions` と Plotly.js でメタ情報とグラフを表示。3 次元データはスライダーでスライス変更に対応します。
- **CSV ダウンロード**: 対応するデータセットに対してバックエンド API から CSV を取得し、ブラウザからダウンロードさせます。

## 実行方法
1. **バックエンド**: `pip install -r requirements.txt` 後 `uvicorn app.main:app --reload` を実行します。
2. **フロントエンド**: `cd frontend && npm install && npm run dev` を実行します。
3. ブラウザで `http://localhost:5173` にアクセスし、API との連携を確認します。

## Docker Compose
`docker compose up --build` でバックエンド・フロントエンドを一括起動できます。`.env` で `API_KEY` や `TEMPLATE_FILE` を指定可能です。

## テスト
`pytest` で FastAPI の統合テストを実行できます。テストは一時的な HDF5 ファイルを生成してツリー生成、データ取得、CSV ダウンロードを確認します。

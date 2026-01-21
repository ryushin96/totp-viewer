# TOTP Viewer

## Description

Google AuthenticatorのエクスポートQRコードからアカウントをインポートし、現在の時刻に基づいたワンタイムパスワード（TOTP）を表示するCLIツールです。

## Installation

### With pip
1.  **Pythonのインストール**: Python 3.8以降がインストールされていることを確認してください。
2.  **依存関係のインストール**:
    ```bash
    pip install -r requirements.txt
    ```

### With uv
`uv`を使用している場合は、以下のコマンドで仮想環境の作成と依存関係のインストールを同時に行えます。
```bash
uv sync
```

## Usage

`uv`でインストールした場合、まず仮想環境をアクティブにする必要があります。

```bash
source .venv/bin/activate  # Linux/macOS
```

仮想環境がアクティブになったら、または `uv run` コマンドを使用することで、以下のコマンドを実行できます。

### TOTPの表示

登録済みのアカウントのTOTPコードを表示するには、以下のコマンドを実行します。

```bash
python main.py
# または uv run python main.py
```

### QRコードからのアカウントインポート

Google AuthenticatorなどのエクスポートQRコードから新しいアカウントをインポートするには、以下のコマンドを実行します。QRコードは画像ファイルとして保存されている必要があります。

```bash
python main.py --decode --qr /path/to/your/qr_code_image.png
# または uv run python main.py --decode --qr /path/to/your/qr_code_image.png
```

インポートされたアカウントは、ユーザーのホームディレクトリの`.config/totp/secrets.json`に保存されます。

## Build with PyInstaller

このプロジェクトはPyInstallerを使って、単一のディレクトリにまとめられた実行可能ファイルとしてビルドすることができます。

1.  **ビルドの実行**:
    ```bash
    pyinstaller totp.spec
    ```
2.  **実行**:
    ビルドが完了すると、`dist/totp`ディレクトリに実行可能ファイルが生成されます。(初回起動に時間がかかります)

    TOTPの表示:
    ```bash
    ./dist/totp/totp
    ```

    QRコードのインポート:
    ```bash
    ./dist/totp/totp --decode --qr /path/to/your/qr_code_image.png
    ```

## 注意事項

*   QRコードの画像は、鮮明で読み取り可能なものである必要があります。
*   サポートされているアルゴリズムはSHA1, SHA256, SHA512です。MD5はサポートしていません。
*   現在の実装では、HOTPはサポートしていません。


## protobuf参考
https://github.com/yehudah/google-authenticator-exporter/blob/main/migration-payload.proto
https://gist.github.com/mapster/4b8b9f8f6b92cc1ca58ae5506e0508f7
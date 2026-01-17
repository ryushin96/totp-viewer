import sys
import os
import base64
import json
import cv2
from urllib.parse import urlparse, parse_qs
import migration_pb2


# def load_existing_accounts():
#     if not os.path.exists(SECRETS_FILE):
#         return []
# 
#     with open(SECRETS_FILE) as f:
#         data = json.load(f)
#         return data.get("accounts", [])
# 
# def save_accounts(accounts):
#     with open(SECRETS_FILE, "w") as f:
#         json.dump({"accounts": accounts}, f, indent=2)

def decode_qr(image_path: str):
    detector = cv2.QRCodeDetector()
    img = cv2.imread(image_path)

    if img is None:
        raise RuntimeError("画像ファイルを開けません")

    data, _, _ = detector.detectAndDecode(img)
    if not data:
        raise RuntimeError("QRコードを読み取れません")

    parsed = urlparse(data)
    params = parse_qs(parsed.query)
    payload_b64 = params["data"][0]

    payload = base64.urlsafe_b64decode(payload_b64 + "===")

    mp = migration_pb2.MigrationPayload()
    mp.ParseFromString(payload)

    new_accounts = []
    for otp in mp.otp_parameters:
        secret_b32 = base64.b32encode(otp.secret).decode("utf-8")

        new_accounts.append({
            "issuer": otp.issuer,
            "name": otp.name,
            "secret": secret_b32,
            "digits": 6 if otp.digits == 1 else 8,
            "algorithm": "SHA1"
        })

    return new_accounts

def get_config_dir():
    """~/.config/totp ディレクトリを返す。なければ作成する"""
    home = os.path.expanduser("~")
    config_dir = os.path.join(home, ".config", "totp")
    os.makedirs(config_dir, exist_ok=True)  # 存在しなければ作成
    return config_dir

def save_accounts(secrets, filename="secrets.json"):
    """secrets を ~/.config/totp に JSON 保存"""
    config_dir = get_config_dir()
    path = os.path.join(config_dir, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(secrets, f, indent=2)
    print(f"Secrets saved to {path}")

def load_existing_accounts(filename="secrets.json"):
    """保存済みの secrets を読み込む"""
    config_dir = get_config_dir()
    path = os.path.join(config_dir, filename)
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def decode_and_store(file_path):
    existing = load_existing_accounts()
    existing_keys = {(a["issuer"], a["name"]) for a in existing}

    new_accounts = decode_qr(file_path)

    added = 0
    for acc in new_accounts:
        key = (acc["issuer"], acc["name"])
        if key in existing_keys:
            print(f"skip: {acc['issuer']} ({acc['name']})")
            continue

        existing.append(acc)
        existing_keys.add(key)
        added += 1
        print(f"added: {acc['issuer']} ({acc['name']})")

    save_accounts(existing)

    print(f"\n追加完了: {added} 件")


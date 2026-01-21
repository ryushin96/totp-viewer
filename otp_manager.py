import json
import os
from typing import List, Dict, Any, Set, Tuple

from config import CONFIG_DIR, SECRETS_FILE_PATH

Account = Dict[str, Any]
AccountList = List[Account]

def _ensure_config_dir_exists():
    """設定ディレクトリが存在しない場合に作成する"""
    os.makedirs(CONFIG_DIR, exist_ok=True)

def load_accounts() -> AccountList:
    """保存済みのアカウント情報を読み込む"""
    if not os.path.exists(SECRETS_FILE_PATH):
        return []
    with open(SECRETS_FILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_accounts(accounts: AccountList):
    """アカウント情報をJSONファイルに保存する"""
    _ensure_config_dir_exists()
    with open(SECRETS_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=2, ensure_ascii=False)
    print(f"アカウント情報を {SECRETS_FILE_PATH} に保存しました。")

def add_new_accounts(new_accounts: AccountList) -> int:
    """新しいアカウント情報を既存のリストに追加して保存する"""
    existing_accounts = load_accounts()
    existing_keys: Set[Tuple[str, str]] = {
        (acc["issuer"], acc["name"]) for acc in existing_accounts
    }

    added_count = 0
    for acc in new_accounts:
        key = (acc["issuer"], acc["name"])
        if key in existing_keys:
            print(f"スキップ: {acc['issuer']} ({acc['name']}) は既に存在します。")
            continue

        existing_accounts.append(acc)
        existing_keys.add(key)
        added_count += 1
        print(f"追加: {acc['issuer']} ({acc['name']})")

    if added_count > 0:
        save_accounts(existing_accounts)

    return added_count

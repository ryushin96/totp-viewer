import os

HOME_DIR = os.path.expanduser("~")
CONFIG_DIR = os.path.join(HOME_DIR, ".config", "totp")
SECRETS_FILENAME = "secrets.json"
SECRETS_FILE_PATH = os.path.join(CONFIG_DIR, SECRETS_FILENAME)

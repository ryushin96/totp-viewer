import json
import time
import pyotp
import argparse
from decode_qr  import decode_and_store, load_existing_accounts

SECRET_PATH="~/.config/totp"
def parse_args():
    parser = argparse.ArgumentParser(prog="totp")

    parser.add_argument(
        "-d", "--decode",
        action="store_true",
        help="QR decode mode"
    )
    parser.add_argument(
        "-q", "--qr",
        help="QR image path"
    )

    return parser.parse_args()

def show_totp():
    data = load_existing_accounts()
    if not data:
        print("no data")
        return

    for acc in data:
        totp = pyotp.TOTP(
            acc["secret"],
            digits=acc["digits"],
            digest="sha1"
        )

        code = totp.now()
        remaining = totp.interval - (int(time.time()) % totp.interval)

        print(f"{acc['issuer']} ({acc['name']})")
        print(f"  OTP: {code}  (残り {remaining}s)")
        print()

def main():
    args = parse_args()

    if args.decode:
        if not args.qr:
            raise SystemExit("-d requires -q")
        decode_and_store(args.qr)
    else:
        show_totp()

if __name__ == "__main__":
    main()

import time
import pyotp
import argparse
import otp_manager
import qr_decoder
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
    data = otp_manager.load_accounts()
    if not data:
        print("no data")
        return

    for acc in data:
        algorithm = acc.get("algorithm", "SHA1").lower()
        digits = acc.get("digits", 6)

        totp = pyotp.TOTP(
            acc["secret"],
            digits=digits,
            digest=algorithm
        )

        code = totp.now()
        remaining = totp.interval - (int(time.time()) % totp.interval)

        print(f"{acc['issuer']} ({acc['name']})")
        print(f"  OTP: {code}  (残り {remaining}s)")
#         print()

def main():
    args = parse_args()

    if args.decode:
        if not args.qr:
            raise SystemExit("-d requires -q")
        try:
            new_accounts = qr_decoder.decode_qr(args.qr)
            added_count = otp_manager.add_new_accounts(new_accounts)
            print(f"\n追加完了: {added_count} 件")
        except (FileNotFoundError, ValueError) as e:
            raise SystemExit(f"エラー: {e}")
    else:
        show_totp()

if __name__ == "__main__":
    main()

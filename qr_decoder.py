import base64
from typing import List, Dict, Any
from urllib.parse import urlparse, parse_qs

import cv2
import migration_pb2

def _get_algorithm_name(algorithm_enum: int) -> str:
    """ProtobufのAlgorithm enumをpyotpが理解できる文字列に変換する"""
    if algorithm_enum == migration_pb2.OtpParameters.Algorithm.ALGORITHM_SHA256:
        return "sha256"
    elif algorithm_enum == migration_pb2.OtpParameters.Algorithm.ALGORITHM_SHA512:
        return "sha512"
    return "sha1"

def _get_digit_count(digit_count_enum: int) -> int:
    """ProtobufのDigitCount enumを整数に変換する"""
    if digit_count_enum == migration_pb2.OtpParameters.DigitCount.DIGIT_COUNT_EIGHT:
        return 8
    return 6

def decode_qr(image_path: str) -> List[Dict[str, Any]]:
    """
    QRコード画像をデコードし、アカウント情報のリストを返す
    """
    detector = cv2.QRCodeDetector()
    img = cv2.imread(image_path)

    if img is None:
        raise FileNotFoundError(f"画像ファイルを開けません: {image_path}")

    data, _, _ = detector.detectAndDecode(img)
    if not data:
        raise ValueError("QRコードを読み取れませんでした。")

    parsed_url = urlparse(data)
    if parsed_url.scheme != "otpauth-migration":
        raise ValueError("非対応のQRコード形式です。")

    params = parse_qs(parsed_url.query)
    payload_b64 = params.get("data")

    if not payload_b64:
        raise ValueError("QRコードに 'data' パラメータが含まれていません。")

    # パディングを追加してデコード
    payload = base64.urlsafe_b64decode(payload_b64[0] + "===")

    migration_payload = migration_pb2.MigrationPayload()
    migration_payload.ParseFromString(payload)

    new_accounts = []
    for otp in migration_payload.otp_parameters:
        secret_b32 = base64.b32encode(otp.secret).decode("utf-8")
        new_accounts.append({
            "issuer": otp.issuer,
            "name": otp.name,
            "secret": secret_b32,
            "digits": _get_digit_count(otp.digits),
            "algorithm": _get_algorithm_name(otp.algorithm)
        })

    return new_accounts
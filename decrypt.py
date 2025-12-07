import os
import struct
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend


def decrypt_file(enc_file_path: str, key: bytes):

    if not os.path.isfile(enc_file_path):
        raise FileNotFoundError(f"파일을 찾을 수 없습니다: {enc_file_path}")

    with open(enc_file_path, "rb") as f:
        data = f.read()

    if len(data) < 3: # 최소 헤더 크기: 3
        raise ValueError("유효한 암호화 파일이 아닙니다.")

    offset = 0

    iv_len = data[offset] # IV 길이
    offset += 1

    filename_len = struct.unpack(">H", data[offset:offset+2])[0] # 파일명 길이
    offset += 2

    if len(data) < offset + iv_len + filename_len:
        raise ValueError("헤더 정보가 손상되었습니다.")

    iv = data[offset:offset+iv_len] # IV 추출
    offset += iv_len

    filename_bytes = data[offset:offset+filename_len] # 파일 명 추출
    offset += filename_len

    try:
        original_filename = filename_bytes.decode("utf-8") # 바이트스트림 -> 문자열
    except UnicodeDecodeError:
        raise ValueError("파일명 디코딩 실패.")

    # 나머지는 전부 ciphertext
    ciphertext = data[offset:]
    if not ciphertext:
        raise ValueError("파일 내용이 없습니다.")

    # 복호화
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()) # AES/CBC
    decryptor = cipher.decryptor()
    padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()

    unpadder = padding.PKCS7(128).unpadder()
    plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()

    # 결과 파일 이름 결정
    dir_name = os.path.dirname(enc_file_path)
    output_name = f"decrypt_{original_filename}" # 충돌 피하기, decrypt_원본파일명
    output_path = os.path.join(dir_name, output_name)

    with open(output_path, "wb") as f:
        f.write(plaintext)

    return output_path, original_filename
















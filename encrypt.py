import os
import struct
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend


def encrypt_file(file_path: str, key: bytes):
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file_path}")

    # 원본 데이터 읽기
    with open(file_path, "rb") as f:
        plaintext = f.read()

    # 랜덤 IV 생성
    iv = os.urandom(16)

    # 패딩
    padder = padding.PKCS7(128).padder()
    padded_plaintext = padder.update(plaintext) + padder.finalize()

    # 암호화
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded_plaintext) + encryptor.finalize()

    # 헤더 만들기
    filename = os.path.basename(file_path) # 경로에서 파일명만 가져오기
    filename_bytes = filename.encode("utf-8") # 문자열에서 바이트로
    filename_len = len(filename_bytes) #파일명 길이, 디코딩 시 읽어오기위한 길이
    iv_len = len(iv)

    header = bytearray() # 헤더 담을 배열
    header += struct.pack(">B", iv_len) # 정수->바이트스트림, B: 1바이트
    header += struct.pack(">H", filename_len) # H: 2바이트
    header += iv # iv_len
    header += filename_bytes # filename_len

    # 6) 최종 파일 저장 (헤더 + 암호문)
    dir_name, base_name = os.path.split(file_path) # 파일 경로, 파일명 분리

    enc_filename = f"encrypt_{base_name}" # 충돌피하기, encrypt_원본파일명
    enc_path = os.path.join(dir_name, enc_filename) # 원본경로/암호화파일명

    with open(enc_path, "wb") as f:
        f.write(header)
        f.write(ciphertext)

    return enc_path



























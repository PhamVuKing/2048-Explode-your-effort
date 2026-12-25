import os
import json
from utils import encryption
from cryptography.fernet import InvalidToken


def save_raw_json(filepath, data):   #Ghi data từ models xuống xuống filepath
    folder = os.path.dirname(filepath)

    if folder:
        os.makedirs(folder, exist_ok=True)   #Tạo thư mục cha nếu chưa có

    with open(filepath, 'w', encoding='utf8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def load_raw_json(filepath, default_data):   #Tải data hiện tại lên models
    try:
        with open(filepath, 'r', encoding='utf8') as f:
            return json.load(f)
        
    except (FileNotFoundError, json.JSONDecodeError) :
        return default_data


def save_encrypted_json(filepath, data):
    folder = os.path.dirname(filepath)
    
    if folder:
        os.makedirs(folder, exist_ok=True)

    data_str = json.dumps(data, ensure_ascii=False)
    key = encryption.get_or_create_key()
    encrypted_bytes = encryption.encrypt_string(data_str, key)
    
    with open(filepath, 'wb') as f:
        f.write(encrypted_bytes)

def load_encrypted_json(filepath, default_data):
    try:
        key = encryption.get_or_create_key()

        with open(filepath, 'rb') as f:
            encrypted_bytes = f.read()

        data_str = encryption.decrypt_bytes(encrypted_bytes, key)

        return json.loads(data_str)
        
    except (FileNotFoundError, json.JSONDecodeError, InvalidToken) :
        return default_data
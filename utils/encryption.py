from cryptography.fernet import Fernet
import os


def get_or_create_key(key_path='data/secret.key'):
    if os.path.exists(key_path):   #Kiểm tra đã tồn tại file hay chưa
        with open(key_path, 'rb') as f:
            key = f.read()

    else:
        folder = os.path.dirname(key_path)
        
        if folder:
            os.makedirs(folder, exist_ok=True)   #Tạo thư mục cha nếu chưa có

        key = Fernet.generate_key()   #Tạo key mới khi file chưa tồn tại

        with open(key_path, 'wb') as f:
            f.write(key)

    return key


def encrypt_string(data, key):
    data_bytes = data.encode('utf-8')

    cipher = Fernet(key)   #Thêm đối tượng cipher với class Fernet để dễ dàng thao tác mã hóa, giải mã

    encrypted_bytes = cipher.encrypt(data_bytes)

    return encrypted_bytes


def decrypt_bytes(encrypted_bytes, key):
    cipher = Fernet(key)

    decrypted_bytes = cipher.decrypt(encrypted_bytes)

    data = decrypted_bytes.decode('utf-8')

    return data
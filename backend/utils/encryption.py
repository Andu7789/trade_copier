"""
Password encryption utilities
"""
from cryptography.fernet import Fernet
from base64 import b64encode, b64decode
import os


class PasswordEncryption:
    """Handle password encryption/decryption"""

    def __init__(self):
        # Generate or load encryption key
        key_file = "secret.key"
        if os.path.exists(key_file):
            with open(key_file, "rb") as f:
                self.key = f.read()
        else:
            self.key = Fernet.generate_key()
            with open(key_file, "wb") as f:
                f.write(self.key)

        self.cipher = Fernet(self.key)

    def encrypt(self, password: str) -> str:
        """Encrypt a password"""
        encrypted = self.cipher.encrypt(password.encode())
        return b64encode(encrypted).decode()

    def decrypt(self, encrypted_password: str) -> str:
        """Decrypt a password"""
        try:
            encrypted_bytes = b64decode(encrypted_password.encode())
            decrypted = self.cipher.decrypt(encrypted_bytes)
            return decrypted.decode()
        except Exception as e:
            raise ValueError(f"Failed to decrypt password: {e}")


# Global encryption instance
encryption = PasswordEncryption()

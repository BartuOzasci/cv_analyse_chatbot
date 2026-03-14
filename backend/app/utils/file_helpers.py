"""
backend/app/utils/file_helpers.py

Genel dosya yardımcı fonksiyonlarını barındırır.
"""

import os

def check_file_exists(directory: str, filename: str) -> bool:
    """
    Belirtilen dizinde dosyanın varlığını kontrol eder.
    """
    return os.path.exists(os.path.join(directory, filename))

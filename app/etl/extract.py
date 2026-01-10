"""
Модуль извлечения данных из транспортных файлов
"""

import pandas as pd
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class DataExtractor:
    """Извлечение данных из CSV, XLSX, XLS файлов"""
    
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            raise FileNotFoundError(f"Файл не найден: {file_path}")
        
        self.file_extension = self.file_path.suffix.lower()
        if self.file_extension not in ['.csv', '.xlsx', '.xls']:
            raise ValueError(f"Неподдерживаемый формат: {self.file_extension}")
    
    def extract(self) -> pd.DataFrame:
        """Извлечение данных из файла"""
        logger.info(f"Чтение файла: {self.file_path}")
        
        if self.file_extension == '.csv':
            # Пробуем разные кодировки
            for encoding in ['utf-8', 'cp1251', 'windows-1251']:
                try:
                    df = pd.read_csv(self.file_path, encoding=encoding, dtype=str)
                    logger.info(f"Файл прочитан с кодировкой: {encoding}")
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise ValueError("Не удалось прочитать файл")
        
        else:  # XLSX или XLS
            df = pd.read_excel(self.file_path, dtype=str)
        
        # Очистка пробелов
        df = df.apply(lambda x: x.str.strip() if x.dtype == "object" else x)
        df = df.replace(r'^\s*$', pd.NA, regex=True)
        
        logger.info(f"Извлечено {len(df)} строк")
        return df

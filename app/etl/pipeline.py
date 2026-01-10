"""
Основной ETL конвейер
"""

import logging
from pathlib import Path
from sqlalchemy.orm import Session

from app.etl.extract import DataExtractor
from app.etl.transform import DataTransformer
from app.etl.load import DataLoader
from app.etl.visualizer import ETLVisualizer

logger = logging.getLogger(__name__)


class ETLPipeline:
    """ETL конвейер для обработки данных"""
    
    def __init__(self, db_session: Session, entity_type: str):
        self.db_session = db_session
        self.entity_type = entity_type.lower()
        self.transformer = DataTransformer()
        self.loader = DataLoader(db_session)
        self.visualizer = ETLVisualizer()
        self.results = {'extracted_rows': 0, 'transformed_rows': 0, 'loaded_rows': 0, 'errors': [], 'warnings': [], 'stats': {}}
    
    def run(self, file_path: str) -> dict:
        """Запуск ETL конвейера"""
        logger.info(f"Запуск ETL для {self.entity_type} из {file_path}")
        
        try:
            # EXTRACT
            logger.info("Этап 1: Извлечение данных")
            extractor = DataExtractor(file_path)
            raw_df = extractor.extract()
            self.results['extracted_rows'] = len(raw_df)
            
            if raw_df.empty:
                self.results['errors'].append({'stage': 'extract', 'error': 'Файл пуст'})
                return self.results
            
            # TRANSFORM
            logger.info("Этап 2: Трансформация данных")
            transform_method = getattr(self.transformer, f'transform_{self.entity_type}')
            transformed_df, validation_errors = transform_method(raw_df)
            
            # Разделение ошибок и предупреждений
            for err in validation_errors:
                if 'error' in err:
                    self.results['errors'].append(err)
                elif 'warning' in err:
                    self.results['warnings'].append(err)
            
            self.results['transformed_rows'] = len(transformed_df)
            
            if transformed_df.empty:
                self.results['errors'].append({'stage': 'transform', 'error': 'Нет валидных данных'})
                return self.results
            
            # LOAD
            logger.info("Этап 3: Загрузка в БД")
            load_method = getattr(self.loader, f'load_{self.entity_type}')
            load_stats = load_method(transformed_df)
            
            self.results['loaded_rows'] = load_stats.get('created', 0)
            self.results['stats'] = load_stats
            self.results['errors'].extend(self.loader.get_errors())
            
            # Генерация отчета
            logger.info("Генерация отчета")
            report_path = f"etl_report_{self.entity_type}_{Path(file_path).stem}.html"
            self.visualizer.generate_report(self.results, self.entity_type, report_path)
            logger.info(f"Отчет сохранен: {report_path}")
            
            logger.info("ETL завершен успешно")
            return self.results
            
        except Exception as e:
            logger.error(f"Ошибка ETL: {e}", exc_info=True)
            self.results['errors'].append({'stage': 'pipeline', 'error': str(e)})
            raise

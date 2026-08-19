import sys
from pathlib import Path

# Добавляем корневую папку проекта в sys.path, чтобы импорты работали
sys.path.insert(0, str(Path(__file__).parent.parent))

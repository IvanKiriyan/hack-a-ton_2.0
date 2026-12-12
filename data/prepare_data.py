
import logging
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
LOGGER = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent      # /hack-a-ton_2.0/data
RAW_DIR = DATA_DIR / "raw"
INTERIM_DIR = DATA_DIR / "interim"
MERGED_PATH = DATA_DIR / "sessions_raw.parquet"

PARQUET_ENGINE = "pyarrow"
PARQUET_COMPRESSION = "snappy"
SOURCE_FILE_COLUMN = "source_file"


def convert_one(source_file: Path, target_file: Path) -> int:
    """Конвертирует один XLSX в Parquet. Возвращает число строк."""
    with pd.ExcelFile(source_file, engine="openpyxl") as workbook:
        if len(workbook.sheet_names) != 1:
            raise ValueError(
                f"{source_file.name}: ожидался 1 лист, "
                f"найдено {len(workbook.sheet_names)}: {workbook.sheet_names}"
            )
        frame = pd.read_excel(workbook)

    target_file.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(
        target_file,
        engine=PARQUET_ENGINE,
        compression=PARQUET_COMPRESSION,
        index=False,
    )
    return len(frame)


def merge_interim(interim_dir: Path, output_path: Path) -> pd.DataFrame:
    """Склеивает все parquet из interim в один DataFrame и сохраняет."""
    files = sorted(interim_dir.glob("*.parquet"))
    if not files:
        raise FileNotFoundError(f"Нет parquet-файлов в {interim_dir}")

    frames = []
    for path in files:
        frame = pd.read_parquet(path, engine=PARQUET_ENGINE)
        frame[SOURCE_FILE_COLUMN] = path.with_suffix(".xlsx").name
        frames.append(frame)
        LOGGER.info("Прочитан %s: %s строк", path.name, f"{len(frame):,}")

    merged = pd.concat(frames, ignore_index=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    merged.to_parquet(
        output_path,
        engine=PARQUET_ENGINE,
        compression=PARQUET_COMPRESSION,
        index=False,
    )
    LOGGER.info(
        "Склеено: %s строк -> %s", f"{len(merged):,}", output_path.name
    )
    return merged


def main() -> None:
    xlsx_files = sorted(RAW_DIR.glob("*.xlsx"))
    if not xlsx_files:
        raise FileNotFoundError(f"Нет xlsx в {RAW_DIR}")

    LOGGER.info("Найдено xlsx: %d", len(xlsx_files))
    total = 0
    for i, source_file in enumerate(xlsx_files, start=1):
        target = INTERIM_DIR / (source_file.stem + ".parquet")
        rows = convert_one(source_file, target)
        total += rows
        LOGGER.info(
            "[%d/%d] %s -> %s (%s строк)",
            i, len(xlsx_files), source_file.name, target.name, f"{rows:,}",
        )
    LOGGER.info("Всего сконвертировано строк: %s", f"{total:,}")

    merge_interim(INTERIM_DIR, MERGED_PATH)
    LOGGER.info("Готово: %s", MERGED_PATH)


if __name__ == "__main__":
    main()
import argparse
import math
import re
from pathlib import Path

import pandas as pd


def parse_coordinate(value, maximum):
    value = str(value).strip().replace('′', "'").replace('″', '"')

    match = re.fullmatch(
        r'([+-]?\d+)\s*°\s*(\d+)\s*\'\s*(\d+(?:[.,]\d+)?)\s*"',
        value
    )

    try:
        if match:
            degrees, minutes, seconds = match.groups()
            minutes = int(minutes)
            seconds = float(seconds.replace(',', '.'))

            if not (0 <= minutes < 60 and 0 <= seconds < 60):
                return None

            sign = -1 if degrees.startswith('-') else 1
            result = sign * (
                abs(int(degrees)) + minutes / 60 + seconds / 3600
            )
        else:
            result = float(value.replace(',', '.'))

    except (TypeError, ValueError):
        return None

    return result if math.isfinite(result) and abs(result) <= maximum else None


def parse_file(path):
    path = Path(path)
    year = int(path.stem)

    if not 2008 <= year <= 2025:
        raise ValueError(f'Некорректный год: {year}')

    table = pd.read_excel(
        path,
        header=None,
        keep_default_na=False
    )

    expected = {
        (2, 0): '№ п/п',
        (2, 9): 'Причина',
        (3, 10): 'Первого сообщения',
        (3, 13): 'Широта',
        (3, 14): 'Долгота',
        (3, 15): 'Район',
        (4, 37): 'Всего'
    }

    if table.shape[0] < 9 or table.shape[1] < 38 or any(
        str(table.iat[r, c]).strip() != value
        for (r, c), value in expected.items()
    ):
        raise ValueError('Неизвестный формат заголовков')

    records = []

    for row in table.iloc[8:].itertuples(index=False, name=None):
        try:
            number = float(row[0])
        except (ValueError, TypeError):
            continue

        if not number.is_integer() or number <= 0:
            continue

        date = pd.to_datetime(
            row[10],
            dayfirst=True,
            errors='coerce'
        )

        reported_at = (
            date.isoformat()
            if not pd.isna(date) and date.year == year
            else ''
        )

        area = float(str(row[37]).replace(' ', '').replace(',', '.'))

        if not math.isfinite(area) or area < 0:
            raise ValueError(f'Запись {number}: некорректная площадь')

        records.append({
            'year': year,
            'number': int(number),
            'district': str(row[15]).strip() or 'Не указан',
            'cause': str(row[9]).strip() or 'Не указана',
            'area': area,
            'reported_at': reported_at,
            'latitude': parse_coordinate(row[13], 90),
            'longitude': parse_coordinate(row[14], 180)
        })

    if not records or len({r['number'] for r in records}) != len(records):
        raise ValueError('Нет записей или есть повторяющиеся номера')

    return records


def save_year(records, db_path=None):
    from sqlalchemy import delete
    from db import Fire, session_scope

    year = records[0]['year']

    if any(row['year'] != year for row in records):
        raise ValueError('Ожидаются записи одного года')

    with session_scope(db_path) as session:
        session.execute(
            delete(Fire).where(Fire.year == year)
        )
        session.add_all(Fire(**row) for row in records)


def main():
    parser = argparse.ArgumentParser(
        description='Импорт годовых реестров'
    )

    parser.add_argument(
        '--data-dir',
        type=Path,
        default=Path(__file__).parent / 'data'
    )

    args = parser.parse_args()

    files = sorted(
        p for p in args.data_dir.glob('*')
        if p.suffix.lower() in {'.xls', '.xlsx'}
        and p.stem.isdigit()
    )

    if not files:
        parser.error('Нет годовых файлов Excel')

    if len({p.stem for p in files}) != len(files):
        parser.error('Найдено несколько файлов одного года')

    failed = False

    for path in files:
        try:
            records = parse_file(path)
            save_year(records)
            print(f'{path.name}: {len(records)} записей загружено')

        except Exception as exc:
            print(f'{path.name}: ошибка — {exc}')
            failed = True

    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from heatmap import create_heatmap
from import_data import parse_coordinate, parse_file, save_year
from main import app


@pytest.fixture
def records():
    return [dict(year=2008, number=1, district='Алданский', cause='Гроза', area=10.5,
                 reported_at='2008-06-01T10:00:00', latitude=58.65, longitude=125.4),
            dict(year=2008, number=2, district='Якутск', cause='Гроза', area=20.0,
                 reported_at='2008-06-02T10:00:00', latitude=None, longitude=None)]


@pytest.fixture
def client(tmp_path, monkeypatch, records):
    monkeypatch.setenv('FIRE_DB', str(tmp_path / 'test.db'))
    save_year(records)
    with TestClient(app) as client:
        yield client


def test_coordinate():
    assert parse_coordinate('58°39\'00"', 90) == pytest.approx(58.65)
    assert parse_coordinate('125,4', 180) == pytest.approx(125.4)
    assert parse_coordinate('58°70\'00"', 90) is None
    assert parse_coordinate('100', 90) is None
    assert parse_coordinate('', 90) is None


def test_excel_import(tmp_path):
    table = pd.DataFrame('', index=range(10), columns=range(38), dtype=object)    
    for r, c, value in [(2, 0, '№ п/п'), (2, 9, 'Причина'), (3, 10, 'Первого сообщения'),
                        (3, 13, 'Широта'), (3, 14, 'Долгота'), (3, 15, 'Район'), (4, 37, 'Всего'),
                        (8, 0, 1), (8, 9, 'Гроза'), (8, 10, '01.06.2009 10:00'),
                        (8, 13, '58°39\'00"'), (8, 14, '125°24\'00"'), (8, 15, 'Алданский'),
                        (8, 37, '15,5'), (9, 0, 'Итого')]:
        table.iat[r, c] = value
    path = tmp_path / '2009.xlsx'
    table.to_excel(path, header=False, index=False)
    rows = parse_file(path)
    assert len(rows) == 1
    assert rows[0]['year'] == 2009
    assert rows[0]['area'] == 15.5
    assert rows[0]['latitude'] == pytest.approx(58.65)


def test_repeat_import(client, records):
    save_year(records)
    assert client.get('/stats/years').json() == [{'year': 2008, 'count': 2, 'total_area': 30.5}]


def test_filter(client):
    response = client.get('/fires', params={'year': 2008, 'district': 'Якутск'})
    assert response.status_code == 200
    assert [row['number'] for row in response.json()] == [2]
    assert len(client.get('/stats/districts?year=2008').json()) == 2
    assert client.get('/fires?year=1999').status_code == 422


def test_heatmap(records):
    fire_map, count = create_heatmap(records)
    assert count == 1
    assert 'L.heatLayer' in fire_map.get_root().render()
    _, count = create_heatmap([])
    assert count == 0

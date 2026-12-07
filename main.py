from fastapi import FastAPI, Query

from queries import get_fires, stats_districts, stats_years

app = FastAPI(title='FireStats Map', version='1.0.0')


@app.get('/health')
def health():
    return {'status': 'ok'}


@app.get('/fires')
def fires(year: int = Query(ge=2008, le=2025), district: str | None = None,
          limit: int = Query(100, ge=1, le=1000), offset: int = Query(0, ge=0)):
    return get_fires(year, district, limit, offset)


@app.get('/stats/years')
def years():
    return stats_years()


@app.get('/stats/districts')
def districts(year: int = Query(ge=2008, le=2025)):
    return stats_districts(year)

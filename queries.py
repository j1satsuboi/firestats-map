from sqlalchemy import func, select

from db import Fire, session_scope


def get_fires(year, district=None, limit=None, offset=0):
    statement = select(Fire).where(Fire.year == year).order_by(Fire.number)
    if district is not None:
        statement = statement.where(Fire.district == district)
    if limit is not None:
        statement = statement.limit(limit).offset(offset)
    with session_scope() as session:
        return [fire.as_dict() for fire in session.scalars(statement)]


def stats_years():
    statement = select(Fire.year, func.count().label('count'),
                       func.sum(Fire.area).label('total_area')).group_by(Fire.year).order_by(Fire.year)
    with session_scope() as session:
        return [dict(year=year, count=count, total_area=round(area, 2))
                for year, count, area in session.execute(statement)]


def stats_districts(year):
    statement = select(Fire.district, func.count().label('count'), func.sum(Fire.area))
    statement = statement.where(Fire.year == year).group_by(Fire.district).order_by(func.count().desc(), Fire.district)
    with session_scope() as session:
        return [dict(district=district, count=count, total_area=round(area, 2))
                for district, count, area in session.execute(statement)]

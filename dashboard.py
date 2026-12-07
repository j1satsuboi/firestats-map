import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from heatmap import create_heatmap
from queries import get_fires, stats_years

st.set_page_config(page_title='FireStats Map', page_icon='🔥', layout='wide')
st.title('Лесные пожары Якутии')
st.caption('Исторические данные • 2008–2025')

year_stats = stats_years()
if not year_stats:
    st.info('Нет загруженных данных. Положите Excel в data/ и выполните python import_data.py.')
    st.stop()

st.sidebar.header('Фильтры')
year = st.sidebar.selectbox('Год', [row['year'] for row in year_stats], index=len(year_stats) - 1)
all_rows = get_fires(year)
district_options = sorted({row['district'] for row in all_rows})
district = st.sidebar.selectbox('Район', [None, *district_options],
                              format_func=lambda value: 'Все районы' if value is None else value)
records = [row for row in all_rows if district is None or row['district'] == district]
frame = pd.DataFrame(records)

fire_map, mapped_count = create_heatmap(records)
count_col, area_col, coord_col = st.columns(3)
count_col.metric('Пожаров', len(records))
area_col.metric('Суммарная площадь', f"{frame['area'].sum():,.1f}", help='В единицах годового отчёта')
coord_col.metric('На карте', mapped_count)

st.subheader('Тепловая карта')
st.caption('Яркость показывает плотность зарегистрированных пожаров. Все точки имеют одинаковый вес.')
if mapped_count:
    components.html(fire_map.get_root().render(), height=520)
else:
    st.warning('Нет записей с корректными координатами для выбранного фильтра.')

left, right = st.columns(2)
with left:
    st.subheader('Количество по годам')
    st.caption('Все загруженные годы, все районы')
    st.bar_chart(pd.DataFrame(year_stats).assign(year=lambda df: df.year.astype(str)).set_index('year')['count'])
with right:
    st.subheader('Причины пожаров')
    st.caption('Выбранный год и район')
    st.bar_chart(frame['cause'].value_counts())

st.subheader('Реестр пожаров')
st.dataframe(frame[['number', 'district', 'cause', 'reported_at', 'area', 'latitude', 'longitude']].rename(columns={
    'number': '№', 'district': 'Район', 'cause': 'Причина', 'reported_at': 'Дата сообщения',
    'area': 'Площадь', 'latitude': 'Широта', 'longitude': 'Долгота'
}), hide_index=True)

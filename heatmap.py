import folium
from folium.plugins import HeatMap


def create_heatmap(records):
    points = [[row['latitude'], row['longitude']] for row in records
              if row['latitude'] is not None and row['longitude'] is not None]
    fire_map = folium.Map(location=[64.0, 130.0], zoom_start=4, tiles='OpenStreetMap')
    if points:
        HeatMap(points, radius=18, blur=15, min_opacity=0.25).add_to(fire_map)
        if len(points) == 1:
            fire_map.location = points[0]
            fire_map.options['zoom'] = 8
        else:
            fire_map.fit_bounds(points, max_zoom=8)
    return fire_map, len(points)

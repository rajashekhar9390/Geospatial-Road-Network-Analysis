"""Analyze synthetic road and incident GeoJSON in metres, UTM zone 44N."""
from pathlib import Path
import geopandas as gpd
from shapely.geometry import LineString, Point, box
import pandas as pd
from random import Random

root = Path(__file__).resolve().parent
data = root
crs = 32644
def sample():
    rng = Random(42)
    roads = []
    for i in range(6):
        x, y = 226000 + i*400, 1914000 + i*400
        roads.extend([LineString([(x,1913600),(x,1916400)]),
                      LineString([(225600,y),(228400,y)])])
    points = [Point(225900+rng.random()*2200,1913900+rng.random()*2200)
              for _ in range(120)]
    for name,key,shapes in [('roads','road_id',roads),('incidents','event_id',points),
                            ('boundary','area_id',[box(225900,1913900,228100,1916100)])]:
        df = gpd.GeoDataFrame({key:range(1,len(shapes)+1)},geometry=shapes,crs=crs)
        df.to_crs(4326).to_file(data/f'{name}.geojson',driver='GeoJSON')

def read(name,key):
    df = gpd.read_file(data/f'{name}.geojson').to_crs(crs)
    assert df.geometry.is_valid.all() and not df.geometry.is_empty.any()
    assert df[key].is_unique and df[key].notna().all()
    return df

def analyze():
    area = read('boundary','area_id')
    roads = read('roads','road_id').clip(area).sort_values('road_id')
    events = read('incidents','event_id').clip(area).sort_values('event_id')
    zones = roads.copy()
    zones.geometry = roads.buffer(50)
    pairs = events.sjoin(zones,how='inner',predicate='intersects')
    # Assign once at intersections. Smaller road ID wins an exact tie.
    pairs['distance_m'] = [pt.distance(roads.loc[idx,'geometry'])
                           for pt,idx in zip(pairs.geometry,pairs.index_right)]
    best = pairs.sort_values(['event_id','distance_m','road_id']).drop_duplicates('event_id')
    events = events.merge(best[['event_id','road_id','distance_m']],how='left',on='event_id')
    events['road_id'] = events.road_id.astype('Int64')
    roads['event_count'] = roads.road_id.map(best.road_id.value_counts()).fillna(0).astype(int)
    assert roads.event_count.sum() == events.road_id.notna().sum()
    assert best.distance_m.le(50.00001).all()
    for name,df in [('area',area),('roads',roads),('buffers',zones),('events',events)]:
        df.to_file(root/f'{name}.gpkg',layer=name,driver='GPKG')
    rank = roads[['road_id','event_count']].sort_values(['event_count','road_id'],ascending=[False,True])
    rank.to_csv(root/'ranking.csv',index=False)
    events.drop(columns='geometry').to_csv(root/'matches.csv',index=False)
    print(len(roads),'roads,',len(events),'incidents,',len(best),'matched,',len(events)-len(best),'unmatched')
    print(rank.head())
if __name__ == '__main__':
    import sys
    if '--sample' in sys.argv:
        sample()
    analyze()

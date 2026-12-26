-- A dedicated practice database with PostGIS and three imported GeoJSON layers.
-- Geometry column named geom. Sample IDs are unique integers.
CREATE OR REPLACE VIEW demo_clipped_roads AS
SELECT r.road_id, ST_Intersection(ST_Transform(r.geom,32644),ST_Transform(b.geom,32644)) AS geom
FROM roads r JOIN boundary b ON ST_Intersects(r.geom,b.geom);
CREATE OR REPLACE VIEW demo_matches AS
WITH e AS (
 SELECT event_id,ST_Transform(i.geom,32644) AS geom
 FROM incidents i JOIN boundary b ON ST_Covers(b.geom,i.geom)
)
SELECT e.event_id,m.road_id,m.distance_m,e.geom
FROM e LEFT JOIN LATERAL (
 SELECT r.road_id,ST_Distance(e.geom,r.geom) AS distance_m
 FROM demo_clipped_roads r WHERE ST_DWithin(e.geom,r.geom,50)
 ORDER BY distance_m,r.road_id LIMIT 1
) m ON true;
SELECT r.road_id,count(m.event_id) AS event_count
FROM demo_clipped_roads r LEFT JOIN demo_matches m USING (road_id)
GROUP BY r.road_id ORDER BY event_count DESC,r.road_id;
SELECT count(*) AS total,count(road_id) AS matched FROM demo_matches;

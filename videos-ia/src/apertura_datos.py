"""Extrae del .osm.pbf lo que necesita apertura_mapa.py, centrado en la oficina.

Bajar antes https://download.bbbike.org/osm/bbbike/BuenosAires/BuenosAires.osm.pbf
Datos © colaboradores de OpenStreetMap, licencia ODbL 1.0 (openstreetmap.org/copyright).
  python src/apertura_datos.py BuenosAires.osm.pbf output/p2-mudanza/apertura/mapa.pkl
"""
import math, pickle, sys
import osmium, shapely.wkb
from shapely.geometry import LineString
from shapely.ops import linemerge
W=osmium.geom.WKBFactory()
R=6378137
def m(lon,lat): return (R*math.radians(lon), -R*math.log(math.tan(math.pi/4+math.radians(lat)/2)))
# Av. Luis María Campos 559: geocodificador USIG del Gobierno de la Ciudad
X0,Y0=m(-58.434522,-34.571410)
def mm(c): return [(a-X0,b-Y0) for a,b in (m(p[0],p[1]) for p in c)]
MAJ={'motorway':0,'trunk':0,'primary':1,'secondary':2,'tertiary':3,'residential':4,'unclassified':4,'living_street':4,'pedestrian':5,'footway':6,'path':6}
roads=[];rail=[];water=[];green=[];bld=[];places=[];coast=[]
class H(osmium.SimpleHandler):
  def node(s,n):
    if 'place' in n.tags and n.tags.get('name'):
      places.append((n.tags['place'],n.tags['name'],mm([(n.location.lon,n.location.lat)])[0]))
  def way(s,w):
    t=w.tags
    k=t.get('highway'); r=t.get('railway')
    if k: k=k.replace('_link','')
    if not(k in MAJ or r=='rail' or t.get('natural')=='coastline'):return
    try:c=mm([(n.lon,n.lat) for n in w.nodes])
    except osmium.InvalidLocationError:return
    if r=='rail' and t.get('tunnel')!='yes' and not t.get('service'): rail.append(c)
    elif t.get('natural')=='coastline': coast.append(c)
    elif k in MAJ and t.get('tunnel')!='yes':
      cl=MAJ[k]
      if cl>=4 and (abs(c[0][0])>9000 or abs(c[0][1])>9000):return
      if cl==6 and math.hypot(*c[0])>1500:return
      roads.append((cl,t.get('name',''),c))
  def area(s,a):
    t=a.tags;n=t.get('natural');l=t.get('leisure');u=t.get('landuse')
    if n=='water' or t.get('waterway')=='riverbank': o=water
    elif l in('park','garden','golf_course','pitch','nature_reserve') or u in('grass','forest','recreation_ground') or n=='wood': o=green
    elif 'building' in t: o=bld
    else:return
    try:g=shapely.wkb.loads(W.create_multipolygon(a),hex=True)
    except Exception:return
    P=[(mm(p.exterior.coords),[mm(i.coords) for i in p.interiors]) for p in g.geoms]
    if o is bld and math.hypot(*P[0][0][0])>1500:return
    o.append((t.get('name',''),P))
H().apply_file(sys.argv[1],locations=True)
g=sorted(linemerge([LineString(c) for c in coast if len(c)>1]).geoms,key=lambda l:-l.length)
# Río de la Plata: la costa real, cerrada hacia el noreste fuera de cuadro
rio=[(list(g[0].coords)+[(90000,-50909),(90000,26192)],[list(l.coords) for l in g[1:] if l.is_ring])]
pickle.dump(dict(roads=roads,water=water,green=green,bld=bld,rio=rio),open(sys.argv[2],'wb'))

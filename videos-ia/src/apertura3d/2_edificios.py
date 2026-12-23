import shapefile,glob,pyproj,numpy as np,pickle,math,collections
p=glob.glob('tej/**/*.shp',recursive=True)[0]
r=shapefile.Reader(p,encoding='latin1');print(len(r),r.fields[1:],r.bbox,r.shapeTypeName)
prj=open(p[:-3]+'prj').read();print(prj[:300])
tr=pyproj.Transformer.from_crs(pyproj.CRS.from_wkt(prj),'EPSG:3857',always_xy=True);inv=pyproj.Transformer.from_crs('EPSG:3857',pyproj.CRS.from_wkt(prj),always_xy=True)
R=6378137;X0=R*math.radians(-58.434522);Y0=R*math.log(math.tan(math.pi/4+math.radians(-34.571410)/2));D=3600
a=inv.transform(X0-D,Y0-D);b=inv.transform(X0+D,Y0+D)
bb=[min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])]
out=[];c=collections.Counter()
for s in r.iterShapeRecords(bbox=bb):
    rec=s.record.as_dict();sh=s.shape
    if not sh.points:continue
    x,y=tr.transform(*zip(*[q[:2] for q in sh.points]));pt=np.c_[np.array(x)-X0,np.array(y)-Y0].round(2)
    ps=list(sh.parts)+[len(pt)]
    out.append((rec,[pt[ps[i]:ps[i+1]] for i in range(len(ps)-1)]));c[(rec.get('tipo'),rec.get('origen'))]+=1
pickle.dump(out,open('ed.pkl','wb'));print(len(out),c.most_common(10))
h=np.array([float(o[0]['altura'] or 0) for o in out]);print(np.percentile(h,[0,5,50,90,99,100]))
for rec,ps in out:
    q=ps[0]
    if np.hypot(*q.mean(0))<45: print(rec,q.mean(0).round(),q.min(0),q.max(0))

import json,rasterio,numpy as np,sys
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
from PIL import Image
import math
f=[f for f in json.load(open('s2.json'))['features'] if f['id']==sys.argv[1]][0]
u=f['assets']['visual']['href'];print(u)
R=6378137;X0=R*math.radians(-58.434522);Y0=R*math.log(math.tan(math.pi/4+math.radians(-34.571410)/2))
L=36000;N=3600   # 36 km mercator, 10 m
out=np.zeros((3,N,N),'uint8');T=from_origin(X0-L/2,Y0+L/2,L/N,L/N)
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR'),rasterio.open(u) as s:
    reproject(rasterio.band(s,[1,2,3]),out,dst_transform=T,dst_crs='EPSG:3857',resampling=Resampling.cubic)
im=Image.fromarray(out.transpose(1,2,0));im.save('sat.png');im.resize((1000,1000)).save('sat_s.jpg');im.crop((1650,1650,1950,1950)).resize((1000,1000),3).save('sat_c.jpg')


import numpy as np
from datetime import datetime, timedelta
import opendrift 
import matplotlib.pyplot as plt 
import xarray as xr
import cartopy.crs as ccrs
from cartopy import feature as cfeature
import pandas as pd 


infn = 'Norkyst-3d_1728Particles_S'

# Size (m) of horisontal pixels for concentration 
psize   = 200
latlim = [59.4, 60.1]       # lower lat limits for the histograms
lonlim = [10.2, 10.8]    # lower lon limits for the histograms
box1_lon = [10.61, 10.64]        # Nesodden
box1_lat = [59.85, 59.87]
box2_lon = [10.53, 10.55]        # Nersnes
box2_lat = [59.77, 59.782]
box3_lon = [10.71, 10.745]        # Bunnefjorden
box3_lat = [59.84, 59.857]


boxes_org = [
    {'lon': box1_lon, 'lat': box1_lat, 'text': 'Nesodden', 'fc': 'none', 'alpha': 0.8, 'lw': 1, 'ec': 'k'},
    {'lon': box2_lon, 'lat': box2_lat, 'text': 'Nersnes', 'fc': 'none', 'alpha': 0.8, 'lw': 1, 'ec': 'k'},
    {'lon': box3_lon, 'lat': box3_lat, 'text': 'Bunnefjorden', 'fc': 'none', 'alpha': 0.8, 'lw': 1, 'ec': 'k'},
        ]




for infile = infn+f'{num}' for num in np.arange(10)+1:
    oa = opendrift.open(infile + '.nc')
    timefromfile  = np.array([pd.to_datetime(item).to_pydatetime() for item in oa.ds['time'].values])
    timedifffromfile = (timefromfile[1] - timefromfile[0])
    ntimesfromfile = len(timefromfile)
    print('timefromfile',timefromfile[0], timefromfile[-1], len(timefromfile))
    [d0,d1] = [timefromfile[0], timefromfile[-1]]

    trajweights = np.ones(ntra) * 1.e10


    # #########################
    # Use opendrift function to compute horizontal histograms 
    h  = oa.get_histogram(pixelsize_m=psize, weights=trajweights
                            ).sel(lon_bin=slice(lonlim[0],lonlim[1]), lat_bin=slice(latlim[0],latlim[1])
                            ).sel( time=slice(d0,d1) )
    print( 'h.shape', h.shape )

    # Scale by pixel volume to get concentration (atoms/m3)
    h = h / (psize*psize*zmin)
    h = h / 1000.  # Convert to atoms/L
    h.name = 'tracer_concentration'


    # SAVE TO NETCDF FILE
    h.to_netcdf(infile+'_Histogram.nc')
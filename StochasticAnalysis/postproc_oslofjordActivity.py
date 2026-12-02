import numpy as np
from datetime import datetime, timedelta
import opendrift 
import matplotlib.pyplot as plt 
import xarray as xr
import cartopy.crs as ccrs
from cartopy import feature as cfeature
import pandas as pd 






# ###########################################################################
# Set the input file

infn = 'Norkyst_TracerComparison20dII.nc'


histogram_file = 'Norkyst-TracerComparison20d_Histogram.nc'


# Size (m) of horisontal pixels for concentration 
psize   = 200
latlim = [59.4, 60.1]       # lower lat limits for the histograms
lonlim = [10.2, 10.8]    # lower lon limits for the histograms


# Filter out particles deeper than zmin
# this number will also be included in the file names 
zmin = 100
tag = '_{}m'.format(zmin)
tag = tag+''   # here, you can add specific name tag that will appear in all file names






# ###########################################################################
# Define/edit boxes for analysis (time series etc) here

box1_lon = [10.61, 10.64]        # Nesodden
box1_lat = [59.85, 59.87]
box2_lon = [10.53, 10.55]        # Nersnes
box2_lat = [59.77, 59.782]
box3_lon = [10.71, 10.745]        # Bunnefjorden
box3_lat = [59.84, 59.857]
# Calculate box for monitoring location
target_box_edge = 1000  # per side
# Length of degree longitude
length_lon = 56148.36430973816
box_lon = target_box_edge / length_lon
# Length of degree latitude
length_lat = 111408.71344005667
box_lat = target_box_edge / length_lat
East4_lon = 10.516  # from source term excel file
East4_lat = 59.7929
East4_box_lon = [East4_lon - box_lon, East4_lon + box_lon]        # Monitoring station East 4
East4_box_lat = [East4_lat - box_lat, East4_lat + box_lat]


boxes_org = [
    {'lon': box1_lon, 'lat': box1_lat, 'text': 'Nesodden', 'fc': 'none', 'alpha': 0.8, 'lw': 1, 'ec': 'k'},
    {'lon': box2_lon, 'lat': box2_lat, 'text': 'Nersnes', 'fc': 'none', 'alpha': 0.8, 'lw': 1, 'ec': 'k'},
    {'lon': box3_lon, 'lat': box3_lat, 'text': 'Bunnefjorden', 'fc': 'none', 'alpha': 0.8, 'lw': 1, 'ec': 'k'},
    {'lon': East4_box_lon, 'lat': East4_box_lat, 'text': 'Bunnefjorden', 'fc': 'none', 'alpha': 0.8, 'lw': 1, 'ec': 'k'},
        ]



proj_pp=ccrs.PlateCarree()


'''
Calculate relative release weights - this is done only on the final time 
step as particles appear to keep their number, and this simplifies the array
The below is needlessly complex but working so for now it is in use.
needs to be in xarray to multiply with rad weights
'''
# Time series - hard coded here rather than using output range to match matrix below
xf = np.arange(20)*24*3600 # forward time in seconds
xfh = np.arange((20*24)+1)*3600 # interpolation range (as above but +1 timestep)

# Source term weights - from Jordi's spreadsheet for 20 days
Bq_w = [5341.501294, 6590.163934, 2427.955134, 0., 9919.930975, 
      0., 2011.734254, 1109.922347, 763.0716135, 0., 0., 
      14151.50992, 0., 2913.54616, 4023.468507, 5064.020708, 
      3121.656601, 0., 2774.805867, 0.]
Bq_weight = np.array([np.interp(ts, xf, Bq_w) for ts in xfh]) # interpolate onto xfh
# flip for age of particle at end of simulation lookup
x_bwds = np.flip(((3*24)+1)*3600 - xfh) # backwards time
Bq_weight_bwds = np.flip(Bq_weight)

source_weights = xr.DataArray(np.array([np.interp(age, x_bwds, Bq_weight_bwds) for age 
                           in oa.result['age_seconds'][:,-1].values]), dims='trajectory')

'''
Now calculate radioactive decay  weighting - this is time variant as it will
change with the timestep, however, the release activity weighting above doesnt
'''

# 131I radioactive decay constant IAEA livechart value for t 1/2
decay_const = np.log(2)/693377  # (s-1)
decay_weights = np.exp(-decay_const * oa.result['age_seconds'])
total_weights = decay_weights * source_weights




# ######################
# Plot maps of tracer age integrated over time
map_proj = ccrs.Orthographic(10.5, 60)
hage  = oa.get_histogram(pixelsize_m=psize, weights=total_weights, density=False).sel(lon_bin=slice(lonlim[0],lonlim[1]), lat_bin=slice(latlim[0],latlim[1])).sel( time=slice(d0, d1))
hage.name = 'particle activity'

num   = oa.get_histogram(pixelsize_m=psize, weights=None, density=False).sel(lon_bin=slice(lonlim[0],lonlim[1]), lat_bin=slice(latlim[0],latlim[1])).sel( time=slice(d0, d1))


# hage = hage / (86400)    # days
hageT  = hage.sum(dim='origin_marker') / num.sum(dim='origin_marker')
hageT.name = 'particle activity'
# maxage=14
# hage = None
# num  = None

# b = hage.mean(dim='time') 
b = hageT.mean(dim='time') 
fig=plt.figure(figsize=[8,9])
ax = plt.subplot(projection=map_proj)
LONS, LATS = np.meshgrid(b['lon_bin'], b['lat_bin'])
m1 = ax.pcolormesh(LONS,LATS, b.transpose(), cmap='rainbow', shading='nearest', transform=proj_pp, zorder=4)
ax.gridlines(zorder=7)
ax.add_feature(cfeature.GSHHSFeature(scale='full'), facecolor='lightgray', zorder=5)
cb=plt.colorbar(m1, label='Activity (relative)')
ax.set_title('Tracer activity '+' '+tag+'\n'+d0.strftime("%Y%m%d")+' '+d1.strftime("%Y%m%d"))
fn = 'FjordOS_traceract_{}.png'.format(tag)
fig.savefig(fn)
plt.close()













# # plot the boxes on a map
# fig = plt.figure()
# ax=plt.subplot(projection=ccrs.Orthographic(10.5,60))
# for ibox in boxes_org:
#     [lon1, lon2] = ibox['lon']
#     [lat1, lat2] = ibox['lat']
#     box_coords = [(lon1,lat1), (lon2,lat1), (lon2,lat2), (lon1,lat2), (lon1,lat1)]
#     ax.plot(*zip(*box_coords), transform=proj_pp, color='red', linewidth=2 )
#     ax.text(lon2, lat2, ibox['text'], horizontalalignment = 'right', transform=proj_pp, zorder=5)
# ax.set_extent([10.3, 10.8, 59.5, 59.9], proj_pp)
# ax.add_feature(cfeature.GSHHSFeature(scale='full'), facecolor='lightgray', zorder=4)
# #ax.coastlines()
# ax.gridlines()
# #ax.stock_img()
# fn='Map_locations{}.png'.format(tag)
# plt.savefig(fn)
# plt.close()






# # ###########################################################################
# # Read Opendrift output file as xarray

# oa = opendrift.open(infn)
# print(oa.result.trajectory, len(oa.result.trajectory))
# ntra = len(oa.result.trajectory)
# print('ntra: ',ntra)

# # Mask on depth 
# # deeper than zmin will be masked out
# # for -ve depths > = shallower than specified, < = deeper than specified
# oa.result = oa.result.where(oa.result.z > -zmin)
# # split results into bottom, low, medium, and top layers
# oa.result_b = oa.result.where(oa.result.z <= -75)
# oa.result_l = oa.result.where((oa.result.z <= -25) & (oa.result.z > -75))
# oa.result_m = oa.result.where((oa.result.z <= -10) & (oa.result.z > -25))
# oa.result_t = oa.result.where(oa.result.z > -10)

# # Read time variable from opendrift nc file
# timefromfile  = np.array([pd.to_datetime(item).to_pydatetime() for item in oa.result['time'].values])
# timedifffromfile = (timefromfile[1] - timefromfile[0])



# ntimesfromfile = len(timefromfile)
# print('timefromfile',timefromfile[0], timefromfile[-1], len(timefromfile))
# [d0,d1] = [timefromfile[0], timefromfile[-1]]

# # Set d0 and d1 to limit the time period for the analysis
# #d0 = datetime(1994,1,1)
# #d1 = datetime(1995,2,28)







# # ##############################################################################
# # Plot figures and store necessary data 

# boxes=boxes_org.copy()



# # Set weigths on the trajectories
# trajweights = np.ones(ntra) * 1.e10


# # #########################
# # Use opendrift function to compute horizontal histograms 
# h  = oa.get_histogram(pixelsize_m=psize, weights=trajweights
#                           ).sel(lon_bin=slice(lonlim[0],lonlim[1]), lat_bin=slice(latlim[0],latlim[1])
#                           ).sel( time=slice(d0,d1) )
# print( 'h.shape', h.shape )

# # Scale by pixel volume to get concentration (atoms/m3)
# h = h / (psize*psize*zmin)
# h = h / 1000.  # Convert to atoms/L
# h.name = 'tracer_concentration'


# # SAVE TO NETCDF FILE
# h.to_netcdf(histogram_file)

# # ######################
# # Plot maps of tracer concentration integrated over time
# vminconc=-1
# vmaxconc=3
# map_proj = ccrs.Orthographic(10.5, 60)

# b=h.mean(dim='time')
# fig=plt.figure(figsize=[8,9])
# ax = plt.subplot(projection=map_proj)
# b=np.log10(b)
# LONS, LATS = np.meshgrid(b['lon_bin'], b['lat_bin'])
# b=b.squeeze()

# m1 = ax.pcolormesh(LONS,LATS, b.transpose(), vmin=vminconc, vmax=vmaxconc,  cmap='plasma' , shading='nearest', transform=proj_pp, zorder=4)
# ax.gridlines(zorder=7)
# ax.add_feature(cfeature.GSHHSFeature(scale='full'), facecolor='lightgray', zorder=5)
# cb=plt.colorbar(m1, label='log10 Concentration (at/L)')
# ax.set_title(' '+tag+'\n'+d0.strftime("%Y%m%d")+' '+d1.strftime("%Y%m%d"))
# fn = 'FjordOS_tracer_{}.png'.format(tag)
# fig.savefig(fn)
# plt.close(fig)




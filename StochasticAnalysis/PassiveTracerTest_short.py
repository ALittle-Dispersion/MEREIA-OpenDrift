# #####################
# LOAD MODEL

from datetime import datetime, timedelta 

from opendrift.models.oceandrift import OceanDrift
from opendrift.readers import reader_ROMS_native, reader_netCDF_CF_generic
import numpy as np



o = OceanDrift(loglevel=20)  # Set loglevel to 0 for debug information

days = 14
total_time = 24*days # hours 
time_step = 600 # seconds
ts_out = 3600  # output time step
n_steps = int(((total_time*3600)+ts_out)/time_step)

ntraj = int(total_time*3600/time_step)*1  # Number of particles - 1 per timestep
print(f'Number of particles total is {ntraj}')
use_model = 'Norkyst'
outfile = f'{use_model}-{days}d_{ntraj}Particles_S2'
# out_anim = outfile+'Animation.mp4'

deploy_time = datetime(2024,6,1)
dates = [(deploy_time+timedelta(days=ii)).strftime(format='%Y%m%d') for ii in range(days)]

# #####################
# ADD READERS
# Choose either FjordOS or Norkyst ocean model below

#use_model = 'FjordOS'



if use_model == 'FjordOS':
    path_of = 'https://thredds.met.no/thredds/dodsC/fjordos/operational_archive/complete_archive'
    fjordos_fns = [path_of+'/ocean_his.nc_'+iidate+'00' for iidate in dates]

    reader_fjordos = reader_ROMS_native.Reader(fjordos_fns)
    reader_list = [reader_fjordos]



elif use_model == 'Norkyst':
    path_norkyst160 = 'https://thredds.met.no/thredds/dodsC/fou-hi/norkystv3_160m_m71_be'
    path_norkyst800 = 'https://thredds.met.no/thredds/dodsC/fou-hi/norkystv3_800m_m00_be'
    reader_norkyst160 = reader_netCDF_CF_generic.Reader(path_norkyst160)
    reader_norkyst800 = reader_netCDF_CF_generic.Reader(path_norkyst800)

    reader_list = [reader_norkyst160, reader_norkyst800]

o.add_reader(reader_list)



# #####################
# CONFIGURATION
#o.disable_vertical_motion()
o.set_config('drift:horizontal_diffusivity', 2.5)
o.set_config('general:coastline_action', 'previous')





# #####################
# SEED ELEMENTS

deploy_lon = 10.515976 
deploy_lat = 59.79287
rel_dep = -40   # release depth (m) negative = deep
rel_dep_var = 2.5  # variation in release depth or half release "height"

iniz=np.random.uniform(rel_dep-rel_dep_var, rel_dep+rel_dep_var, ntraj) # random sample of ntraj 



o.seed_elements(lon=deploy_lon, lat=deploy_lat, z=iniz, radius=80, number=ntraj, time=[deploy_time,deploy_time+timedelta(days=days)])






# #####################
# RUN THE MODEL


o.list_configspec()
o.run(steps=n_steps, time_step=time_step, time_step_output=ts_out,
       outfile=outfile+'.nc')











# # #####################
# # PLOTTING AND POST PROCESSING

# buffer=0.02




# o.animation(
#     color='z',
#         #colorbar=True,
# #        background=['x_sea_water_velocity', 'y_sea_water_velocity'], scale=100,
#         filename=out_anim,
#         buffer=buffer,
#         )
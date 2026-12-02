#!/usr/bin/env python
"""
Radionuclides
=============
"""

from opendrift import test_data_folder as tdf
from opendrift.readers import reader_netCDF_CF_generic
from opendrift.models.radionuclides import RadionuclideDrift
from datetime import timedelta, datetime
import numpy as np


o = RadionuclideDrift(loglevel=20, seed=0)  # Set loglevel to 0 for debug information

days = 14
total_time = 24*days # hours 
time_step = 600 # seconds
ts_out = 3600  # output time step
n_steps = int(((total_time*3600)+ts_out)/time_step)
isotop= '131I'

ntraj = int(n_steps)*1  # Number of particles - 1 per timestep
print(f'Number of particles total is {ntraj}')
use_model = 'Norkyst'
outfile = f'{use_model}-{days}d_{ntraj}Particles__80-20_{isotop}_LowKd'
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





# Adjusting some configuration
o.set_config('drift:vertical_mixing', True)
#o.set_config('vertical_mixing:diffusivitymodel','constant')  # include settling without vertical turbulent mixing
o.set_config('vertical_mixing:diffusivitymodel','environment')  # apply vertical diffusivity from ocean model
# Vertical mixing requires fast time step
o.set_config('vertical_mixing:timestep', 600.) # seconds
o.set_config('drift:horizontal_diffusivity', 10)

#%%
o.set_config('radionuclide:particle_diameter',5.e-6)  # m
o.set_config('radionuclide:sediment:resuspension_depth',2.)
o.set_config('radionuclide:sediment:resuspension_depth_uncert',0.1)
o.set_config('radionuclide:sediment:resuspension_critvel',0.15)


#
o.set_config('radionuclide:isotope', isotop)

o.set_config('seed:total_release', 100.e9) # Total release (Bq) 100E9 default


o.set_config('radionuclide:specie_setup', 'LMM + Rev + Slow rev') 
# 'LMM + Rev', 'LMM + Rev + Slow rev', 'LMM + Rev + Irrev', 'LMM + Rev + Slow rev + Irrev', 'LMM + Colloid + Rev'

# By default, radionuclides do not strand towards coastline
o.set_config('general:coastline_action', 'previous')
o.set_config('general:seafloor_action','lift_to_seafloor')


o.set_config('seed:LMM_fraction',.2)
o.set_config('seed:particle_fraction',.8)

o.list_configspec()



# SEEDING
deploy_lon = 10.515976 
deploy_lat = 59.79287
rel_dep = -40   # release depth (m) negative = deep
rel_dep_var = 2.5  # variation in release depth or half release "height"

iniz=np.random.uniform(rel_dep-rel_dep_var, rel_dep+rel_dep_var, ntraj) # random sample of ntraj 



o.seed_elements(lon=deploy_lon, lat=deploy_lat, z=iniz, radius=80, number=ntraj, time=[deploy_time,deploy_time+timedelta(days=days)])



#%%
# Running model
o.run(steps=n_steps, time_step=time_step, time_step_output=ts_out,
       outfile=outfile+'.nc')


# #%%
# # Print and plot results
# print(o)
# print('Final speciation:')
# for isp,sp in enumerate(o.name_species):
#     print ('{:32}: {:>6}'.format(sp,sum(o.elements.specie==isp)))

# print('Number of transformations:')
# for isp in range(o.nspecies):
#     print('{}'.format(['{:>9}'.format(np.int32(item)) for item in o.ntransformations[isp,:]]) )

# o.animation(color='specie',
#             vmin=0,vmax=o.nspecies-1,
#             colorbar=False,
#             legend=[o.specie_num2name(i) for i in range(o.nspecies)],
#             fast = True
#             )
# #%%
# # .. image:: /gallery/animations/example_radionuclides_0.gif

# o.plot_vertical_distribution()
# #o.plot_property('specie')
# o.animation_profile(color='specie',
#             vmin=0,vmax=o.nspecies-1,
#             legend=[o.specie_num2name(i) for i in range(o.nspecies)],
#             legend_loc =3,
# #            markersize=10
#             )
# #%%
# # .. image:: /gallery/animations/example_radionuclides_1.gif

# o.plot(linecolor='specie',vmin=0,vmax=o.nspecies-1,fast=True,)



# # # Postprocessing: write to concentration netcdf file

# #%%
# #
# # .. code:
# #
# o.write_netcdf_radionuclide_density_map('radio_conc.nc', pixelsize_m=500.,
#                                       zlevels=[-2.],
#                                       activity_unit='Bq',
#                                       horizontal_smoothing=True,
#                                       smoothing_cells=1,
#                                       time_avg_conc=True,
#                                       deltat=2., # hours
# #                                      llcrnrlon=4.4, llcrnrlat=59.9,
# #                                      urcrnrlon=4.8, urcrnrlat=60.2,
#                                      )




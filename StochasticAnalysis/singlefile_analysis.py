# #####################
# Manual analysis of data file
# LOAD MODEL

from datetime import datetime, timedelta 

from opendrift.models.oceandrift import OceanDrift
from opendrift.readers import reader_ROMS_native, reader_netCDF_CF_generic


o = OceanDrift(loglevel=20)  # Set loglevel to 0 for debug information



# ###########
# Add Reader
# ###########
# #use_model = 'FjordOS'
# use_model = 'Norkyst'


# if use_model == 'FjordOS':
#     fjordos_fn = 'ocean_his.nc_'+indate+'00'
#     #fjordos_fn = 'ocean_his.nc_fc'

#     path_of = 'https://thredds.met.no/thredds/dodsC/fjordos/operational_archive/complete_archive/' 
#     #path_of = 'https://thredds.met.no/thredds/dodsC/fjordos/operational_archive/daily'

#     #reader_arome = reader_netCDF_CF_generic.Reader(f'https://thredds.met.no/thredds/dodsC/meps25epsarchive/{str(deploy_time.year)}/{deploy_time.month:02d}/{deploy_time.day:02d}/meps_det_2_5km_{indate}T00Z.nc')
#     reader_fjordos = reader_ROMS_native.Reader(path_of+'/'+fjordos_fn)

#     reader_list = [reader_fjordos]

# elif use_model == 'Norkyst':
#     path_norkyst160 = 'https://thredds.met.no/thredds/dodsC/fou-hi/norkystv3_160m_m71_be'
#     path_norkyst800 = 'https://thredds.met.no/thredds/dodsC/fou-hi/norkystv3_800m_m00_be'
#     reader_norkyst160 = reader_netCDF_CF_generic.Reader(path_norkyst160)
#     reader_norkyst800 = reader_netCDF_CF_generic.Reader(path_norkyst800)

#     reader_list = [reader_norkyst160, reader_norkyst800]

# o.add_reader(reader_list)

infile = 'C:/Users/THOR_/opendrift/Magne_oslofjorden_mereia/FjordOS_2024110400.nc'

reader_fjordos = reader_ROMS_native.Reader(infile)
reader_list = [reader_fjordos]

o.add_reader(reader_list)


deploy_lon = 10.55
deploy_lat = 59.80
o.seed_elements(lon=deploy_lon, lat=deploy_lat, z=-1, radius=50, number=2000, time=deploy_time)


# ################
# Log Output:
# ################
# 08:19:41 INFO    opendrift.readers:61: Opening file with xr.open_dataset
# 08:19:42 WARNING opendrift.readers.reader_ROMS_native:282: Duplicate variables for land_binary_mask, selecting mask_psi, and discarding mask_rho
# 08:19:42 WARNING opendrift.readers.reader_ROMS_native:282: Duplicate variables for latitude, selecting lat_psi, and discarding lat_rho
# 08:19:42 WARNING opendrift.readers.reader_ROMS_native:282: Duplicate variables for latitude, selecting lat_psi, and discarding lat_u
# 08:19:42 WARNING opendrift.readers.reader_ROMS_native:282: Duplicate variables for latitude, selecting lat_psi, and discarding lat_v
# 08:19:42 WARNING opendrift.readers.reader_ROMS_native:282: Duplicate variables for longitude, selecting lon_psi, and discarding lon_rho
# 08:19:42 WARNING opendrift.readers.reader_ROMS_native:282: Duplicate variables for longitude, selecting lon_psi, and discarding lon_u
# 08:19:42 WARNING opendrift.readers.reader_ROMS_native:282: Duplicate variables for longitude, selecting lon_psi, and discarding lon_v
# 08:19:42 WARNING opendrift.readers.reader_ROMS_native:282: Duplicate variables for ocean_s_coordinate_g2, selecting s_rho, and discarding s_w
# 08:19:42 INFO    opendrift.readers.reader_ROMS_native:289: The following variables without standard_name are discarded: ['AKt', 'AKv', 'Akk_bak', 'Akp_bak', 'Akt_bak', 'Akv_bak', 'Charnok_alpha', 'CrgBan_cw', 'Cs_r', 'Cs_w', 'FSobc_in', 'FSobc_out', 'Falpha', 'Fbeta', 'Fgamma', 'Lm2CLM', 'Lm3CLM', 'LnudgeM2CLM', 'LnudgeM3CLM', 'LnudgeTCLM', 'LsshCLM', 'LtracerCLM', 'LtracerSrc', 'LuvSrc', 'LwSrc', 'M2nudg', 'M2obc_in', 'M2obc_out', 'M3nudg', 'M3obc_in', 'M3obc_out', 'Tcline', 'Tnudg', 'Tobc_in', 'Tobc_out', 'Vstretching', 'Vtransform', 'Znudg', 'Zob', 'Zos', 'Zos_hsig_alpha', 'angle', 'dstart', 'dt', 'dtfast', 'el', 'f', 'gamma2', 'gls_Kmin', 'gls_Pmin', 'gls_c1', 'gls_c2', 'gls_c3m', 'gls_c3p', 'gls_cmu0', 'gls_m', 'gls_n', 'gls_p', 'gls_sigk', 'gls_sigp', 'grid', 'hc', 'mask_u', 'mask_v', 'nAVG', 'nHIS', 'nRST', 'nSTA', 'ndefAVG', 'ndefHIS', 'ndtfast', 'ntimes', 'ntsAVG', 'pm', 'pn', 'rdrg', 'rdrg2', 'rho0', 'spherical', 'sz_alpha', 'theta_b', 'theta_s', 'ubar', 'vbar', 'xl', 'ocean_time']
# 08:19:42 INFO    opendrift.readers.reader_ROMS_native:300: Mapping eastward_sea_water_velocity to x_sea_water_velocity to avoid unnecessary rotation
# 08:19:42 INFO    opendrift.readers.reader_ROMS_native:300: Mapping northward_sea_water_velocity to y_sea_water_velocity to avoid unnecessary rotation
# 08:19:42 WARNING opendrift.readers.basereader.structured:50: No proj string or projection could be derived, using 'fakeproj'. This assumes that the variables are structured and gridded approximately equidistantly on the surface (i.e. in meters). This must be guaranteed by the user. You can get rid of this warning by supplying a valid projection to the reader.
# 08:19:42 INFO    opendrift.readers.basereader.structured:90: Making interpolator for lon,lat to x,y conversion...


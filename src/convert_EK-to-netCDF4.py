# -*- coding: utf-8 -*-
"""
convert_EK-to-netCDF4 

Use echopype to convert Simrad EK60 and EK80 raw files to netCDF4 format

jech
"""

import echopype as ep
from echopype import open_raw
from pathlib import Path, PurePath
import json
from sys import exit
import sys
import argparse
from utils import arg_parser as ap

    
def main(args):
    # parse the arguments and get the filenames and paths
    pa = ap(showit=True)
    pars_dict = pa.parse_args(args)
    # create the output directory
    cdir = pa.createOutDir(pars_dict['nc_data_dir'])
    if not (cdir):
        exit()

    # convert each to netCDF4    
    for f in pars_dict['raw_files']:
        print('Converting: ', f)
        ed = open_raw(str(f), sonar_model=pars_dict['sonar_model'])
        # Henry B. Bigelow ICES code is 33HH
        ed['Platform']['platform_name'] = pars_dict['platform']['name']
        ed['Platform']['platform_type'] = pars_dict['platform']['ICES_type']
        ed['Platform']['platform_code_ICES'] = pars_dict['platform']['ICES_code']
        # the to_netcdf function seems to have an error catch, so I don't use "try"
        ed.to_netcdf(save_path=str(pars_dict['nc_data_dir']))
    

if __name__=='__main__':
    parser = argparse.ArgumentParser(description='Convert EK .raw files to \
        Echopype netCDF4 format')
    parser.add_argument('-sm', '--sonar_model', nargs='?', choices=['EK60', 'EK80'], 
            help='sonar model: EK60 or EK80')
    parser.add_argument('-dd', '--raw_data_dir', type=Path, help='raw data file \
        directory')
    parser.add_argument('-f', '--filenames', type=Path, default=[], nargs='+',
            help='data file name(s) with full path if no data directory is \
            provided: returns a list')
    parser.add_argument('-j', '--jsonfile', type=Path, help='json file full \
        path and file name')
    parser.add_argument('-pn', '--platform_name', help='Platform code: name')
    parser.add_argument('-pt', '--platform_type', help='Platform code: type')
    parser.add_argument('-pc', '--platform_code', help='Platform code: ICES code')
    parser.add_argument('-nc', '--nc_data_dir', type=Path, help='netCDF4 output \
            directory name')
    args = parser.parse_args()
    print(f'sonar_model: {args.sonar_model}, jsonfile: {args.jsonfile}')

    if (args.sonar_model is None and args.jsonfile is None):
        print('Mandatory Argument sonar model is not Provided! Try the -h option')
        exit()
    elif (args.raw_data_dir is None and len(args.filenames) == 0 and args.jsonfile is None):
        print('No files Provided! Try the -h option')
        exit()
    else:
        main(args)

    #if any(vars(args).values()):
    #    main(args)
    #else:
    #    print('No Arguments Provided! Try the -h option')


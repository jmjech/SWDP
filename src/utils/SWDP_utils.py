# coding=utf-8

#  THIS SOFTWARE AND ITS DOCUMENTATION ARE CONSIDERED TO BE IN THE PUBLIC DOMAIN
#  AND THUS ARE AVAILABLE FOR UNRESTRICTED PUBLIC USE. THEY ARE FURNISHED "AS
#  IS." THE AUTHORS, THE UNITED STATES GOVERNMENT, ITS INSTRUMENTALITIES,
#  OFFICERS, EMPLOYEES, AND AGENTS MAKE NO WARRANTY, EXPRESS OR IMPLIED,
#  AS TO THE USEFULNESS OF THE SOFTWARE AND DOCUMENTATION FOR ANY PURPOSE.
#  THEY ASSUME NO RESPONSIBILITY (1) FOR THE USE OF THE SOFTWARE AND
#  DOCUMENTATION; OR (2) TO PROVIDE TECHNICAL SUPPORT TO USERS.

"""
#####################################################################
# Developed by Mike Jech, michael.jech@noaa.gov
# 
# National Oceanic and Atmospheric Administration (NOAA)
# Northeast Fisheries Science Center (NEFSC)
# Woods Hole, MA USA
#
# utilities to work with echoPype data
#
# This code was modified from mask.py written by Rick Towler
#####################################################################
"""

import numpy as np
import matplotlib
import xarray as xr
import pandas as pd
from pathlib import Path
import sys
from sys import exit
import json
import argparse


class arg_parser:
    '''
    Class to parse arguments passed from a command line
    '''

    def __init__(self, showit=True):
        '''
        Initialize the dictionary that will be created with the arguments

        Input:
            arguments from argparse package
            showit: 
                True will display/print-to-screen the resulting dictionary
                False will not display/print-to-screen the resulting dictionary
        
        '''
        self.pars_dict = {}
        self.showit = showit


    def parse_args(self, args):
        '''
        Parse the argument list and return a dictionary with the file names and paths
        This should include arguments from all programs that use the argparse for
        command line arguments.

        Input:
            command line arguments as argparse object

        Output:
            dictionary with output file directories as the keys and filenames
            as the values
        '''

        # set the sonar_model parameter from the command line arguments
        # if it is not set there, it may be in the json file
        pars_dict = self.parse_sonar_model_from_args(args)

        # set the output directory for the netCDF4 files
        # if it is not set there, it may be in the json file
        pars_dict = self.parse_nc_from_args(args)

        # parse the file names and paths from the arguments
        # if it is not set there, it may be in the json file
        pars_dict = self.parse_filenames_from_args(args)

        # get the metadata
        #pars_dict = self.parse_metadata_from_args(args)

        if (args.jsonfile):
            # json file provided
            pars_dict = self.parse_json(args)

        # create the output file directory
        #if not self.createOutDir(self.pars_dict['nc_data_dir']):
        #    exit()

        if (self.showit):
            self.display_pars()

        return self.pars_dict


    def display_pars(self):
        '''
        print the parameters to the display

        Input:
            parameter dictionary

        Output:
            none
        '''
        for k, v in self.pars_dict.items():
            print('{}'.format(k))
            if (isinstance(v, list)):
                # a list
                for x in v:
                    print('  {}'.format(x))
            elif (isinstance(v, dict)):
                # a dictionary
                for k1, v1 in v.items():
                    print('  {}'.format(k1))
                    print('    {}'.format(v1))
            else:
                # a value
                print('  {}'.format(v))


    def parse_sonar_model_from_args(self, args):
        '''
        set the sonar model to that provided in the command line

        Input:
            command line arguments
            parameter dictionary

        Output:
            revised parameter dictionary
        '''
        if (args.sonar_model):
            self.pars_dict['sonar_model'] = args.sonar_model
        else:
            self.pars_dict['sonar_model'] = None
            #print('No sonar model provided! Try the -h option')
            #exit()


    def parse_nc_from_args(self, args):
        '''
        set the output netCDF4 directory
        the default output directory for netCDF4 files is netCDF4_Files and
          is located as a subdirectory of the .raw data files directory

        Input:
            command line arguments
            parameter dictionary

        Output:
            revised parameter dictionary
        '''
        default_nc_data_dir = Path('netCDF4_files')
        if (args.nc_data_dir):
            if (len(args.nc_data_dir) > 1):
                self.pars_dict['nc_data_dir'] = args.nc_data_dir
            else:
                self.pars_dict['nc_data_dir'] = default_nc_data_dir
        elif (args.filenames):
            self.pars_dict['nc_data_dir'] = args.filenames[0].parent / default_nc_data_dir
        elif (args.raw_data_dir):
            self.pars_dict['nc_data_dir'] = args.raw_data_dir.parent / default_nc_data_dir
        else:
            self.pars_dict['nc_data_dir'] = default_nc_data_dir


    def parse_filenames_from_args(self, args):
        '''
        populate the data file names and directories parameters
        the raw files can come from different directories. make a dictionary with
          netCDF4 output directory as the key and a list of the raw files
        CASES:
        file names are provided without specifying a data directory:
          file names must have the full path
          the output netCDF4 directory follows from the paths of the file names,
            where there can be different output directories
        data directory is specified with no file names:
          all .raw files are selected from the directory
          the output netCD4 directory follows from the data directory
        data directory and file names are provided:
          the specified files are selected and the netCD4 output directory follows
            from the data directory

        Input:
            command line arguments
            parameter dictionary

        Output:
            revised parameter dictionary
        '''
        #individual filenames were provided with no separate data directory
        if (args.filenames and not args.raw_data_dir):
            print('filenames without data directory')
            for f in args.filenames:
                raw_data_dir = f.parent
                self.pars_dict.setdefault('raw_files', []).append(f)
        # only a data directory was provided
        if (args.raw_data_dir and not args.filenames):
            print('data directory with no filenames was provided')
            for f in args.raw_data_dir.glob('**/*.raw'):
                #print('.raw file: ', f)
                self.pars_dict.setdefault('raw_files', []).append(args.raw_data_dir / f)
        # data directory and filenames were provided
        if (args.raw_data_dir and args.filenames):
            print('data directory with filenames were provided')
            for f in args.filenames:
                self.pars_dict.setdefault('raw_files', []).append(args.raw_data_dir / f)
        

    def parse_json(self, args):
        '''
        parse the json file
        overwrite files and paths in the par dictionary

        Input:
            command line arguments
            parameter dictionary

        Output:
            revised parameter dictionary
        '''

        print('json file provided')
        with open (args.jsonfile) as jsonfile:
            json_dict = json.load(jsonfile)

        # check the json sonar_model
        pars_dict = self.parse_sonar_model_from_json(args, json_dict)

        # get the json nc path
        pars_dict = self.parse_nc_from_json(args, json_dict)

        # get the json file names
        pars_dict = self.parse_filenames_from_json(args, json_dict)

        # get the metadata
        pars_dict = self.parse_metadata_from_json(args, json_dict)


    def parse_sonar_model_from_json(self, args, json_dict):
        '''
        confirm that the sonar model provided in the command line is the same as
          that in the json file. If not, set the sonar model to the JSON file
          value and ask the user if they want to continue

        Input:
            command line arguments
            parameter dictionary
            json dictionary

        Output:
            revised parameter dictionary
        '''
        if (self.pars_dict['sonar_model'] != json_dict['sonar_model']):
            print('The command line sonar model: {0}, does not match the JSON ' \
                'sonar model: {1}!'.format(self.pars_dict['sonar_model'], json_dict['sonar_model']))
            print('The JSON sonar model: {} will be used'.format(json_dict['sonar_model']))
            answ = input('Do you want to continue [y/n]? ')
            if (answ == 'y'):
                self.pars_dict['sonar_model'] = json_dict['sonar_model']
            else:
                exit()


    def parse_nc_from_json(self, args, json_dict):
        '''
        set the output netCDF4 directory
        the default output directory for netCDF4 files is netCDF4_Files and
          is located as a subdirectory of the .raw data files directory

        Input:
            command line arguments
            parameter dictionary

        Output:
            revised parameter dictionary
        '''
        default_nc_data_dir = Path('netCDF4_files')
        if (json_dict['path_config']['nc_data_dir']):
            if (len(json_dict['path_config']['nc_data_dir']) > 1):
                self.pars_dict['nc_data_dir'] = json_dict['path_config']['nc_data_dir']
            else:
                self.pars_dict['nc_data_dir'] = default_nc_data_dir
        elif (json_dict['path_config']['raw_data_filenames']):
            self.pars_dict['nc_data_dir'] = json_dict['path_config']['raw_data_filenames'][0].parent \
                    / default_nc_data_dir
        elif (json_dict['path_config']['raw_data_dir']):
            self.pars_dict['nc_data_dir'] = json_dict['path_config']['raw_data_dir'].parent \
                    / default_nc_data_dir
        else:
            self.pars_dict['nc_data_dir'] = default_nc_data_dir


    def parse_filenames_from_json(self, args, json_dict):
        '''
        Get the file names
        Input:
            command line arguments
            parameter dictionary
            json dictionary
        Output:
            revised parameter dictionary
        '''

        if (json_dict['path_config']):
            # only a data directory was provided
            if (json_dict['path_config']['raw_data_dir'] and not
                json_dict['path_config']['raw_data_filenames']):
                print('data directory with no filenames was provided')
                for f in json_dict['path_config']['raw_data_dir'].glob('**/*.raw'):
                    #print('.raw file: ', f)
                    self.pars_dict.setdefault('raw_files', []). \
                        append(json_dict['path_config']['raw_data_dir'] / Path(f))
            # individual filenames were provided with no data directory
            elif (json_dict['path_config']['raw_data_filenames'] and not
                json_dict['path_config']['raw_data_dir']):
                print('filenames without data directory')
                for f in json_dict['path_config']['raw_data_filenames']:
                    raw_data_dir = f.parent
                    self.pars_dict.setdefault('raw_files', []).append(Path(f))
            # data directory and filenames were provided
            elif (json_dict['path_config']['raw_data_dir'] and 
                json_dict['path_config']['raw_data_filenames']):
                print('data directory with filenames were provided in the json file')
                for f in json_dict['path_config']['raw_data_filenames']:
                    self.pars_dict.setdefault('raw_files', []). \
                         append(json_dict['path_config']['raw_data_dir'] / Path(f))
            else:
                print('No Data directory or files were provided in the json file!')
                print('Data directory and files should be provided in the arguments')
                exit()
        else:
            print('No Path Config in the json file!')
            exit()


    def parse_metadata_from_json(self, args, json_dict):
        '''
        get and enter metadata for the ship
        Input:
            command line arguments
            parameter dictionary
            json dictionary
        Output:
            updated parameter dictionary
        '''
        if ('json_dict' in locals()):
            if (json_dict['platform']):
                self.pars_dict.setdefault('platform', {}).update({'name' :
                    json_dict['platform']['name']})
                self.pars_dict.setdefault('platform', {}).update({'ICES_type' :
                    json_dict['platform']['ICES_type']})
                self.pars_dict.setdefault('platform', {}).update({'ICES_code' :
                    json_dict['platform']['ICES_code']})
        else:
            if (args.platform_name):
                self.pars_dict.setdefault('platform', {}).update({'name' : args.platform_name})
            else:
                self.pars_dict.setdefault('platform', {}).update({'name' : 'NA'})
            if (args.platform_type):
                self.pars_dict.setdefault('platform', {}).update({'ICES_type' : args.platform_type})
            else:
                self.pars_dict.setdefault('platform', {}).update({'ICES_type' : 'NA'})
            if (args.platform_code):
                self.pars_dict.setdefault('platform', {}).update({'ICES_code' : args.platform_code})
            else:
                self.pars_dict.setdefault('platform', {}).update({'ICES_code' : 'NA'})


    def createOutDir(self, outputdir):
        '''
        Create an ouput directory for the netCDF4 files

        Input:
            output directory name with full path
            This should be a pathlib object. If not convert to one
            
        Output:
            True/False: True if the directory was created or already existed
                        False if the directory was not able to be created
        '''
        # check that the output directory name is a pathlib object
        if not isinstance(outputdir, Path):
            outputdir = Path(outputdir)

        # create the output directory
        success = True
        if (outputdir.exists()):
            print('Directory {0} exists'.format(outputdir))
            success = True
        else:
            try:
                outputdir.mkdir()
                success = True
            except OSError:
                print('Unable to create output directory {0}'.format(outputdir))
                success = False
                #exit()
            else:
                print('Output directory created {0}'.format(outputdir))
                success = True
        return(success)



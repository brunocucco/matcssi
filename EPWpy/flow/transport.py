import numpy as np

from EPWpy.EPWpy_prepare import py_prepare
from EPWpy.EPWpy_run import py_run

class flow_manager(py_prepare, py_run):

    def __init__(self, data = None):

        self.data = data

    def scf_to_ph_flow(func):

        def inner(self,*kwargs):

            self.run_serial = True
            self.prepare(1,type_run = 'scf')
            self.run(self.procs,type_run = 'scf')
            self.prepare(1,type_run = 'nscf')
            self.run(self.procs,type_run = 'nscf')
            self.prepare(1,type_run = 'ph')
            self.run(self.procs,type_run = 'ph')


            func(self, *kwargs)

    @scf_to_ph_flow
    def transport_flow(self):

        epwin={}
        if ('ncarrier' in self.epw_params.keys()):
            epwin['ncarrier'] = self.epw_params['ncarrier']
            del self.epw_params['ncarrier']
 
        self.epw_params.update({'elph':'.true.'})
        self.prepare(1,type_run='epw1')
        self.run(self.procs,'epw1')
 
 
       
 
        if ('ncarrier' in epwin.keys()):
            self.epw_params['ncarrier'] = epwin['ncarrier']
        else:
            self.epw_params['ncarrier'] = 1E13
            print('setting a default carrier concentration of 1E13 for ncarrier')
         
        if ('hole_mobility' in self.epw_params.keys()): 
 
            self.epw_params['ncarrier'] *=-1
 
        self.epw_params.update({'scattering':'.true.',
                                'int_mob':'.false.',
                                'carrier':'.true.'})
        self.prepare(1,type_run='epw2')
        self.run(self.procs,'epw2')

   

import numpy as np
import os
import subprocess as sp
from utilities.set_files import*
from utilities.epw_pp import *
from utilities.printing import *

class py_prepare(set_dir):
    """
    py_prepare class prepares the input/output files for EPW calculations
    Mostly used for transferring files for EPW calculations
    """
    def __init__(self,prefix,pseudo, files=[]):
        """
        Preparation init 
        """
        self.prefix=prefix
        self.pseudo=pseudo  
        self.files = files
        self.folder_name = 'dummy'

    def prepare_scf(self, name = 'scf', filename = 'scf.in'):
        """ 
        Transfer file of scf 
        """
        self.makedir(name)
        self.run(f'{filename}','./scf')

    def prepare_post_scf(self, name, filename):

        self.makedir(name)
        self.run_transfer(name)
        self.run(f'{filename}',f'./{name}')
        self.run('./scf/'+str(self.prefix)+'.save',f'./{name}')

    def prepare_nscf(self, name = 'nscf', filename = 'nscf.in'):
        """ 
        Transfer nscf files 
        """
        self.prepare_post_scf(name, filename)

    def prepare_bs(self, name = 'bs', filename = 'bs.in'):

        self.prepare_post_scf(name, filename)

    def prepare_ph(self, name = 'ph', filename = 'ph.in'):
        """ 
        Prepares phonon calculation 
        """
        self.prepare_post_scf(name, filename)
 
    def prepare_q2r(self, name='ph', filename = 'q2r.in'):
        """ 
        Prepares a q2r calculation 
        """
        self.run(f'{filename}','./ph')

    def prepare_bands(self, filename = 'bands.in'):
        """ 
        prepares bands calculation 
        """
        self.run('bands.in','./bs')

    def prepare_zg(self, name = 'zg', filename = 'zg.in'):
        """ 
        Prepares ZG calculation 
        """
        self.makedir(name)

        for file in self.files:
            self.run(file,f' ./{name}') 
        self.run(f'{filename}',f'./{name}')
        self.run('./scf/'+str(self.prefix)+'.save','./zg')
        self.run('./ph/_ph0',f'./{name}')
        self.run('./ph/*.fc',f'./{name}')
        self.run('./scf/scf.in',f'./{name}')

    def prepare_eps(self, name = 'eps', filename = 'eps.in'):
        """ 
        Prepares epsilon.x calculation for QE 
        """
        self.prepare_post_scf(name, filename)
 
    def prepare_epw1(self, name = 'epw', filename='epw1.in'):
        """ 
        Prepares epw1 coarse grid calculation 
        """
        self.makedir(name)
        self.run('./nscf/'+str(self.prefix)+'.save',f'./{name}')
        self.run(f'{filename}',f'./{name}')
        self.run('./ph/_ph0',f' ./{name}')
        self.run('./ph/'+str(self.prefix)+'.dyn*',f'./{name}')
        self.run_transfer(name)
        self.changedir(name)
        self.pp()
        self.changedir('../')

    def prepare_epw2(self, name = 'epw', filename = 'epw2.in'): 
        """ 
        Prepares a second interpolated epw claculation 
        """
        self.run_transfer(name)
        self.run(f'{filename}',f'./{name}')

    def prepare_epw3(self, name = 'epw', filename = 'epw3.in'):
        """ 
        Prepares a third epw calculation 
        """
        self.run_transfer(name) 
        self.run(f'{filename}',f'./{name}')

    def prepare_wannier(self, name = 'wannier', filename = ''):
        """ 
        Prepares Wannier files 
        """
        self.makedir(name)
        self.run_transfer(name)
        self.run('./nscf/'+str(self.prefix)+'.save',f'./{name}')
        self.run(str(self.prefix)+'.win',f'./{name}')
        self.run(str(self.prefix)+'.pw2wan',f'./{name}')

    def prepare_new(self):
        """ Prepares a new run on any type """
        self.makedir(self.folder_name)
        self.run_transfer(self.outfile)
        self.run(self.infile,self.outfile)

    def run_transfer(self, name):
        """ Runner for file transfer """
        for file in self.files:
            if(file !=None):
                self.run(file,f' ./{name}')
        

    def run(self,infile,outfile):

        sp.Popen('cp -r '+str(infile)+'  '+str(outfile), shell=True).wait()

    def pp(self):
        try:
            prefix=self.prefix.replace('\'','')
            
            run_pp(prefix)
        except FileNotFoundError:
            prefix='\''+str(prefix)+'\''
            run_pp(prefix)


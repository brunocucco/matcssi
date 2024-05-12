import numpy as np
import os
import subprocess as sp
from utilities.set_files import*
from utilities.epw_pp import *

class py_prepare(set_dir):

    def __init__(self,prefix,pseudo, files=[]):
        """preparation init """
        self.prefix=prefix
        self.pseudo=pseudo  
        self.files = files

    def prepare_scf(self,name='scf'):
        """ transfer file of scf """
        self.makedir(name)
        self.run('scf.in','./scf')

    def prepare_nscf(self):
        """ Transfer nscf files """
        self.makedir('nscf')
        self.run('nscf.in','./nscf')
        self.run('./scf/'+str(self.prefix)+'.save','./nscf')

    def prepare_bs(self):
        self.makedir('bs')
        self.run('bs.in','./bs')
        self.run('./scf/'+str(self.prefix)+'.save','./bs')

    def prepare_ph(self):
        """ Prepares phonon calculation """
        self.makedir('ph')
        self.run('cp ph.in','./ph')
        self.run('./scf/'+str(self.prefix)+'.save','./ph')

    def prepare_q2r(self):
        """ Prepares a q2r calculation """
        self.run('q2r.in','./ph')

    def prepare_bands(self):
        """ prepares bands calculation """
        self.run('bands.in','./bs')

    def prepare_zg(self):
        """ Prepares ZG calculation """
        self.makedir('zg')
        self.run('zg.in','./zg')
        self.run('./scf/'+str(self.prefix)+'.save','./zg')
        self.run('./ph/_ph0','./zg')
        self.run('./ph/*.fc','./zg')
        self.run('./scf/scf.in','./zg')

    def prepare_eps(self):
        """ Prepares epsilon.x calculation for QE """
        self.makedir('eps')
        self.run('eps.in', './eps')
        self.run('./nscf/'+str(self.prefix)+'.save','./eps')
        self.run('./nscf/*wfc*','./eps')

    def prepare_epw1(self):
        """ Prepares epw1 coarse grid calculation """
        self.makedir('epw')
        self.run('./nscf/'+str(self.prefix)+'.save','./epw')
        self.run('epw1.in','./epw')
        self.run('./ph/_ph0',' ./epw/')
        self.run('./ph/'+str(self.prefix)+'.dyn*','./epw')
        for file in self.files:
            self.run(file,' ./epw')
        self.changedir('epw')
        self.pp()
        self.changedir('../')

    def prepare_epw2(self): 
        """ Prepares a second interpolated epw claculation """
        for file in self.files:
            if(file !=None):
                self.run(file,' ./epw')
        self.run('epw2.in','./epw')

    def prepare_epw3(self, filename='epw3'):
        """ Prepares a third epw calculation """
        for file in self.files:
            self.run(file,' ./epw')
 
        self.run(filename+'.in,./epw')

    def prepare_wannier(self):
        """ Prepares Wannier files """
        self.makedir('wannier')
        self.run('./nscf/'+str(self.prefix)+'.save','./wannier')
        self.run(str(self.prefix)+'.win','./wannier')
        self.run(str(self.prefix)+'.pw2wan','./wannier')

    def prepare_new(self):
        """ Prepares a new run on any type """
        for file in self.files:
            if(file !=None):
                self.run(file,self.outfile)
        self.run(self.infile,self.outfile)


    def run(self,infile,outfile):

        sp.Popen('cp -r '+str(infile)+'  '+str(outfile), shell=True).wait()

    def pp(self):
        try:
            prefix=self.prefix.replace('\'','')
            
            run_pp(prefix)
        except FileNotFoundError:
            prefix='\''+str(prefix)+'\''
            run_pp(prefix)


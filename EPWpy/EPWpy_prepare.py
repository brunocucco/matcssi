import numpy as np
import os
import subprocess as sp
from utilities.set_files import*
from utilities.epw_pp import *

class py_prepare(set_dir):

    def __init__(self,prefix,pseudo):
        """preparation init """
        self.prefix=prefix
        self.pseudo=pseudo  
    def prepare_scf(self):
        self.makedir('scf')
        os.system('cp scf.in ./scf')
    def prepare_nscf(self):
        self.makedir('nscf')
        os.system('cp nscf.in ./nscf')
        os.system('cp -r ./scf/'+str(self.prefix)+'.save ./nscf')
    def prepare_bs(self):
        self.makedir('bs')
        os.system('cp bs.in ./bs')
        os.system('cp -r ./scf/'+str(self.prefix)+'.save ./bs')
    def prepare_ph(self):
        self.makedir('ph')
        os.system('cp ph.in ./ph')
        os.system('cp -r ./scf/'+str(self.prefix)+'.save ./ph')
    def prepare_q2r(self):
        os.system('cp q2r.in ./ph')
        
    ### Shashi ####

    def prepare_bands(self):
        os.system('cp bands.in ./bs')

    def prepare_matdyn(self):
        os.system('cp matdyn.in ./ph')
        
    def prepare_nscf_tetra(self):
        self.makedir('nscf_tetra')
        os.system('cp nscf.in ./nscf_tetra')
        os.system('cp -r ./scf/'+str(self.prefix)+'.save ./nscf_tetra')

    def prepare_dos(self, type_run='nscf_tetra'):
        if type_run=='nscf':
            os.system('cp dos.in ./nscf')
        else:
            os.system('cp dos.in ./nscf_tetra')
            
    def prepare_pdos(self, type_run='nscf_tetra'):
        if type_run=='nscf':
            os.system('cp pdos.in ./nscf')
        else:
            os.system('cp pdos.in ./nscf_tetra')
            
    def prepare_fbw(self):
        self.makedir('fbw')
        sp.Popen('ln -sf ../epw/'+str(self.prefix)+'.ephmat/ ./fbw/',shell=True)
        sp.Popen('cp ./epw/*.fmt ./fbw',shell=True)
        sp.Popen('cp ./epw/'+str(self.prefix)+'.a2f ./fbw',shell=True)
        sp.Popen('cp ./epw/'+str(self.prefix)+'.dos ./fbw',shell=True)
        sp.Popen('cp fbw.in ./fbw',shell=True)
        
    def prepare_fbw_mu(self):
        self.makedir('fbw_mu')
        sp.Popen('ln -sf ../epw/'+str(self.prefix)+'.ephmat/ ./fbw_mu/',shell=True)
        sp.Popen('cp ./epw/*.fmt ./fbw_mu',shell=True)
        sp.Popen('cp ./epw/'+str(self.prefix)+'.a2f ./fbw_mu',shell=True)
        sp.Popen('cp ./epw/'+str(self.prefix)+'.dos ./fbw_mu',shell=True)
        sp.Popen('cp fbw_mu.in ./fbw_mu',shell=True)
        
   ########

    def prepare_zg(self):
        self.makedir('zg')
        os.system('cp zg.in ./zg')
        os.system('cp -r ./scf/'+str(self.prefix)+'.save ./zg')
        os.system('cp -r ./ph/_ph0 ./zg')
        os.system('cp ./ph/*.fc ./zg')
        os.system('cp ./scf/scf.in ./zg')
    def prepare_eps(self):
        self.makedir('eps')
        os.system('cp eps.in ./eps')
        os.system('cp -r ./nscf/'+str(self.prefix)+'.save ./eps')
        os.system('cp -r ./nscf/*wfc* ./eps')
    def prepare_epw1(self):
        self.makedir('epw')
        sp.Popen('cp -r ./nscf/'+str(self.prefix)+'.save ./epw',shell=True)
        sp.Popen('cp -r epw1.in ./epw',shell=True)
        sp.Popen('cp -r ./ph/_ph0'+' ./epw/',shell=True)
        sp.Popen('cp -r ./ph/'+str(self.prefix)+'.dyn* ./epw',shell=True)
        #sp.Popen('cp -r ./ph/'+str(self.prefix)+'.dvscf* ./epw',shell=True)
        sp.Popen('cp -r LGX.txt ./epw',shell=True).wait()
        self.changedir('epw')
        self.pp()
        self.changedir('../')


    def prepare_epw2(self): 

        sp.Popen('cp epw2.in ./epw',shell=True)
    
    def prepare_epw3(self, filename='epw3'):

        sp.Popen('cp '+filename+'.in ./epw',shell=True)

    def prepare_wannier(self):
        self.makedir('wannier')
        print('cp -r ./nscf/'+str(self.prefix)+'.save ./wannier')
        sp.Popen('cp -r ./nscf/'+str(self.prefix)+'.save ./wannier',shell=True)
        sp.Popen('cp -r '+str(self.prefix)+'.win ./wannier',shell=True)
        sp.Popen('cp -r '+str(self.prefix)+'.pw2wan ./wannier',shell=True)

    def pp(self):
        try:
            prefix=self.prefix.replace('\'','')
            
            run_pp(prefix)
        except FileNotFoundError:
            prefix='\''+str(prefix)+'\''
            run_pp(prefix)


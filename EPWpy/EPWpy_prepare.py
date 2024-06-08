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

    ### Shashi ####
    def prepare_bands(self):
        os.system('cp bands.in ./bs')

    def prepare_matdyn(self):
        os.system('cp matdyn.in ./ph')
        
    def prepare_nscf2supercond(self):
        os.system('cp nscf2supercond.in ./nscf')
        
    def prepare_phdos(self):
        os.system('cp phdos.in ./ph')
        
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
        sp.Popen('cp ./epw/'+str(self.prefix)+'.a2f ./fbw',shell=True)
        sp.Popen('cp fbw.in ./fbw',shell=True)
        
    def prepare_outerbands(self):
        self.makedir('epw_outerbands')
        sp.Popen('ln -sf ../epw/'+str(self.prefix)+'.ephmat/ ./epw_outerbands/',shell=True)
        sp.Popen('cp ./epw/*.fmt ./epw_outerbands',shell=True)
        sp.Popen('cp ./epw/'+str(self.prefix)+'.a2f ./epw_outerbands',shell=True)
        sp.Popen('cp epw_outerbands.in ./epw_outerbands',shell=True)
        
    def prepare_fbw_mu(self):
        self.makedir('fbw_mu')
        sp.Popen('ln -sf ../epw/'+str(self.prefix)+'.ephmat/ ./fbw_mu/',shell=True)
        sp.Popen('cp ./epw/crystal.fmt ./fbw_mu/',shell=True)
        sp.Popen('cp ./epw/epwdata.fmt ./fbw_mu/',shell=True)
        sp.Popen('cp ./epw/vmedata.fmt ./fbw_mu/',shell=True)
        sp.Popen('cp ./epw/wigner.fmt ./fbw_mu/',shell=True)
        sp.Popen('cp ./epw/selecq.fmt ./fbw_mu/',shell=True)
        sp.Popen('cp ./epw/'+str(self.prefix)+'.a2f ./fbw_mu',shell=True)
        #sp.Popen('cp ./epw/'+str(self.prefix)+'.dos ./fbw_mu',shell=True)
        sp.Popen('cp fbw_mu.in ./fbw_mu',shell=True)
        
    def prepare_nesting(self):
        self.makedir('nesting')
        sp.Popen('cp ./epw/'+str(self.prefix)+'.epmatwp ./nesting/',shell=True)
        sp.Popen('cp ./epw/crystal.fmt ./nesting/',shell=True)
        sp.Popen('cp ./epw/epwdata.fmt ./nesting/',shell=True)
        sp.Popen('cp ./epw/vmedata.fmt ./nesting/',shell=True)
        sp.Popen('cp ./epw/wigner.fmt ./nesting/',shell=True)
        sp.Popen('cp ./epw/'+str(self.prefix)+'.ukk ./nesting/',shell=True)
        sp.Popen('cp ./ph/'+str(self.prefix)+'_band.kpt ./nesting/',shell=True)
        sp.Popen('cp nesting.in ./nesting/',shell=True)
        
    def prepare_phselfen(self):
        self.makedir('phselfen')
        sp.Popen('cp ./epw/'+str(self.prefix)+'.epmatwp ./phselfen/',shell=True)
        sp.Popen('cp ./epw/crystal.fmt ./phselfen/',shell=True)
        sp.Popen('cp ./epw/epwdata.fmt ./phselfen/',shell=True)
        sp.Popen('cp ./epw/vmedata.fmt ./phselfen/',shell=True)
        sp.Popen('cp ./epw/wigner.fmt ./phselfen/',shell=True)
        sp.Popen('cp ./epw/'+str(self.prefix)+'.ukk ./phselfen/',shell=True)
        sp.Popen('cp ./ph/'+str(self.prefix)+'_band.kpt ./phselfen/',shell=True)
        sp.Popen('cp phselfen.in ./phselfen/',shell=True)
        
   ########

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


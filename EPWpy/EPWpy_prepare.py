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
        self.run('ph.in','./ph')
        self.run('./scf/'+str(self.prefix)+'.save','./ph')

    def prepare_q2r(self):
        """ Prepares a q2r calculation """
        os.system('cp q2r.in ./ph')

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


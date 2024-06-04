import numpy as np
#import scipy
import argparse
from Logo import plot_logo
from EPWpy_run import *
from EPWpy_prepare import *
from EPWpy_analysis import *
from BGW.EPWpy_BGW import *
from QE.EPWpy_QE import *
from default.set_default import *
from utilities.PW_util import *
from structure.lattice import *
from error_handling.error_handler import *
import os
import utilities

class EPWpy(set_default_vals, py_BGW, py_QE, py_analysis, job_status, lattice):#(py_prepare,py_run,py_analysis):
    """ EPWpy provides a python interface for codes including QE, BGW and EPW """
    def __init__(self,type_input,system='si',code='.',env='mpirun'):
        """ The EPWpy is a utility that wraps EPW """
        self.transfer_file=[]
        self.epwpy_logo()
        self.system=system
        self.code=code
        self.home=os.getcwd()
        self.env=env
        os.system('mkdir -p '+self.system)
        self.default_values()
        self.set_values(type_input)

        self.Run = py_run(1,self.env,self.code)
        self.Prepare= py_prepare(self.prefix,self.pseudo, files=[])      
    def epwpy_logo(self):
        plot_logo()
       
    def prepare(self,procs,type_run='scf',infile='epw3',transfer_file=[]):
        """ This function prepares various runs for EPWpy """
        if(len(transfer_file) !=0):
            for file in transfer_file:
                self.transfer_file.append(file)
        self.prep=py_prepare(self.prefix,self.pseudo,self.transfer_file)
        if(type_run=='scf'):
            self.set_work()
            self.prep.prepare_scf()
            self.set_home()
        elif(type_run=='nscf'):
            self.set_work()
            self.prep.prepare_nscf()
            self.set_home()	
        elif(type_run=='bs'):
            self.set_work()
            self.prep.prepare_bs()
            self.set_home()	
        elif(type_run=='ph'):
            self.set_work()
            self.prep.prepare_ph()
            self.set_home()
        elif(type_run=='epw1'):
            self.set_work()
            self.prep.prepare_epw1()
            self.set_home()
        elif(type_run=='epw2'):
            self.set_work()
            self.prep.prepare_epw2()
            self.set_home()
        elif(type_run=='epw3'):
            self.set_work()
            self.prep.prepare_epw3(infile)
            self.set_home()
        elif(type_run=='q2r'):
            self.set_work()
            self.prep.prepare_q2r()
            self.set_home()
        elif(type_run=='zg'):
            self.set_work()
            self.prep.prepare_zg()
            self.set_home()
        elif(type_run=='wannier'):
            self.set_work()
            self.prep.prepare_wannier()
            self.set_home()
        elif(type_run=='eps'):
            self.set_work()
            self.prep.prepare_eps()
            self.set_home()
        ### Shashi #####
        elif(type_run=='bands'):
            self.set_work()
            self.prep.prepare_bands()
            self.set_home()
        elif(type_run=='nscf2supercond'):
            self.set_work()
            self.prep.prepare_nscf2supercond()
            self.set_home()
        elif(type_run=='matdyn'):
            self.set_work()
            self.prep.prepare_matdyn()
            self.set_home()
        elif(type_run=='phdos'):
            self.set_work()
            self.prep.prepare_phdos()
            self.set_home()
        elif(type_run=='nscf_tetra'):
            self.set_work()
            self.prep.prepare_nscf_tetra()
            self.set_home()
        elif(type_run=='dos'):
            self.set_work()
            self.prep.prepare_dos()
            self.set_home()
        elif(type_run=='pdos'):
            self.set_work()
            self.prep.prepare_pdos()
            self.set_home()
        elif(type_run=='fbw'):
            self.set_work()
            self.prep.prepare_fbw()
            self.set_home()
        elif(type_run=='fbw_mu'):
            self.set_work()
            self.prep.prepare_fbw_mu()
            self.set_home()
        elif(type_run=='nesting'):
            self.set_work()
            self.prep.prepare_nesting()
            self.set_home()
        elif(type_run=='phselfen'):
            self.set_work()
            self.prep.prepare_phselfen()
            self.set_home()
        elif(type_run=='epw_outerbands'):
            self.set_work()
            self.prep.prepare_outerbands()
            self.set_home()
     ###############

    def run(self,procs,type_run='scf',infile='epw3'):
        self.run_QE=py_run(procs,self.env,self.code)
        self.run_QE.serial=self.run_serial
        if(type_run=='scf'):
            self.set_work()
            print(self.pseudo)
            self.run_QE.run_scf()
            self.set_home()
        elif(type_run=='nscf'):
            self.set_work()
            self.run_QE.run_nscf()
            self.set_home()	
        elif(type_run=='bs'):
            self.set_work()
            self.run_QE.run_bs()
            self.set_home()	
        elif(type_run=='ph'):
            self.set_work()
            self.run_QE.run_ph()
            self.set_home()
        elif(type_run=='epw1'):
            self.set_work()
            self.run_QE.run_epw1()
            self.set_home()
        elif(type_run=='epw2'):
            self.set_work()
            self.run_QE.run_epw2()
            self.set_home()
        elif(type_run=='epw3'):
            self.set_work()
            self.run_QE.run_epw3(filename=infile)
            self.set_home()
        elif(type_run=='q2r'):
            self.set_work()
            self.run_QE.run_q2r()
            self.set_home()
        elif(type_run=='zg'):
            self.set_work()
            self.run_QE.run_zg()
            self.set_home()
        elif(type_run=='eps'):
            self.set_work()
            self.run_QE.run_eps()
            self.set_home()
         #### Shashi ###############
        elif(type_run=='nscf_tetra'):
            self.set_work()
            self.run_QE.run_nscf_tetra()
            self.set_home()	
        elif(type_run=='bands'):
            self.set_work()
            self.run_QE.run_bands()
            self.set_home()
        elif(type_run=='nscf2supercond'):
            self.set_work()
            self.run_QE.run_nscf2supercond()
            self.set_home()
        elif(type_run=='matdyn'):
            self.set_work()
            self.run_QE.run_matdyn()
            self.set_home()
        elif(type_run=='phdos'):
            self.set_work()
            self.run_QE.run_phdos()
            self.set_home()
        elif(type_run=='dos'):
            self.set_work()
            self.run_QE.run_dos()
            self.set_home()
        elif(type_run=='pdos'):
            self.set_work()
            self.run_QE.run_pdos()
            self.set_home()
        elif(type_run=='fbw'):
            self.set_work()
            self.run_QE.run_fbw()
            self.set_home()
        elif(type_run=='fbw_mu'):
            self.set_work()
            self.run_QE.run_fbw_mu()
            self.set_home()
        elif(type_run=='nesting'):
            self.set_work()
            self.run_QE.run_nesting()
            self.set_home()
        elif(type_run=='phselfen'):
            self.set_work()
            self.run_QE.run_phselfen()
            self.set_home()
        elif(type_run=='epw_outerbands'):
            self.set_work()
            self.run_QE.run_epw_outerbands()
            self.set_home()
        ############################
        elif(type_run=='wannier'):
            self.set_work()
            self.run_QE.run_wannier(name=self.prefix)
            self.set_home()
        elif(type_run=='GW'):
            self.set_work()
            self.run_QE.run_nscf(folder='./GW/wfn',name='wfn')
            self.run_QE.run_pw2bgw(folder='./',name=self.prefix)
            self.set_home()
            self.set_work()
            self.run_QE.run_nscf(folder='./GW/wfnq',name='wfnq')
            self.run_QE.run_pw2bgw(folder='./',name=self.prefix)
            self.set_home()
            self.set_work()
            self.run_QE.run_nscf(folder='./GW/wfnfi',name='wfnfi')
            self.run_QE.run_pw2bgw(folder='./',name=self.prefix)
            self.set_home()
        elif(type_run=='epsilon'):
            self.set_work()
            self.run_QE.run_epsilon(folder='./GW/epsilon',name='epsilon')
            self.set_home()
        elif(type_run=='sigma'):
            self.set_work()
            self.run_QE.run_sigma(folder='./GW/sigma',name='sigma')
            self.set_home()

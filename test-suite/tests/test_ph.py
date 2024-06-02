import numpy as np
import os
import sys
sys.path.insert(0,str(os.getcwd())+'/../EPWpy/')
print(str(os.getcwd())+'../EPWpy/')
from EPWpy import *
from test_extract import *
import pytest


    
def test_ph():
    benchmark=33.887647624
    cwd=os.getcwd()
    QE=cwd+'/build/q-e/bin'
    QE='/workspace/Sabya/codes/q-e_fix/bin'   
    system = 'ph' 
    try:
        silicon=EPWpy({'prefix':'\'si\'','structure':'silicon.poscar','pseudo_auto': True,'ecutwfc':40,'ecutrho':160,'verbosity':'\'high\''},
            code=QE,env='mpirun -np 1', system = 'ph')
    except:
        silicon=EPWpy({'prefix':'\'si\'','structure':'silicon.poscar','pseudo_auto': True,'ecutwfc':40,'ecutrho':160,'verbosity':'\'high\''},
            code=QE,env='mpirun --allow-run-as-root')
    silicon.run_serial=True 
 
    silicon.scf(electrons={'conv_thr':'1E-11'},
                kpoints={'kpoints':[[3,3,3]]},
                control={'calculation':'\'scf\''}) 

    silicon.prepare(1,type_run='scf')
    silicon.run(1,'scf')
    silicon.ph(phonons={'nq1':2,'nq2':2,'nq3':2})
    silicon.prepare(1,type_run='ph')
    silicon.run(1,type_run='ph')

    cwd=os.getcwd()
    eps=extract_dielectric(cwd+f'/{system}/ph/ph.out')
    del silicon    
    T_F=match_benchmark(benchmark,eps)
    assert(T_F)==True





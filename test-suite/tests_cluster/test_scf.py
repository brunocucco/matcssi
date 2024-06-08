import numpy as np
import os
import sys
sys.path.insert(0,str(os.getcwd())+'/../EPWpy/')
print(str(os.getcwd())+'../EPWpy/')
from EPWpy import *
from test_extract import *
import pytest

def test_scf():
    benchmark=-16.88017346
    cwd=os.getcwd()

    QE=cwd+'/build/q-e/bin'
    system = 'scf'
    silicon=EPWpy({'prefix':'\'si\'','structure':'silicon.poscar','pseudo_auto': True,'ecutwfc':40,'ecutrho':160,'verbosity':'\'high\''},
            code=QE,env='mpirun --allow-run-as-root', system = system)
    silicon.run_serial=True 
 
    silicon.scf(electrons={'conv_thr':'1E-11'},kpoints={'kpoints':[[3,3,3]]})
    silicon.prepare(1,type_run='scf')
    silicon.run(1,'scf')

    cwd=os.getcwd()
   
    tot_energy=extract_total_energy(cwd+f'/{system}/scf/scf.out')
    T_F=match_benchmark(benchmark,tot_energy)
    assert(T_F)==True




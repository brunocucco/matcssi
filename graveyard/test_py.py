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
    QE='/workspace/Sabya/codes/q-e_fix/bin'   
    try:
        silicon=EPWpy({'prefix':'\'si\'','structure':'silicon.poscar','pseudo_auto': True,'ecutwfc':40,'ecutrho':160,'verbosity':'\'high\''},
            code=QE,env='mpirun')
    except:
        silicon=EPWpy({'prefix':'\'si\'','structure':'silicon.poscar','pseudo_auto': True,'ecutwfc':40,'ecutrho':160,'verbosity':'\'high\''},
            code=QE,env='mpirun --allow-run-as-root')
 
    silicon.scf(electrons={'conv_thr':'1E-11'},kpoints={'kpoints':[[3,3,3]]})
    silicon.prepare(1,type_run='scf')
    silicon.run(1,'scf')

    cwd=os.getcwd()
   
    tot_energy=extract_total_energy(cwd+'/si/scf/scf.out')
    T_F=match_benchmark(benchmark,tot_energy)
    assert(T_F)==True
    
def test_nscf():
    benchmark=6.1269
    cwd=os.getcwd()
    QE=cwd+'/build/q-e/bin'
    QE='/workspace/Sabya/codes/q-e_fix/bin'   
 
    try:
        silicon=EPWpy({'prefix':'\'si\'','structure':'silicon.poscar','pseudo_auto': True,'ecutwfc':40,'ecutrho':160,'verbosity':'\'high\''},
            code=QE,env='mpirun')
    except:
        silicon=EPWpy({'prefix':'\'si\'','structure':'silicon.poscar','pseudo_auto': True,'ecutwfc':40,'ecutrho':160,'verbosity':'\'high\''},
            code=QE,env='mpirun --allow-run-as-root')
 
    silicon.scf(electrons={'conv_thr':'1E-11'},kpoints={'kpoints':[[3,3,3]]})
    silicon.prepare(1,type_run='scf')
    silicon.run(1,'scf')
    silicon.nscf(kpoints={'grid':[6,6,6],'kpoints_type': 'crystal'})
    silicon.prepare(1,type_run='nscf')
    silicon.run(1,type_run='nscf')
  
    cwd=os.getcwd()
    HUMO=extract_HUMO(cwd+'/si/nscf/nscf.out')
    
    T_F=match_benchmark(benchmark,HUMO)
    assert(T_F)==True

    
def test_ph():
    benchmark=33.887647624
    cwd=os.getcwd()
    QE=cwd+'/build/q-e/bin'
    QE='/workspace/Sabya/codes/q-e_fix/bin'   
 
    try:
        silicon=EPWpy({'prefix':'\'si\'','structure':'silicon.poscar','pseudo_auto': True,'ecutwfc':40,'ecutrho':160,'verbosity':'\'high\''},
            code=QE,env='mpirun -np 1')
    except:
        silicon=EPWpy({'prefix':'\'si\'','structure':'silicon.poscar','pseudo_auto': True,'ecutwfc':40,'ecutrho':160,'verbosity':'\'high\''},
            code=QE,env='mpirun --allow-run-as-root')
 
    silicon.scf(electrons={'conv_thr':'1E-11'},kpoints={'kpoints':[[3,3,3]]})
    silicon.prepare(1,type_run='scf')
    silicon.run(1,'scf')
    silicon.ph(phonons={'nq1':2,'nq2':2,'nq3':2})
    silicon.prepare(1,type_run='ph')
    silicon.run(1,type_run='ph')

    cwd=os.getcwd()
    eps=extract_dielectric(cwd+'/si/ph/ph.out')
    
    T_F=match_benchmark(benchmark,eps)
    assert(T_F)==True





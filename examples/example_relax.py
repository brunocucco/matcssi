import numpy as np
import os
import sys
import EPWpy
from EPWpy import EPWpy
from EPWpy.utilities import k_gen
from EPWpy.QE.PW_util import *

### Change the code directory ###
QE='/workspace/Sabya/codes/q-e_fix/bin'


silicon=EPWpy.EPWpy({'prefix':'\'si\'','structure_mp':"mp-149",'pseudo_auto': True,'verbosity':'\'high\''},
        env='mpirun')
silicon.run_serial = True


## Relaxation blocks ##
silicon.iondynamics = True
silicon.celldynamics = True
silicon.scf(ions={'ion_dynamics':'bfgs'}, control = {'calculation':'\'vc-relax\'','nstep':2},electrons = {'conv_thr':'1E-11'},kpoints={'kpoints':[[3,3,3]]},name = 'relax')
silicon.prepare(4,'scf',infile = 'relax.in')
silicon.run(4,'scf',infile='relax')
silicon.pw_util = silicon.PW_utilities()
##----------------------##

print(silicon.pw_cell_parameters)
print('old_positions:', silicon.pw_atomic_positions['atomic_pos'])
print('old_cell_parameters:', silicon.pw_cell_parameters['lattice_vector'])
silicon.pw_cell_parameters['lattice_vector'] = obtain_cell_parameters(silicon.pw_util.file)
_,silicon.pw_atomic_positions['atomic_pos']=obtain_atomic_positions(2,silicon.pw_util.file)
print('new_positions:', silicon.pw_atomic_positions['atomic_pos'])
print('new_cell_parameters:', silicon.pw_cell_parameters['lattice_vector'])


# Visualize structure ###
#app = silicon.display_lattice(supercell=[2,2,2])
#app.run()
####


##### SCF Calculation ######
print(silicon.code)
silicon.iondynamics = False
silicon.celldynamics = False
silicon.scf(control={'calculation':'\'scf\''},electrons={'conv_thr':'1E-11'},kpoints={'kpoints':[[3,3,3]]})
silicon.prepare(4,'scf')
silicon.run(4,'scf')
print('Total Energy: ',silicon.pw_util.total_energy)
silicon.file='si/scf/scf.out'
silicon.get_QE_status()
###################


### Phonon calculations ####
silicon.ph(phonons={'fildyn':'\'si.dyn\'',
                    'nq1':2,
                    'nq2':2,
                    'nq3':2,
                    'fildvscf':'\'dvscf\''})#,qpoints={'nqs':22})
silicon.prepare(4,type_run='ph')
silicon.run(4,'ph')
silicon.file='si/ph/ph.out'
silicon.ph_util = silicon.PH_utilities()
silicon.ph_util.file = 'si/ph/ph.out'
silicon.get_QE_status()
print('Dielectric tensor:', silicon.ph_util.eps_ph)
print('q-points:',silicon.ph_util.qpoints)
###########



##### NSCF calculation #####
silicon.nscf_file='nscf'
silicon.nscf(control={'calculation':'bands'}, kpoints={'grid':[4,4,4],'kpoints_type':'crystal'},system={'nbnd':20})
silicon.prepare(4,type_run='nscf')
silicon.run_serial=True
silicon.run(4,'nscf')
silicon.file='si/nscf/nscf.out'
silicon.get_QE_status()
##########

### EPW 1 #######
silicon.epw(epwin={'wdata':['guiding_centres = .true.',
                            'dis_num_iter = 500',
                            'num_print_cycles  = 10',
                            'dis_mix_ratio = 1',
                            'use_ws_distance = T'],
                            'dis_win_max':18,
                            'dis_froz_max':2,
                            'proj':['\'Si : sp3\''],
                            'band_plot':'.true.',
                            'filkf':'\'LGX.txt\'',
                            'filqf':'\'LGX.txt\'',
                            'eig_read':'false','calc_nelec_wann':'.false.'},
            name='epw1')

silicon.filkf(path=[[0.5,0.5,0.5],
        [0,0,0],[0.5,0.5,0.5]],length=[51,51],name='LGX.txt')
silicon.prepare(20,type_run='epw1')
silicon.run(20,'epw1')
silicon.file='si/epw/epw1.out'
silicon.get_EPW_status()
#########


#### EPW 2 ####
silicon.epw(epwin={'elph':'.true.',
                   'epbwrite':'.false.',
                   'epbread':'.false.',
                   'epwwrite': '.false.',
                   'epwread':'.true.',
                   'etf_mem': '1',
                   'wannierize':'.false.',
                   'omegamin':0.05,
                   'omegamax':4.0,
                   'omegastep':0.05,
                   'lindabs':'.true.',
                   'eig_read':'.false.',
                   'nkf1':4,
                   'nkf2':4,
                   'nkf3':4,
                   'nqf1':2,
                   'nqf2':2,
                   'nqf3':2,  
                   'mp_mesh_k':'.true.',
                   'efermi_read':'.true.',
                   'fermi_energy':6.5,
                   'lpolar':'.true.',
                   'fsthick': 5.5,
                   'temps':300 ,
                   'degaussw':0.1},
            name='epw2')

silicon.prepare(20,type_run='epw2')
silicon.run(4,type_run='epw2')
silicon.file='si/epw/epw2.out'
silicon.get_EPW_status()
###########


import numpy as np
import os
import sys
sys.path.insert(0,str(os.getcwd())+'/../')
import EPWpy
from EPWpy import EPWpy
from EPWpy.utilities import k_gen


QE='/workspace/Sabya/codes/q-e_fix/bin'
QE='/workspace/Sabya/codes/q-e_fix/bin'


#silicon=EPWpy({'prefix':'\'si\'','structure':'silicon.poscar','pseudo_auto': True,'ecutwfc':40,'ecutrho':160,'verbosity':'\'high\''},
 #       code=QE,env='mpirun')
silicon=EPWpy.EPWpy({'prefix':'\'si\'','structure_mp':"mp-149",'pseudo_auto': True,'ecutwfc':40,'ecutrho':160,'verbosity':'\'high\''},
        code=QE,env='mpirun')


#silicon.ph()

#

silicon.scf(electrons={'conv_thr':'1E-11'},kpoints={'kpoints':[[3,3,3]]})
silicon.prepare(4,type_run='scf')
silicon.run_serial=True
silicon.run(4,'scf')

silicon.file='si/scf/scf.out'

silicon.get_QE_status()
#silicon.filkf(path=[[0.5,0.5,0.5],
 #       [0,0,0],[0.5,0.5,0.5]],length=[51,51],name='LGX.txt')
#
K=[[0.0, 0.0, 0.0], [0.5, 0.0, 0.5], [0.5, 0.25, 0.75]]
kx=[1,0,0]
ky=[0,1,0]
kz=[0,0,1]
leng=[11,11]
K=k_gen.k_path(K,leng,kx,ky,kz)
silicon.ph_qpoints['qpoints']=K

silicon.ph(phonons={'fildyn':'\'si.dyn\'',
                    'nq1':2,
                    'nq2':2,
                    'nq3':2,
                    'fildvscf':'\'dvscf\''},qpoints = {'nqs':22})
silicon.prepare(4,type_run='ph')
silicon.run(4,'ph')
silicon.file='si/ph/ph.out'

silicon.ph_util = silicon.PH_utilities()
silicon.ph_util.file = 'si/ph/ph.out'

print(silicon.ph_util.eps_ph)
print(silicon.ph_util.qpoints)

silicon.get_QE_status()


silicon.nscf_file='nscf'

silicon.nscf(control={'calculation':'bands'}, kpoints={'grid':[4,4,4],'kpoints_type':'crystal'},system={'nbnd':20})
silicon.prepare(4,type_run='nscf')
silicon.run_serial=True
silicon.run(4,'nscf')
silicon.file='si/nscf/nscf.out'
silicon.get_QE_status()



silicon.epw(epwin={'wdata':['\'guiding_centres = .true.\'',
                            '\'dis_num_iter = 500\'',
                            '\'num_print_cycles  = 10\'',
                            '\'dis_mix_ratio = 1\'',
                            '\'use_ws_distance = T\''],
                            'dis_win_max':18,
                            'dis_froz_max':2,
                            'proj':['\'Si : sp3\''],
                            'band_plot':'.true.',
                            'filkf':'\'LGX.txt\'',
                            'filqf':'\'LGX.txt\'',
                            'eig_read':'false',    
                            'nk1':4,
                            'nk2':4,
                            'nk3':4,
                            'nq1':2,
                            'nq2':2,
                            'nq3':2},
            name='epw1')

silicon.filkf(path=[[0.5,0.5,0.5],
        [0,0,0],[0.5,0.5,0.5]],length=[51,51],name='LGX.txt')
silicon.prepare(20,type_run='epw1')
silicon.run(20,'epw1')
silicon.file='si/epw/epw1.out'
silicon.get_EPW_status()

#silicon.env = 'mpirun'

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
                   'degaussw':0.1,
                   'nk1':4,
                   'nk2':4,
                   'nk3':4,
                   'nq1':2,
                   'nq2':2,
                   'nq3':2,
                   'refresh': None},
            name='epw2')

silicon.prepare(20,type_run='epw2')
silicon.run(4,type_run='epw2')

silicon.file='si/epw/epw2.out'

silicon.get_EPW_status()


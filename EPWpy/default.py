####################################default values ###########################################
import numpy as np



default_pw_control={'calculation': '\'scf\'','verbosity':'\'low\'', 
   'restart_mode':'\'from_scratch\'','outdir': '\'./\'',
   'pseudo_dir':'\'./\'','prefix':'\'si\''}

default_pw_system={'ibrav':2,'celldm(1)':10.8,'celldm(2)':None,'celldm(3)':None, 'nat':2,'ntyp': 1,
   'ecutwfc':100,'ecutrho':1200,
                   'occupations':None, 'smearing':None, 'degauss':None}
default_pw_electrons={'conv_thr':'1E-12','diagonalization':'\'david\'' }
default_pw_ions={'ion_dynamics':'\'bfgs\''}
default_pw_cell={'cell_dynamics':'\'bfgs\'','press':0.0}
#.default_PW_cell_parameters={'V1':'0.0 0.0 0.0'
## Shashi ####
default_PW_bands_input={'prefix':'\'si\'',
                  'outdir':default_pw_control['outdir'],
                   'filband': '\'bands.dat\'',
                   'lsym': '.false.'}
###########
iondynamics=False
celldynamics=False
default_pw_atomic_species={'pseudo':['Si.UPF'],'mass':[28.08],'atomic_species':['si']}
atomic_pos=np.zeros((default_pw_system['nat'],3),dtype=float)
atomic_pos[0,:]=0.00
atomic_pos[1,:]=0.25    
kpoints=np.array([[6.0,6.0,6.0]])
shift=np.array([[0.0,0.0,0.0]])
atoms=np.array(['si','si'])

default_pw_atomic_positions={'num':default_pw_system['nat'],
   'atomic_pos':atomic_pos,'atoms':atoms,'atomic_position_type':'alat'} 

default_pw_kpoints={'kpoints_type':'automatic','shift':shift,'kpoints':kpoints}

default_pw_cell_parameters={'cell_type': 'alat', 'vec':np.array([['0.000 0.000 0.000'],
    ['0.000 0.000 0.00'],['0.000 0.000 0.000']])}

default_pw_system['nat']=len(default_pw_atomic_positions['atomic_pos'][:,0])
default_pw_system['ntyp']=len(default_pw_atomic_species['atomic_species'])
default_ph_input={'prefix':default_pw_control['prefix'],'fildyn': str(default_pw_control['prefix'])+'.dyn\'',
                'ldisp': '.true.','fildvscf':'dvscf','nq1':2,'nq2':2,'nq3':2,'tr2_ph':'1.0d-14'}

nk1=default_ph_input['nq1']
nk2=default_ph_input['nq2']
nk3=default_ph_input['nq3']
nq1=default_ph_input['nq3']
nq2=default_ph_input['nq3']
nq3=default_ph_input['nq3']

default_epw_input={'prefix':default_pw_control['prefix'],'mass':default_pw_atomic_species['mass'],
        'outdir':default_pw_control['outdir'],'elph':'.true.','epbwrite':'.true.','epbread':'.false.',
        'epwwrite':'.true.','epwread':'.false.','etf_mem':1,'nbndsub':8,'asr_typ':'crystal',
        'use_ws':'.true.','wannierize':'.true.','num_iter':5000,'iprint': 2,'dis_win_max':18,'dis_froz_max':10,
        'fsthick':1.2, 'temps':1,'degaussw':0.005,'dvscf_dir':'\'./save\'','band_plot':'.false.','nk1': nk1,
        'nk2':nk2,'nk3':nk3,'nq1':nq1,'nq2':nq2,'nq3':nq3}

## Bruno ##
default_q2r_input={'fildyn': '\'si.dyn\'','flfrc': '\'si.fc\'','zasr':'\'crystal\''}

default_zg_input={'flfrc':'\'si.fc\'','asr':default_q2r_input['zasr'],'amass(1)':28.08,'atm_zg(1)':'\'Si\'',
    'flscf':'\'scf.in\'','T':0.00,'dim1':3,'dim2':3,'dim3':3,'compute_error':'.true.','synch':'.true.','error_thresh':0.02,
    'niters':30000,'incl_qA':'.false'}

default_eps_inputpp={'prefix':default_pw_control['prefix'],'outdir':default_pw_control['outdir'],'calculation':'\'eps\''}
default_eps_energy_grid={'smeartype':'\'gauss\'','intersmear':'0.03','wmin':'0.2','wmax':'4.5','nw':'600','shift':'0.0'}
###########

default_wannier={'num_iter':100}
default_pw2wann={'outdir':'\'./\'','write_amn':'.true.','write_mmn':'.true.','write_unk':'.true.'}

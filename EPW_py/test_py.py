import numpy as np
from EPW_py import *



QE='$WORK/q-e/bin'
silicon=EPW_py({'pseudo_dir':'\'/home1/05193/sabyadk/jupyter_nb_mod/pseudos\'',
		'nat':2,'calculation':'scf','atomic_species':['Si'],
		'pseudo':['Si.upf'],'mass':[28],'atoms':['Si','Ge'],'ntyp':2},
		code=QE,env='ibrun')

#silicon.ph()

silicon.scf(electrons={'conv_thr':'1E-11'},kpoints={'kpoints':[[3,3,3]]})
Pb=EPW_py({'nat':1,'calculation':'scf','atomic_species':['pb'],'pseudo':['pb_s.UPF'],'mass':[207.2],'atoms':['pb'],'ntyp':1,'ibrav':2,'celldm(1)':9.27,'ecutwfc':30.0,
        'occupations':'smearing','smearing':'mp','degauss':0.025,'atomic_pos':np.array([[0.0,0.0,0.0]])},system='pb')



#silicon.scf(electrons={'conv_thr':'1E-11'},kpoints={'kpoints':[[3,3,3]]})
#silicon.prepare_scf()
#silicon.run(4)

Pb.scf(electrons={'conv_thr':'1E-11'},kpoints={'kpoints':[[3,3,3]]})
Ge.prep_scf()
silicon.ph()

#silicon.run(4,type_run='ph')

silicon.write_q2r(q2r={'fildyn':'si.dyn','flfrc':'si.fc','zasr':'simple'},name='q2r')

silicon.nscf(kpoints={'grid':[6,6,6],'type': 'crystal'})
silicon.run(4,type_run='nscf')


silicon.epw(epwin={'wdata':['\'bands_plot = .true.\'','\'begin kpoint_path\'','L 0.50 0.00 0.00 G 0.0','G 0.00 0.00 0.00 X 0.5',
    'end kpoint_path','bands_plot_format = gn','guiding_centres = .true.','dis_num_iter      = 50',
    'num_print_cycles  = 10','dis_mix_ratio     = 1','use_ws_distance = T']},name='epw1')
silicon.run(4,type_run='epw1')


silicon.epw(epwin={'wannierize': '.false.','indabs':'.true.','nkf1':6,'nkf2':6,'nkf3':6},name='epw2',)

silicon.run(4,type_run='epw2')




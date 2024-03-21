import numpy as np
#import scipy
import argparse
from set_files import *
from default import *
from write_files import *
from lattice import *
import os
from utilities.k_gen import *

class py_Abinit(set_dir, write_files):#(py_prepare,py_run,py_analysis):
    """This code builds input files for quantum espresso and EPW. The default values are provided. """
    def __init__(self,type_input,system='si',code='.',env='mpirun'):
        self.system=system
        self.code=code
        self.home=os.getcwd()
        self.env=env
        os.system('mkdir '+self.system)


	###### Material default inputs ########################################
        self.default_values()
        self.set_values(type_input)
	##############################################################################




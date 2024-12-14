# W.I.P
import numpy as np
import argparse
import os
from EPWpy.set_files import *
from EPWpy.default.default import *
from EPWpy.Abinit.write_files import *
from EPWpy.structure.lattice import *
from EPWpy.utilities.k_gen import *

class py_Abinit(set_dir, write_files):#(py_prepare,py_run,py_analysis):
    """
    This code builds an interface to abinit 
    """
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
    def abi(self, input_abi = {}):
        """
        This is the main inout class for Abinit input which writes the input file

        The input_abi is a dictionary that can take all Abinit keywords

        Since in Abinit, input position is important, care must be taken while feeding this 
        input_abi dictionary 
        """
        self.set_work()
        self.set_abi(input_abi)
        self.write_abi('abi')
        self.set_home()

    
def QE2Abi(QE_class):
    pass

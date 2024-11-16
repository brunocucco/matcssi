import numpy as np
import os

class set_dir:
    "class to set the directories"
    def __init__(self,data):
        self.data=data

    def set_home(self):
        os.chdir(self.home)

    def set_work(self):
        os.chdir(self.home+'/'+self.system)

    def makedir(self,filein):
        try:
            os.mkdir(filein)
        except OSError:
            pass 
    def changedir(self,directory):
        os.chdir(directory)

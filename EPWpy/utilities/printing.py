import numpy as np
import time
from alive_progress import alive_bar

def decorated_init_print(func):
    def inner(*args, **kwargs):

        if ('name' in kwargs.keys()):
            print('inside', kwargs[name])

        func(*args,**kwargs)
    return inner

def decorated_status(func):
    def inner(*args, **kwargs):

        for i in range(30): print('--',end=" ") 
        print()
        func(*args,**kwargs)
        print()
        for i in range(30): print('--',end=" ")
        print() 
    return inner

def decorated_progress(func):
    def inner(*args, **kwargs):
        if ('name' in kwargs.keys()):
            definition = kwargs['name']        
        else:
            definition = 'scf'
 
        for i in range(11): print('--',end=" ") 
        print(f' Calculation: {definition} ',end=" ") 
        for i in range(11): print('--',end=" ") 
        print() 
        with alive_bar(2, title = f'Running {definition}', force_tty=True, monitor = False) as bar:  # your expected total
            bar()
            time.sleep(0.005)
            func(*args,**kwargs)    
            bar()                 # call `bar()` at the end
        print()
        for i in range(30): print('--',end=" ") 
        print() 
    return inner

def decorated_structure(func):
    def inner(*args, **kwargs):
        if ('name' in kwargs.keys()):
            definition = kwargs['name']        
        else:
            definition = 'random'
 
        for i in range(12): print('--',end=" ") 
        print('Structure Info',end=" ")
        for i in range(13): print('--',end=" ") 
        print() 
        func(*args,**kwargs)    
        for i in range(30): print('--',end=" ") 
        print()
    return inner

def decorated_warning(func):
    def inner(*args, **kwargs):
        try:
            warn = args[0].__dict__['epw_refresh']
            if (warn !=None):
                for i in range(12): print('--',end=" ") 
                print('Warning',end=" ")
                for i in range(13): print('--',end=" ")             
                print()
                print('Refreshing EPW input (remove refresh from epw_save.json if not needed)')
                for i in range(30): print('--',end=" ") 
                print()
 
        except KeyError:
            pass
        func(*args,**kwargs)    
    return inner


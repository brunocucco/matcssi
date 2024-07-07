import numpy as np
import matplotlib.pyplot as plt



def set_plot(func,font=16):

    def inner(*args,**kwargs):

        if('fontsize' not in kwargs.keys()):
            fontsize=font
        else:
            fontsize=kwargs['font']

        if('ylabel' not in kwargs.keys()):
            plt.ylabel('$|g|^2$ [meV]',fontsize=font)        
        else:
            plt.ylabel(kwargs['ylabel'],fontsize=font)

        if('xticks' not in kwargs.keys()): 
            plt.xticks(fontsize=font)
        else:
            if('leng' not in kwargs.keys()):
                leng=np.linspace(0,1,len(kwargs['xticks']))
            else:
                leng=kwargs['leng']
            kwargs['leng']=leng
            plt.xticks(leng,kwargs['xticks'],fontsize=font)

        if('x' not in kwargs.keys()):            
            kwargs['x']=None
        else:
            kwargs['x']=x

        func(*args,**kwargs)

    return inner


@set_plot
def plot_gkk(ibnd,jbnd,g,**kwargs):
    
    x=kwargs['x']
    if(x == None):

        x=np.linspace(0,1,len(g[ibnd,jbnd,0,:]))

    leng=np.array(np.array(kwargs['leng'])*len(x)).astype(int)
 
    for data in (g[ibnd,jbnd,:,:]):  
        for j in range(len(leng)-1):
            plt.plot(x[leng[j]:leng[j+1]+1],data[leng[j]:leng[j+1]+1],color='black')

if __name__=="__main__":
    
    
    plot_gkk('epw.out')
 

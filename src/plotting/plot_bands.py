import numpy as np
import matplotlib.pyplot as plt


def set_plot_bands(func,font=16):

    def inner(*args,**kwargs):
        
        font = 16
        if('fontsize' not in kwargs.keys()):
            fontsize=font
        else:
            fontsize=kwargs['font']

        if('xlabel' not in kwargs.keys()):
            plt.xlabel('Wavevector', fontsize = font)        
        else:
            plt.xlabel(kwargs['xlabel'], fontsize = font) 

        if('ylabel' not in kwargs.keys()):
            plt.ylabel('$E$ [eV]',fontsize=font)        
        else:
            plt.ylabel(kwargs['ylabel'], fontsize = font)

        if('xticks' not in kwargs.keys()): 
            plt.xticks(fontsize = font)
        else:
            if('leng' not in kwargs.keys()):
                leng=np.linspace(0,1,len(kwargs['xticks']))
            else:
                leng=kwargs['leng']
            kwargs['leng']=leng
            plt.xticks(leng,kwargs['xticks'],fontsize=font)

        if('x' not in kwargs.keys()):            
            kwargs['x']=None

        func(*args,**kwargs)

    plt.show()
    plt.close()    
    return inner


def plot_band_eig(fname):
    Band=[]
    t=0
    Band_tmp=[]
    with open(fname,'r') as f:
        AA=[]
        KK=[]
        for line in f:
            if(len(line.split())>1):    

                if((len(line.split())>3) & (line.split()[0] !='k') & (line.split()[0] !='&plot')):
                    for i in range(len(line.split())):
                        try: 
                            AA.append(float(line.split()[i]))
                        except ValueError:
                            continue

                elif(((len(line.split())==3) | (line.split()[0]=='k')) & (len(AA)>0)):
                    Band.append(AA)    
                    AA=[]
                    KK=[]
            
    Band=np.array(Band)
    return(Band)



def plot_band_scf(fname):
    Band=[]
    t=0
    Band_tmp=[]
    dec=1000
    with open(fname,'r') as f:
        AA=[]
        KK=[]
        for line in f:
            L=line.split()
            if(len(L)>2):

                if((L[0]=='Writing')&(L[2]=='to')):
                    dec=1000
            if((len(line.split())>1) & (dec==0)):    

                if(line.split()[0] !='k'):

                    for i in range(len(line.split())):
                        try: 
                            AA.append(float(line.split()[i]))
                        except ValueError:
                            continue

                elif((line.split()[0]=='k') & (len(AA)>0)):
                    Band.append(AA)    
                    AA=[]
                    KK=[]
            L=line.split()
            if(len(L)>2):
                if((L[0]=='End')&(L[2]=='band')):
                    dec=0
    if(len(AA)>0):
        Band.append(AA)
    Band=np.array(Band)
    #print(np.shape(Band))
    return(Band)

@set_plot_bands
def plot_band_prod(*args,**kwargs):
    
    Band=args[0]
    ef0=kwargs['ef0']
    x=kwargs['x']

    t=0
    val=-100000
    val_k=0
    con=100000
    con_k=0
    con_b=0
    con_b2=0
    con_k2=0
    val_b=0
    low=0#44
    high=8
    if(x == None):
        x=np.linspace(0,1,len(Band[:,0]))
    
    for i in range(len(Band[0,:])):
      
        for j in range(len(Band[:,i])):
            if((Band[j,i]-ef0>=val) and (Band[j,i]<ef0)):
               val=Band[j,i]-ef0
               val_k=x[j]
               val_b=i
               con_b2=j 
            if((Band[j,i]-ef0<=con) and (Band[j,i]>ef0)):
               con=Band[j,i]-ef0
               con_k=x[j]
               con_b=i
    for i in range(len(Band[0,:])):
        if(i>val_b):

            plt.plot(x,Band[:,i]-ef0,color='r')
        else:    

            plt.plot(x,Band[:,i]-ef0,color='b')

    plt.scatter(con_k,con,color='r',s=100.0)
    plt.scatter(val_k,val,color='black',s=100.0)
    
    plt.arrow(val_k,val,(con_k-val_k),(con-val),width=0.01,length_includes_head=True,head_width=0.1)

@set_plot_bands
def plot_band_freq(*args,**kwargs):
    Band=args[0]#['Band']
    x=kwargs['x']

    if(x == None):
        x=np.linspace(0,1,len(Band[:,0]))
      
    for i in range(len(Band[0,:])):
  
            plt.plot(x,Band[:,i],color='black')
    
def read_exp(file):
    EXP=[]
    with open (file,'r') as f:
        for line in f:
            EXP_temp=[]
            for i in range(len(line.split())-2):
                try:
                    EXP_temp.append(float(line.split()[i]))
                except ValueError:
                    EXP_temp.append(1e-3)
                    print('nothing')
            if(len(EXP_temp)>0):             
               EXP.append(EXP_temp)
    f.close()

    EXP=np.array(EXP)
    Exp_energy=(2*c*hbar*(math.pi/(EXP[:,0]*1*10**-7)))
    Exp_alpha=EXP[:,1]
    return(Exp_energy,Exp_alpha)

def open_sup(file):
    A=[]
    with open(file,'r') as f:
        next(f)
        for line in f:
            A.append(np.array(line.split()).astype(float))
    return(np.array(A))


import numpy as np
import matplotlib.pyplot as plt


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
              #  print((line.split()))
                    for i in range(len(line.split())):
                        try: 
                            AA.append(float(line.split()[i]))
                        except ValueError:
                            continue
                #KK.append(float(line.split()[0]))i
          #  print(AA)

                elif(((len(line.split())==3) | (line.split()[0]=='k')) & (len(AA)>0)):
                    Band.append(AA)    
                    AA=[]
                    KK=[]
            
    Band=np.array(Band)
    print(np.shape(Band))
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
    print(np.shape(Band))
    return(Band)

def plot_band_prod(Band,ef0,xticks=[],font=16):    
    leng=np.linspace(0,1.0,len(xticks))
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

    print(con_b,val_b)
    print('bandgap',con-val)
    print('bandgap direct:',Band[con_b2,con_b]-ef0-val)
    plt.scatter(con_k,con,color='r',s=100.0)
    plt.scatter(val_k,val,color='black',s=100.0)
    
    plt.arrow(val_k,val,(con_k-val_k),(con-val),width=0.01,length_includes_head=True,head_width=0.1)
    plt.xticks(leng,xticks,fontsize=font)

    plt.ylabel('$E$ [eV]',fontsize=font)
    plt.yticks(fontsize=20)
    plt.show()
    plt.close()    


def plot_band_freq(Band,xticks=[],font=16):
    
    leng=np.linspace(0,1.0,len(xticks))
    x=np.linspace(0,1,len(Band[:,0]))
      
    for i in range(len(Band[0,:])):
  
       # if(i>low):
            plt.plot(x,Band[:,i],color='black')

    plt.xticks(leng,xticks,fontsize=font)

    plt.ylabel('$\hbar\omega$ [meV]',fontsize=font)
    plt.yticks(fontsize=20)
    plt.show()
    plt.close()        
    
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


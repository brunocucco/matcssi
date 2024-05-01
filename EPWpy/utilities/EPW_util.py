""" For epw related utilities """
import numpy as np


def read_gkk(filn, nbnd, nq, nk, nmode):
    """ Read the g matrix """
    G=np.zeros((nbnd,nbnd,nmode,nk,nq),dtype=float)
    t=0
    iq=0
    with open(filn,'r') as f:
        k=0
        q=0
        flag = 0
        read=0
        for line in f:
            if ('ik ' in line): 
                k +=1
                if (k == nk+1):
                    k = 1
            if ('iq ' in line):
                q +=1
                if (q == nq+1):
                    q = 1
            if (('-----' in line) & (k > 0)):
                flag = 1 

            if (('-----' in line) & (flag >= 2)):
                read = 0
                flag = 0

            if ((flag >= 2) & (len(line.split())>0)):
                #print(line.split())
                try:
                    ibnd=int(line.split()[0])-1
                    jbnd=int(line.split()[1])-1
                    imode=int(line.split()[2])-1

                    G[ibnd,jbnd,imode,k-1,q-1] = float(line.split()[-1])
                    flag +=1
                except ValueError:
                    flag = 0
            if (flag >= 1):
                flag +=1
 
    f.close()
    return(G)


def read_ibndmin(file):
    """ Reads the minimum bands used"""
    with open(file, 'r') as f:
        for line in f:
            if('ibndmin' in line):
                ibndmin = int(line.split()[2])
    f.close()
    return(ibndmin)
 
def read_ibndmax(file):
    """ Reads the maximum number of bands """
    with open(file, 'r') as f:
        for line in f:
            if('ibndmax' in line):
               ibndmax = int(line.split()[2])
    f.close()
    return(ibndmax)



 
def read_grr(filn, nbnd, nq, nmode):

    pass



if __name__=="__main__":
    from plot_g import *
    import matplotlib.pyplot as plt

    G=read_gkk('epw.out',8,199,1,9)
    print(G)
    plot_gkk(4,4,G[:,:,:,0,:])
    plt.show()
    

 #   print(np.shape(G))
 #   print(G) 

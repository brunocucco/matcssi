""" For epw related utilities """
import numpy as np


def get_connections(x,y,z):

    connections = list()

    for i in range(len(x)):
        for j in range(len(x)):

            dist = np.sqrt((x[i]-x[j])**2+(y[i]-y[j])**2+(z[i]-z[j])**2)
            if(dist < 2.5):
                connections.append((i,j))
    return(connections)

def read_dtau(filein):
    """
    reads the dtau
    """
    t = 0
    data=[]
    x=[]
    y=[]
    z=[]
    u=[]
    v=[]
    w=[]
    ilength = np.zeros((3,1),dtype=int)
    nline = 1000
    mat = []
    with open(filein, 'r') as f:
        for line in f:
            if (t == 10):
                nline = int(line.split()[0])
                print(nline)
            if((t>10) & (t<=10+nline)):
                mat.append(int(line.split()[0]))
                x.append(float(line.split()[1]))
                y.append(float(line.split()[2]))
                z.append(float(line.split()[3]))
                u.append(float(line.split()[4]))
                v.append(float(line.split()[5]))
                w.append(float(line.split()[6]))

            t +=1
    x = np.array(x)
    y = np.array(y)
    z = np.array(z)
    u = np.array(u)
    v = np.array(v)
    w = np.array(w)
    mat = np.array(mat)
    connections = np.array(get_connections(x,y,z))
#   
    return(x,y,z,u,v,w,connections,mat)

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

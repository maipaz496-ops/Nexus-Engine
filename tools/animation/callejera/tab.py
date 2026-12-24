from gait import *
for n,c in(('walk',W_),('run',R_),('sprint',S_)):
    for s in('Left','Right'):
        J=c.J[s][:-1];
        if s=='Right':J=np.roll(J,-(len(J)//2),0)
        k=np.linspace(0,len(J)-1,25).astype(int);print(n,s)
        for i,l in enumerate(('thigh','knee','ankle')):print('%6s'%l,' '.join('%4.0f'%x for x in J[k,i]))

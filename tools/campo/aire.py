import sys; exec(open('escena.py').read()); exec(open('cosas.py').read()); q=float(sys.argv[1]) if len(sys.argv)>1 else 1
terrain(1000,9000,-3500,3000,5.); country(); highways(traffic=260)
for c in cross(): ramps(c)
city(.45); A=lambda x,y:at(x,y)
for a in((4550,4950,-820,-480),(4000,4420,250,640),(5200,5620,-960,-620),(4650,4980,380,640)): field(*a,gapy=6.,h_=A)
[turbine(x,y,at(x,y)[0],a=x*.7,yaw=.4) for x,y in((3900,900),(4150,1040),(4420,1200),(4680,1300),(4950,1400),(5250,1480),(4250,1330),(4560,1480))]
pylon((3450,-480),(5900,-760),14); KEEP+= [(3600,-1200,0,0)]
for k in range(3): o=blob(f'b{k}',('mata','mata2','mata')[k],2,.55,.75,k+2,.1); scatter(o,26000,(3200,6200,-1700,1900),.9,0,((2,5.5),(1.5,4),(3,8))[k],9,3+k,lambda x,y:.08+.92*np.clip(vn(x/160,y/160,77)*2.4-.8,0,1))
light(10,205); P=(5850,-1700,400); shoot(P,(3500,60,10),'aire',34,-.05,22 if q>=1 else 12,(1280,720) if q>=1 else (720,405))

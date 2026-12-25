s=open('nuevas.py').read(); a,b=s.split("if w_=='planta':",1); a=a.replace("exec(open('grandes.py').read());","exec(open('grandes.py').read()); exec(open('mas.py').read());"); exec(a)
if w_=='energia':
    c=(5480,-560); flat(c[0],c[1],150); A=near(c,430,2.); highways(('A1','anillo'),260); z=float(nh(*c)); yaw=.12
    KEEP.append((c[0]-10,c[1]+0,115,60)); substation(c[0]-42,c[1]-22,z+.75,0,6); tanks(c[0]+58,c[1]-8,z+.75,0); [dish(c[0]+x,c[1]+y,float(nh(c[0]+x,c[1]+y)),R,a,e) for x,y,R,a,e in((-88,92,30,2.0,42),(6,112,30,2.0,42),(96,128,30,2.0,42),(180,142,30,2.0,42))]
    print(field(c[0]-95,c[0]+150,c[1]-118,c[1]-52,miss=.01)); KEEP+= [(c[0]+40,c[1]+115,180,40)]; pylon((c[0]-60,c[1]-2),(c[0]-420,c[1]+380),4)
    bushes(A,11000); light(8,205,.17,4.); shoot((c[0]-44,c[1]-138,z+27),(c[0]+14,c[1]+30,z+12),'energia',23,.05,SP,SZ)
elif w_=='basurero':
    c=(5550,-1950) if 0 else (6250,-1230); flat(*c,80); A=near(c,330); highways(('A1','anillo'),260); KEEP.append((c[0]+5,c[1]+5,75,50)); dump(*c,nh); bushes(A,8000); light(4,200,.10,1.7); z=float(nh(*c)); shoot((c[0]-4,c[1]-55,z+10),(c[0]+1,c[1]+12,z+11),'basurero',22,.7,SP,SZ,haze=(3500,(.62,.42,.28)),hs_=.16)

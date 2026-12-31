import os,sys,json,importlib,time,lib
s,k,sc,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
t=time.time();p=importlib.import_module('s_'+s).build(k)
ROT={'haus':dict(tag=(205,.57,0),abend=(300,.56,.5),nacht=(0,.42,1.5)),'stadt':dict(tag=(205,.54,0),abend=(300,.54,.5),nacht=(0,.40,1.3)),'bungalow':dict(tag=(210,.57,0),abend=(300,.58,.5),nacht=(0,.42,1.4))}[s][k]
lib.world(k,ROT[0],ROT[1]);json.dump(p,open(f'{s}.json','w'));t1=time.time();lib.render(os.path.abspath(f'{s}-{k}.png'),sc,spp,exp=ROT[2]);print('ZEIT',round(t1-t),round(time.time()-t1),p)

import json,sys
g=json.load(open('/home/user/emus/sets/ground.json')); Z=g['z']
def gz(x,y):
    fx=(x-g['x0'])/g['d']; fy=(y-g['y0'])/g['d']; i=int(fx); j=int(fy); a=fx-i; b=fy-j
    z=lambda ii,jj: Z[jj*g['nx']+ii] if not isinstance(Z[0],list) else Z[jj][ii]
    return (z(i,j)*(1-a)+z(i+1,j)*a)*(1-b)+(z(i,j+1)*(1-a)+z(i+1,j+1)*a)*b
for s in sys.argv[1:]:
    x,y=map(float,s.split(',')); print(s, round(gz(x,y),2))

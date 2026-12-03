"""Plans de l'abat-jour Biloba. Python 3, numpy, scipy, shapely >=2, ezdxf.
Usage : python ginkgo.py dossier_de_sortie [largeur_encoche_mm]
La largeur d'encoche est celle du tracé non compensé, dans les deux orientations.
"""
import math, sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from shapely import affinity
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
import ezdxf

T=4.0
Z=np.array([0,17,34,51,68,85,102,119,135,151,167,183],float)
WIDTH=[80,90,106,127,162,211,278,365,380,360,315,245]
ANGLES=np.radians(90-np.arange(8)*45)
DIR=np.column_stack([np.cos(ANGLES),np.sin(ANGLES)])
def smooth_leaf():
    p=np.array([0.,124.]); pts=[p.copy()]
    curves=[((7,124),(15,88),(53,65)),((88,42),(134,32),(178,29)),
      ((189,29),(194,22),(189,10)),((186,2),(190,-8),(181,-16)),
      ((169,-24),(175,-36),(162,-42)),((149,-48),(153,-59),(138,-64)),
      ((123,-67),(131,-81),(109,-82)),((92,-82),(94,-96),(77,-96)),
      ((59,-95),(60,-106),(42,-109)),((19,-116),(14,-105),(8,-87)),
      ((5,-78),(3,-68),(0,-68))]
    for b,c,d in curves:
        a=p
        for t in np.linspace(0,1,16)[1:]:
            p=(1-t)**3*a+3*(1-t)**2*t*np.array(b)+3*(1-t)*t*t*np.array(c)+t**3*np.array(d)
            pts.append(p)
    g=Polygon(pts+[(-x,y) for x,y in reversed(pts[1:-1])])
    return affinity.scale(g,xfact=380/g.bounds[2]/2,yfact=1,origin=(0,0))
def boundary(g,u):
    seg=g.intersection(LineString([(0,0),tuple(u*500)]))
    return max(np.dot(v,u) for v in seg.coords)
def polar_box(r,w,angle):
    return affinity.rotate(box(r,-w/2,300,w/2),angle,origin=(0,0),use_radians=True)
def shapes(slot):
    leaf=affinity.translate(smooth_leaf(),yoff=6.5)
    theta=np.linspace(0,2*np.pi,480,endpoint=False)
    directions=np.column_stack([np.cos(theta),np.sin(theta)])
    radii=np.array([boundary(leaf,u) for u in directions])
    rings=[]; ribs=[]; ringmarks=[]; ribmarks=[]; seats=[]
    for i,(z,w) in enumerate(zip(Z,WIDTH)):
        blend=min(1.,i/6)
        radial=(1-blend)*w/2 + blend*w/380*radii
        # The reference width along x is slightly less than the overall leaf width.
        # Preserve a service passage below the socket. Blend only the tightest
        # concavity into a circular envelope around the suspension axis.
        clearance=np.interp(z,[0,34,85,183],[21,23,36,36])
        radius=clearance+13
        lower=radius
        if i: radial=(radial+lower+np.sqrt((radial-lower)**2+1))/2
        g=Polygon(directions*radial[:,None]).simplify(.05)
        inner=g.buffer(-11.5,quad_segs=12,join_style='round') if i else Point(0,0).buffer(21,quad_segs=64)
        band=g.difference(inner)
        rr=np.array([boundary(g,d) for d in DIR])
        # Each seat splits the band's actual radial thickness in two.
        ends=(rr+np.array([boundary(inner,d) for d in DIR]))/2 if i else rr-7
        seats.append((rr,ends))
        for a,end in zip(ANGLES,ends):
            band=band.difference(polar_box(end,slot,a))
        assert band.geom_type=='Polygon' and band.is_valid
        rings.append(band)
        ringmarks.append(marks(band,i+1))
    for j in range(8):
        r=np.array([pair[0][j] for pair in seats])
        ends=np.array([pair[1][j] for pair in seats])
        zz=np.arange(0,Z[-1]+1)
        outer=PchipInterpolator(Z,r+4)(zz)
        # Keep a continuous outer spine even where radius grows sharply.
        dr=np.gradient(outer)
        outer+=np.maximum(0, np.abs(dr)*2-1)+np.maximum(0,-dr)*4.5
        inner=np.maximum(27,outer-16*np.sqrt(1+dr*dr))
        service=np.interp(zz,[0,34,85,183],[22,23,36,36])
        edge=service+.3
        inner=np.maximum(inner,edge)
        inner=np.maximum(inner,np.interp(zz,[0,8,17],[28,28,0]))
        # A rounded, pendant lobe extends below the last joint.
        a=outer[-1]; b=inner[-1]; h=Z[-1]; toe=max(32,b-20)
        lip=26+7*(j%2)
        tip=max(edge[-1]+1,b-5)
        def bezier(p0,p1,p2,p3):
            t=np.linspace(0,1,25)[1:,None]
            return (1-t)**3*np.array(p0)+3*t*(1-t)**2*np.array(p1)+3*t*t*(1-t)*np.array(p2)+t**3*np.array(p3)
        foot=list(bezier((a,h),(a-5,h+12),(tip+12,h+lip),(tip,h+lip)))
        foot+=list(bezier((tip,h+lip),(max(edge[-1],tip-9),h+lip),(max(edge[-1],b-3),h+12),(b,h)))
        # The upper extension is part of the same rib. The open centre
        # follows the cord and widens around the socket at the first ring.
        heights=[-64,-48,-32,-20,-10,-4,0,17]
        upper_z=np.arange(-64,0.)
        outside=PchipInterpolator(heights,[10.5,12,17.7,26,34,40,outer[0],outer[17]])(upper_z)
        inside=PchipInterpolator(heights,[6,7.3,11.8,19.5,26,28,inner[0],inner[17]])(upper_z)
        outline=list(zip(outside,upper_z))+list(zip(outer,zz))+foot+list(zip(inner[-2::-1],zz[-2::-1]))+list(zip(inside[::-1],upper_z[::-1]))
        rib=Polygon(outline)
        assert rib.is_valid
        for z,end in zip(Z,ends):
            rib=rib.difference(box(-200,z-(slot-T)/2,end+.25,z+(T+slot)/2))
        assert rib.geom_type=='Polygon' and rib.is_valid
        ribs.append(rib)
        ribmarks.append(marks(rib,j+1))
    return rings,ribs,ringmarks,ribmarks

SEG=[((0,2),(1,2)),((1,2),(1,1)),((1,1),(1,0)),((0,0),(1,0)),((0,1),(0,0)),((0,2),(0,1)),((0,1),(1,1))]
def marks(poly,n):
    s=1.5; string=str(n); w=(len(string)*1.55-.55)*s
    # Prefer the rear of a ring, and the wide part of each rib.
    start=poly.representative_point()
    for x in np.arange(poly.bounds[0]+2,poly.bounds[2]-w,3):
        for y in np.arange(poly.bounds[1]+2,poly.bounds[3]-3,4):
            if poly.contains(box(x-.8,y-.8,x+w+.8,y+3.8)):
                return [((x+s*(a+1.55*i),y+s*b),(x+s*(c+1.55*i),y+s*d))
                        for i,ch in enumerate(string) for k in ['012345','12','01643','01236','5126','05623','054326','012','0123456','012356'][int(ch)] for (a,b),(c,d) in [SEG[int(k)]]]
    raise ValueError('Pas de place pour le repère')
def write_sheet(path,parts):
    doc=ezdxf.new('R2010'); doc.units=4
    for name,color in [('COUPE',1),('REPERE',5)]: doc.layers.add(name,color=color)
    ms=doc.modelspace()
    for name,p,msk in parts:
        for loop in [*p.interiors,p.exterior]:
            ms.add_lwpolyline(list(loop.coords)[:-1],close=True,dxfattribs={'layer':'COUPE'})
        for a,b in msk: ms.add_line(a,b,dxfattribs={'layer':'REPERE'})
    doc.saveas(path)
def pack(parts):
    sheets=[]
    for name,p,m in sorted(parts,key=lambda e:-e[1].envelope.area):
        placed=False
        for sh in sheets+[[]]:
            for rot in [0,90,180,270]:
                q=affinity.rotate(p,rot,origin=(0,0))
                x0,y0,x1,y1=q.bounds
                q=affinity.translate(q,-x0,-y0)
                # Search a coarse grid. Test actual material, including nesting holes.
                for y in np.arange(6,395-(y1-y0),9):
                    for x in np.arange(6,595-(x1-x0),11):
                        g=affinity.translate(q,x,y)
                        if all(g.distance(other)>3.5 for _,other,_ in sh):
                            lines=[list(affinity.translate(affinity.rotate(LineString(ab),rot,origin=(0,0)),x-x0,y-y0).coords) for ab in m]
                            if not sh: sheets.append(sh)
                            sh.append((name,g,lines)); placed=True; break
                    if placed: break
                if placed: break
            if placed: break
        if not placed: raise ValueError(name)
    return sheets
def coupon():
    pieces=[]; widths=[3.65,3.75,3.85,3.95,4.05,4.15,4.25]
    comb=box(0,0,98,24)
    for i,w in enumerate(widths):
        x=10+i*13
        comb=comb.difference(box(x-w/2,11,x+w/2,26))
    pieces.append(('Peigne',comb,[])); pieces.append(('Languette',box(0,30,30,45),[]))
    return pieces
if __name__=='__main__':
    dest=Path(sys.argv[1] if len(sys.argv)>1 else 'DXF'); dest.mkdir(exist_ok=True,parents=True)
    sl=float(sys.argv[2]) if len(sys.argv)>2 else 3.95
    rings,ribs,rm,nm=shapes(sl)
    pieces=[(f'A{i+1:02}',p,m) for i,(p,m) in enumerate(zip(rings,rm))]+[(f'N{i+1}',p,m) for i,(p,m) in enumerate(zip(ribs,nm))]
    write_sheet(dest/'00_essai.dxf',coupon())
    for i,sh in enumerate(pack(pieces),1):
        write_sheet(dest/f'{i:02}_planche.dxf',sh)
        print(i,', '.join(k for k,_,_ in sh),flush=True)

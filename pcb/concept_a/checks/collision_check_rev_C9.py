"""Collision check rev. C9 (round-10 reviewer C). Based on checks/collision_check_rev_C8.py (re-run first against
fresh STLs from cad/pod/grindzero_v23.scad: output identical to collision_check_rev_C8.out).
Usage: python collision_check_rev_C9.py <stl dir> [narrowing 0.15|0.2] [tangent|corner]
C9 deltas (REPORT rev. C9 section 5):
 - Tongue: 45 deg chamfers instead of R1.6 fillets. "tangent" = largest chamfer that clears the slot outline
   (line tangent to the R1.6 slot arc, y+z = 21.1+3.78-1.6*sqrt2 at the -y corner, mirrored at +y);
   "corner" = corner-to-corner 1.6 mm chamfer (19.5|3.78)-(21.1|2.18).
 - Notch backing rib inside the lid wall, x 94.3-95.3 (modelled 94.3-95.33 so it fuses with the wall face 95.325),
   y 14.5-20, z 4.9-12.1.
 - Load-cell pads x >= 56.4; BAT and NTC pads end y <= 46.0; LED land x 93.6-94.7.
 - Added: per-layer (XY, print orientation of the base) thin-strip check of the tongue chamfers; chamfer vs cap;
   lid wall thickness at the notch; pad zones vs the allowed tab zones.
--- original C8 header ---
Usage: python collision_check_rev_C8.py <dir with STLs exported from cad/pod/grindzero_v23.scad>
STLs: openscad --backend=manifold -o <dir>/<part>.stl -D 'part="<part>"' cad/pod/grindzero_v23.scad
      for part in base lid_inplace clamp_inplace frames_inplace d_touch d_oled usb_cover_inplace
Changes vs C7 model (REPORT rev. C8 section 5):
 - Right ring: restored full height (z 4.6) for y 6.93-19.9 (C7: 20.2); under the tab y 19.9-36.6 lowered to z <= 2.2
   (C7: y 20.2-36.3 to z 2.9); the low ring is also restored in the old XIAO cut (y 19.9-27.075).
 - Base tongue: 0.15 mm (worst case for the check; 0.2 also run) narrower per side than the U-slot, with the
   R1.6 corner fillets that follow the slot/cap outline (offset by the same narrowing). C7 did not model fillets.
 - New fingernail notch on the cap's -y side: mirror of the v23 notch, depth 1.5 (v23: nn_d 1.6).
 - Switch: floor slot moved with the switch (old slot filled, new slot cut at the new switch centre).
 - PCM <= 1.3 mm under the PCB: x <= 87.6 (C7: 88.0).
 - 2D: OLED pads x 89.3-92.2, BAT pads x 79.0-87.5 / y 42.0-46.2, all sketch pad zones vs routed edges / tabs.
 - Additional checks: lid vs base, thin-section analysis (< 0.42 mm) of tongue + notch back wall.
"""
import trimesh, numpy as np, sys
from trimesh.creation import box, cylinder
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
S=sys.argv[1]
NARROW=float(sys.argv[2]) if len(sys.argv)>2 else 0.15
CHAMFER=sys.argv[3] if len(sys.argv)>3 else "tangent"
L=lambda n: trimesh.load(f"{S}/{n}.stl")
def B(x0,y0,z0,x1,y1,z1): return box(extents=[x1-x0,y1-y0,z1-z0],transform=trimesh.transformations.translation_matrix([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]))
def C(x,y,z0,z1,d,n=64): return cylinder(radius=d/2,height=z1-z0,sections=n,transform=trimesh.transformations.translation_matrix([x,y,(z0+z1)/2]))
def ext(poly,z0,z1):
    if poly.geom_type=="MultiPolygon":
        m=trimesh.util.concatenate([trimesh.creation.extrude_polygon(g,z1-z0) for g in poly.geoms])
    else: m=trimesh.creation.extrude_polygon(poly,z1-z0)
    m.apply_translation([0,0,z0]); return m
E="manifold"
U=lambda a,b: a.union(b,engine=E,check_volume=False)
D=lambda a,b: a.difference(b,engine=E,check_volume=False)
I=lambda a,b: a.intersection(b,engine=E,check_volume=False)
def vol(a,b):
    r=I(a,b); return (r.volume if r is not None and not r.is_empty else 0.0), r
# YZ-profile -> solid along x (x0..x1): local (X,Y,Z)=(y,z,x)
YZ=lambda x0: np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
def ext_yz(poly2d,x0,x1):
    m=trimesh.creation.extrude_polygon(poly2d,x1-x0); m.apply_transform(YZ(x0)); return m
base=L("base"); lid=L("lid_inplace"); clamp=L("clamp_inplace"); frames=L("frames_inplace"); touch=L("d_touch"); oled=L("d_oled")
def pod2d(o):
    px0,px1,yb0,yb1=51.325,97.325,-0.7,100.25
    pts=[Point(px0+1.5,yb0+1.5).buffer(1.5,256),Point(px0+1.5,yb1-1.5).buffer(1.5,256),Point(px1-4,yb0+4).buffer(4,256),Point(px1-4,yb1-4).buffer(4,256)]
    return unary_union(pts).convex_hull.buffer(o,256,join_style=1)
px1=97.325; zc=4.2+3.16/2
def usb2d(o=0.0, yc=26.0):   # v23 usb2d(): 13.0 (y) x 7.2 (z), corners R1.6, centre (yc, zc)
    return sbox(yc-6.5+1.6,zc-3.6+1.6,yc+6.5-1.6,zc+3.6-1.6).buffer(1.6+o,256)
# ---- LID ----
lid=D(lid,B(94.8,8.0,1.5,95.33,26.0,10.4))                       # XIAO stops
lid=D(lid,B(93.08,14.4,8.5,95.33,19.6,12.11)); lid=D(lid,B(90.3,14.4,8.5,93.08,19.6,9.09))   # hold-down rib
for yy in (62.9,80.9): lid=D(lid,B(59.8,yy,9.6,83.9,yy+2.2,12.11))
for yy in (63,81): lid=U(lid,B(59.825,yy,10.3,83.825,yy+2,12.15))   # battery ribs z>=10.3
wall=ext(pod2d(0).difference(pod2d(-2.0)),1.6,12.0)
lid=U(lid,I(wall,B(94,10.3,3.0,98,23.7,10.6)))                     # close old opening at y 17
lid=U(lid,I(wall,B(94,22.5,3.8,98,28.2,9.8)))                      # close old fingernail notch
slot2d=unary_union([usb2d(0), sbox(26-6.5,1.0,26+6.5,zc)])
lid=D(lid,ext_yz(slot2d,94.3,98.3))
# new fingernail notch, cap -y side, depth 1.5 (mirror of v23 lines 258-262 with nn_d 1.5)
nn=1.5; ye=26-6.5
notch=trimesh.convex.convex_hull(np.vstack([
    B(px1-nn,ye+0.8-0.01,zc-(2.8-nn),px1+1,ye+0.8,zc+(2.8-nn)).vertices,
    B(px1,ye+0.8-0.01,zc-2.8,px1+1,ye+0.8,zc+2.8).vertices,
    B(px1,ye+0.8-0.8-4.5-0.01,zc-0.6,px1+1,ye+0.8-0.8-4.5,zc+0.6).vertices]))
lid=D(lid,notch)
RIB=B(94.3,14.5,4.9,95.33,20.0,12.1); lid=U(lid,RIB)                 # C9 notch backing rib
r=0.6; td=unary_union([Point(33.9,4.6).buffer(r,128), Polygon([(33.9-r/np.sqrt(2),4.6-r/np.sqrt(2)),(33.9+r/np.sqrt(2),4.6-r/np.sqrt(2)),(33.9,4.6-r*np.sqrt(2))])])
lid=D(lid,ext_yz(td,94.8,97.8))                                   # light hole, tip -z assembled
# ---- BASE ----
base=D(base,B(55.48,4.0,1.601,93.17,96.0,12))
base=D(base,B(86,62,1.601,95.2,77.5,9))                 # ring cut at switch
for y in (11.0,38.5): base=D(base,B(55.4,y-1.1,1.601,60,y+1.1,10))
ring=ext(pod2d(-2.15).difference(pod2d(-4.15)),1.6,4.6)
base=U(base,I(ring,B(92,6.93,1.0,96,19.9,4.6)))         # C8: restored ring, full height, y 6.93-19.9
base=D(base,B(93.0,19.9,2.2,95.33,36.6,4.7))            # C8: lowered to z 2.2 under the tab, y 19.9-36.6
base=U(base,I(ring,B(92,19.9,1.0,96,27.08,2.2)))        # C8: low ring in the old XIAO cut
base=D(base,B(58.6,95.8,1.601,88.3,98.2,4.7))           # rear ring cut (bay)
base=D(base,B(66.6-0.3,1.3,3.9,82.0+0.3,3.6,4.7))       # front ring lowered to 3.9 under module
clip=ext(pod2d(-2.2),0,10); clipc=ext(pod2d(-1.2),0,10)
DOMES=[(55.625,3.6),(93.025,3.6),(55.625,96.0),(93.025,96.0),(93.025,58.0),(93.025,80.5),(55.725,24.5),(55.725,50.0)]
for p in DOMES:
    base=U(base,I(C(p[0],p[1],1.0,4.5,5.6),clip)); base=U(base,I(C(p[0],p[1],1.0,2.8,6.4),clipc))
for p in DOMES:
    base=D(base,C(p[0],p[1],-1,30,2.4)); base=D(base,C(p[0],p[1],-1,2.2,4.1))
sx0,sy0,sx1,sy1=90.6,64.95,94.2,73.55; swc=((sx0+sx1)/2,(sy0+sy1)/2)
pk=D(B(sx0-2.15,sy0-2.15,1.0,sx1+2.15,sy1+2.15,7.8),B(sx0-0.15,sy0-0.15,4.3,sx1+0.15,sy1+0.15,10))
base=U(base,I(pk,clip))
# C8: floor slot moves with the switch (v23 slot at sw_c (90.975, 70.0) filled, new one cut)
old=(90.975,70.0)
base=U(base,I(B(old[0]-2.5,old[1]-3.9,0.0,old[0]+2.5,old[1]+3.9,1.6),ext(pod2d(-1.0),0,1.6)))
slot_sw=U(B(swc[0]-1.2,swc[1]-2.6,-1,swc[0]+1.2,swc[1]+2.6,4.3),
          trimesh.convex.convex_hull(np.vstack([B(swc[0]-2.4,swc[1]-3.8,-0.01,swc[0]+2.4,swc[1]+3.8,0.0).vertices,B(swc[0]-1.2,swc[1]-2.6,1.2,swc[0]+1.2,swc[1]+2.6,1.21).vertices])))
base=D(base,slot_sw)
POSTS=[(58.3,31.0),(90.2,44.3),(90.2,17.5)]
BRIDGES=[B(55.3,30.0,1.0,58.3,32.0,3.2),B(90.2,43.3,1.0,93.3,45.3,3.2),B(90.2,16.5,1.0,93.3,18.5,3.2)]
for p in POSTS: base=U(base,C(p[0],p[1],1.0,3.2,4.5))
for b in BRIDGES: base=U(base,b)
# C8 tongue incl. fillets: narrowed slot section minus the slot's rounded outline (fillets follow it), z 1.6 .. 2.18+1.6
z_t=zc-3.6
def tongue_c9(n,mode="tangent"):
    yl,yr=26-6.5+n,26+6.5-n
    slab=sbox(yl,1.6,yr,z_t)
    kL=(21.1+3.78-1.6*np.sqrt(2)) if mode=="tangent" else (19.5+3.78)
    triL=Polygon([(yl,z_t),(kL-z_t,z_t),(yl,kL-yl)])
    triR=Polygon([(52-y,z) for y,z in triL.exterior.coords])
    return unary_union([slab,triL,triR])
tongue2d=tongue_c9(NARROW,CHAMFER)
base=U(base,ext_yz(tongue2d,95.33,97.2))
for p in POSTS: base=D(base,C(p[0],p[1],0.9,3.3,1.7))
base.export(f"{S}/base_c9.stl"); lid.export(f"{S}/lid_c9.stl")
cap=L("usb_cover_inplace"); cap.apply_translation([0,26-17.0,zc-6.83])
PCB=Polygon([(56.1,8.85),(92.5,8.85),(92.5,20.5),(95.0,20.5),(95.0,36.0),(92.5,36.0),(92.5,46.5),(56.1,46.5),(56.1,27.7),(58.9,27.7),(58.9,21.3),(56.1,21.3)])
pcb_h=PCB.difference(unary_union([Point(p).buffer(1.1,64) for p in POSTS]))
parts={
 "PCB":(pcb_h,3.2,4.2,"poly"),
 "module":((66.6,3.8,82.0,24.3),4.2,6.6,"box"),
 "USB":((88.975,21.53,96.325,30.47),4.2,7.36,"box"),
 "USB_legs_front_solder":(unary_union([sbox(92.8,21.18,94.6,22.18),sbox(92.8,29.82,94.6,30.82)]),2.7,3.2,"poly"),
 "USB_legs_rear_solder":(unary_union([sbox(88.6,21.03,90.7,22.03),sbox(88.6,29.97,90.7,30.97)]),2.7,3.2,"poly"),
 "LED_body":((93.55,33.075,94.75,34.725),4.2,4.8,"box"),
 "BOOT":((59.3,21.6,64.4,26.7),4.2,5.7,"box"),
 "RESET":((72.6,24.9,77.7,30.0),4.2,5.7,"box"),
 "comp_env_2.2(whole PCB)":(PCB,4.2,6.4,"poly"),      # report rule: parts <= 2.2 mm under the clamp-screw heads
 "module_2.4_only":((66.6,3.8,82.0,24.3),4.2,6.6,"box"),
 "cell803040":((58.0,53.0,88.0,93.0),1.6,9.6,"box"),
 "PCM_4.8":((59.23,46.8,88.0,53.0),1.6,6.4,"box"),
 "PCM_1.3_underPCB":((59.23,40.0,87.6,53.0),1.6,2.9,"box"),
 "ecig":((63.6,52.95,80.6,97.95),1.6,8.6,"box"),
 "switch":((90.6,64.95,94.2,73.55),4.3,7.8,"box"),
 "switch_actuator":((swc[0]-0.75,swc[1]-1.5,swc[0]+0.75,swc[1]+1.5),0.3,4.3,"box"),
}
for i,p in enumerate(POSTS): parts[f"head{i}"]=((p[0],p[1],3.8),4.2,6.2,"cyl")
encl={"base":base,"lid":lid,"clamp":clamp,"frames":frames,"touch":touch,"oled":oled,"cap":cap,
      "clampscrew1":C(74.325,30.2,6.7,8.7,3.8),"clampscrew2":C(74.325,49.8,6.7,8.7,3.8)}
skip={("PCB","base"),("comp_env_2.2(whole PCB)","base"),("USB","cap")}
# expected contacts (seat surfaces / designed fits), reported separately
expected={("cell803040","base"),("PCM_4.8","base"),("PCM_1.3_underPCB","base"),("ecig","base"),("switch","base"),("switch_actuator","base")}
print(f"=== rev. C9 model, tongue narrowing {NARROW} mm/side, chamfer {CHAMFER} ===")
for pn,(g,z0,z1,kind) in parts.items():
    for cl in (0.0,0.3):
        if kind=="poly": m=ext(g.buffer(cl,join_style=2,mitre_limit=10) if cl else g,z0-cl,z1+cl)
        elif kind=="cyl": m=C(g[0],g[1],z0-cl,z1+cl,g[2]+2*cl)
        else: m=B(g[0]-cl,g[1]-cl,z0-cl,g[2]+cl,g[3]+cl,z1+cl)
        for en,em in encl.items():
            if (pn,en) in skip: continue
            if (pn,en) in expected:
                # only count overlap above the floor top (z>1.6) and outside the designed pocket/slot fit
                em2=D(em,B(0,-5,-5,120,110,1.6)) if pn!="switch_actuator" else em
                if pn=="switch": em2=D(em2,B(sx0-0.16,sy0-0.16,4.29,sx1+0.16,sy1+0.16,10))
                v,r=vol(m,em2)
                if v>1e-5: print(f"{pn:24s} x {en:11s} cl={cl}: vol {v:9.4f} bounds {np.round(r.bounds,2).tolist()}  (beyond seat/fit)")
                continue
            v,r=vol(m,em)
            if v>1e-5: print(f"{pn:24s} x {en:11s} cl={cl}: vol {v:9.4f} bounds {np.round(r.bounds,2).tolist()}")
sup=C(POSTS[0][0],POSTS[0][1],0,3.21,4.5)
for p in POSTS[1:]: sup=U(sup,C(p[0],p[1],0,3.21,4.5))
for b in BRIDGES: sup=U(sup,b)
v,r=vol(ext(pcb_h.buffer(0.3,join_style=2),2.9,4.5),D(base,sup))
print("PCB+0.3 vs base (w/o posts+bridges) vol",round(v,4), np.round(r.bounds,2).tolist() if v>1e-5 else "")
v,r=vol(ext(pcb_h,3.2,4.2),sup); print("PCB vs posts+bridges (contact expected, ~0)",round(v,4))
for nm,a,b in (("cap x lid",cap,lid),("cap x base",cap,base),("lid x base",lid,base)):
    v,r=vol(a,b); print(nm,round(v,4), np.round(r.bounds,2).tolist() if v>1e-5 else "")
# lid lowered onto the base: tongue vs slot side clearance
print("tongue vs U-slot side gap per side:",NARROW, "| cap (usb2d -0.05) bottom z", round(zc-3.55,3), "tongue top z", round(zc-3.6,3))
# ring under the tab vs USB front legs (solder fillet bottom 2.7 [ASSUMED]) and tab
print("ring top under tab 2.2 -> gap to PCB underside 3.2:",1.0,"| to modelled fillet bottom 2.7:",0.5)
# --- thin sections (< 0.42 mm) ---
def thin(poly,w=0.42):
    core=poly.buffer(-w/2,64).buffer(w/2,64); t=poly.difference(core)
    t=t if t.is_empty else unary_union([g for g in getattr(t,'geoms',[t]) if g.area>1e-4])
    return t
for n in (0.15,0.2):
    t2=tongue_c9(n,CHAMFER)
    t=thin(t2)
    if t.is_empty: print(f"tongue YZ section n={n}: no part < 0.42 mm")
    else: print(f"tongue YZ section n={n}: parts < 0.42 mm wide: area {t.area:.3f} mm2, z {t.bounds[1]:.2f}..{t.bounds[3]:.2f}, chamfer top z {t2.bounds[3]:.3f}")
    for zz in np.arange(2.25,t2.bounds[3],0.1):    # base prints floor-down: layers are XY, strip width in y, length 1.87 in x
        cut=t2.intersection(sbox(0,zz-1e-4,60,zz+1e-4)); ws=[round(g.bounds[2]-g.bounds[0],3) for g in getattr(cut,'geoms',[cut])]
        if min(ws)<0.42: print(f"   n={n} layer z {zz:.2f}: free-standing strip widths {ws} mm < 0.42")
capsec=usb2d(-0.05)
for n in (0.15,0.2):
    tg=tongue_c9(n,CHAMFER); ov=tg.intersection(capsec).area
    print(f"chamfer n={n} vs cap section: overlap area {ov:.4f} mm2" + (f", min gap {tg.distance(capsec):.3f} mm" if ov<1e-6 else f", max penetration {max(capsec.exterior.distance(Point(c)) for c in tg.intersection(capsec).exterior.coords):.3f} mm"))
# notch back wall
print("notch back wall (lid wall 2.0 - depth 1.5):",round(2.0-1.5,2),"mm; with rib (z>=4.9, y 14.5-20):",round(2.0-1.5+95.325-94.3,3),"mm")
print("rib bottom z 4.9 vs restored ring top z 4.6:",round(4.9-4.6,2),"| rib y end 20.0 vs USB shell y 21.53:",round(21.53-20.0,2),"| rib x 94.3 vs head2 edge x",90.2+1.9)
for yy in (15.5,17.0,18.5,19.4):
    row=[]
    for zz in (4.6,4.9,5.8,7.0):
        locs,_,_=lid.ray.intersects_location([[93.5,yy,zz]],[[1,0,0]])
        xs=sorted(l[0] for l in locs if l[0]>93.5); row.append(f"z{zz}:{round(xs[1]-xs[0],2) if len(xs)>1 else 'n/a'}")
    print(f"   lid wall thickness along x at y {yy}: "+"  ".join(row))
# --- 2D / analytic checks ---
heads=[Point(p).buffer(1.9,128) for p in POSTS]
oledp=sbox(89.3,32.5,92.2,41.5); led=sbox(93.6,32.35,94.7,35.45); batp=sbox(79.0,42.0,87.5,46.0)
kz=[Point(p).buffer(2.2,128) for p in POSTS]
for i,h in enumerate(heads):
    print(f"head{i}: inside PCB {PCB.contains(h)}, to PCB edge {PCB.exterior.distance(h):.3f}, to OLED pads {h.distance(oledp):.3f}, to BAT pads {h.distance(batp):.3f}, to LED land {h.distance(led):.3f}")
for i,p in enumerate(POSTS):
    hole=Point(p).buffer(1.1,128); print(f"PCB hole{i} web to routed edge {PCB.exterior.distance(hole):.3f}")
print("BAT pads to head1 keep-out d4.4:",round(batp.distance(kz[1]),3))
print("LED land to tab edge y36.0:",round(36.0-35.45,3),"to x95.0:",round(95.0-94.7,3))
print("light hole edge to U-slot edge (web):",round(33.9-0.6-32.5,3))
# all sketch.py pad zones vs routed edges (rule: >= 0.3 mm; >= 0.5 mm near tabs)
PADS={"LOAD CELL":(56.4,36.0,59.5,46.0),"TOUCH T":(60.0,10.0,65.5,14.5),"TOUCH P":(84.0,10.0,89.0,14.5),"OLED":(89.3,32.5,92.2,41.5),
      "SW":(70.5,42.0,77.5,46.0),"NTC":(60.5,43.0,64.5,46.0),"UART":(59.3,15.5,65.8,20.8),"BOOT":(59.3,21.6,64.4,26.7),
      "RESET":(72.6,24.9,77.7,30.0),"BAT":(79.0,42.0,87.5,46.0),"LED":(93.6,32.35,94.7,35.45)}
for k,r in PADS.items():
    b=sbox(*r); de=PCB.exterior.distance(b); tab=min(b.distance(sbox(65,46.5,78.5,47.5)),b.distance(sbox(56.1,7.85,66.6,8.85)),b.distance(sbox(82.0,7.85,92.5,8.85)))
    print(f"pad zone {k:10s}: to routed edge {de:.3f}  to rear edge y46.5 {46.5-r[3]:.2f}  to allowed tab zones {tab:.2f}  {'OK' if de>=0.3-1e-9 and tab>=0.5-1e-9 else 'VIOLATION'}")
# PCM zone vs post 1
print("PCM_1.3 (x<=87.6) to post1 d4.5:",round(sbox(59.23,40.0,87.6,53.0).distance(Point(POSTS[1]).buffer(2.25,128)),3))
for i,p in enumerate(POSTS):
    locs,_,_=base.ray.intersects_location([[p[0],p[1],-0.1]],[[0,0,1]])
    zs=sorted(l[2] for l in locs); print(f"post{i} ray hits z {np.round(zs,3).tolist()}  -> floor below pilot {round(zs[1]-zs[0],3) if len(zs)>1 else 'n/a'}")

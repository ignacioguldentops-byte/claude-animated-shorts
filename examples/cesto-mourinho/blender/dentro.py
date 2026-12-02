# Inside the laundry basket (a cramped, stylised interior for one shot): wicker walls lit from behind through the weave,
# heaps of dirty kit and socks. Open towards -y (the camera); x -1.3..1.3, y back wall 1.3, lid at z 2.0.
import bpy, math, random, sys
sys.path.insert(0, "/home/user/cesto")
import bk, kit
from kit import light, BLUE, BLUE_D, RED, YEL, GRN, ORG, PNK, TEAL

def build(sc):
    rs = random.Random(4)
    C = bk.collection("dentro")
    m_w = bk.imgmat("wickerin", kit.wickerin_png(), rough=0.7, bump=0.4, emis_s=2.6, scale=(1, 1))
    m_white = bk.pbr("towel", "#e9e6dc", rough=0.95, noise=0.1, bump=0.5, bscale=220)
    m_blue = bk.pbr("kitblue", BLUE, rough=0.8, noise=0.12, bump=0.3, bscale=180)
    m_blueD = bk.pbr("kitblueD", BLUE_D, rough=0.8, noise=0.12, bump=0.3, bscale=180)
    X0, X1, YB, YF, H = -1.3, 1.3, 1.3, -3.2, 2.0
    kit.wallplane(C, "back", (X0, YB), (X1, YB), 0, H, m_w, 0.5)
    kit.wallplane(C, "left", (X0, YF), (X0, YB), 0, H, m_w, 0.5); kit.wallplane(C, "right", (X1, YB), (X1, YF), 0, H, m_w, 0.5)
    fl = bk.plane("floor", X1 - X0, YB - YF, (0, (YB + YF) / 2, 0), mat=m_w); bk.move(fl, C); kit.uvscale(fl, 0.5, 0.5)
    ce = bk.plane("lid", X1 - X0, YB - YF, (0, (YB + YF) / 2, H), (math.pi, 0, 0), m_w); bk.move(ce, C); kit.uvscale(ce, 0.5, 0.5)
    def lump(x, y, z, r, mat, sq=0.6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(x, y, z)); o = bpy.context.object; o.scale = (1 + rs.uniform(-0.2, 0.4), 1 + rs.uniform(-0.2, 0.3), sq)
        o.rotation_euler = (rs.uniform(-0.4, 0.4), rs.uniform(-0.4, 0.4), rs.uniform(0, 3)); o.data.materials.append(mat); bpy.ops.object.shade_smooth()
        md = o.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("lumpn", "CLOUDS"); tx.noise_scale = 0.2; md.texture = tx; md.strength = 0.12; bk.move(o, C)
    mats = [m_white, m_blue, bk.pbr('kitred', RED, rough=0.8, noise=0.12, bump=0.3, bscale=180), bk.pbr('kityel', YEL, rough=0.8, noise=0.12, bump=0.3, bscale=180), bk.pbr('kitgrn', GRN, rough=0.8, noise=0.12, bump=0.3, bscale=180)]
    # heaps: high against the back and the sides, low in the middle (where he sits) and towards the camera
    for i in range(70):
        x = rs.uniform(X0 + 0.1, X1 - 0.1); y = rs.uniform(-0.9, YB - 0.1)
        edge = max(abs(x) / 1.3, (y + 0.2) / 1.5 if y > -0.2 else 0)
        if abs(x) < 0.55 and -0.5 < y < 0.75: continue
        lump(x, y, 0.1 + 0.55 * edge ** 2 * rs.uniform(0.5, 1), rs.uniform(0.2, 0.34), mats[i % 5])
    for i in range(14): lump(rs.uniform(-0.5, 0.5), rs.uniform(-0.4, 0.7), 0.05, 0.3, mats[i % 5], 0.35)
    # socks everywhere
    for i in range(26):
        x = rs.uniform(X0 + 0.2, X1 - 0.2); y = rs.uniform(-1.2, YB - 0.2)
        if abs(x) < 0.5 and -0.4 < y < 0.7: continue
        kit.sock(C, x, y, 0.5 + 0.5 * (abs(x) / 1.3) ** 2 + rs.uniform(0, 0.15), rs.uniform(0, 6.28), m_white if i % 3 else m_blue, m_blue if i % 3 else m_white, s=1.6, sway=rs.uniform(1.0, 1.5), peg=False, roll=rs.uniform(-0.5, 0.5))
    # dim warm light seeping through the weave + a faint cool fill from the camera side
    light(C, "seep", "AREA", (0.9, 0.2, 1.9), 30, (1.0, 0.82, 0.55), size=1.2, look=(0, 0.2, 0.6))
    light(C, "seepL", "AREA", (-1.2, -0.4, 1.2), 5, (1.0, 0.8, 0.5), size=1.0, look=(0, 0.2, 0.9))
    light(C, "fill", "AREA", (0.2, -2.6, 1.3), 34, (0.75, 0.82, 1.0), size=1.5, look=(0, 0.2, 0.9))
    w = bpy.data.worlds.new("dworld"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.0, 0.0, 1)

if __name__ == "__main__":
    sc = bk.reset(); build(sc); bk.setup_render(sc)
    bpy.ops.wm.save_as_mainfile(filepath="/home/user/cesto/sets/dentro.blend"); print("saved dentro")

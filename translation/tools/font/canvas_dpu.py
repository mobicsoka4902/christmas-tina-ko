"""대사·메뉴 캔버스(월드 공간)에 CanvasScaler를 붙여 글자를 N배 해상도로 그리게 함.
사용: python3 canvas_dpu.py <원본 levelN> <출력> [배율=2]
"""
import sys, struct, copy, UnityPy

TARGETS = ("Canvas-AdvUI", "AdvSceneUI")
SRC, DST = sys.argv[1], sys.argv[2]
DPU = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0

env = UnityPy.load(SRC)
sf = list(env.files.values())[0]
ext = [e.path for e in sf.externals]
assert ext[0] == "globalgamemanagers.assets", ext
objs = sf.objects

def mb_script(o):
    raw = o.get_raw_data()
    return struct.unpack("<iq", raw[16:28])

# 템플릿: 이 파일 안의 CanvasScaler(ggm.assets 984 또는 983)
tmpl = None
for o in objs.values():
    if o.type.name == "MonoBehaviour" and mb_script(o) in ((1, 984), (1, 983)):
        if len(o.get_raw_data()) == 76:
            tmpl = o; break
assert tmpl is not None
script = mb_script(tmpl)

canv = {}
for o in objs.values():
    if o.type.name == "Canvas":
        t = o.read_typetree()
        gid = t["m_GameObject"]["m_PathID"]
        name = objs[gid].read().m_Name
        if name in TARGETS:
            canv[gid] = name

# 이미 CanvasScaler가 붙어 있으면 건너뜀
for o in objs.values():
    if o.type.name == "MonoBehaviour":
        raw = o.get_raw_data()
        if struct.unpack("<iq", raw[:12])[1] in canv and mb_script(o) in ((1, 984), (1, 983)):
            raise SystemExit("already has CanvasScaler: " + canv[struct.unpack('<iq', raw[:12])[1]])

next_id = max(objs) + 1
added = []
for gid, name in sorted(canv.items()):
    raw = bytearray(tmpl.get_raw_data())
    raw[0:12] = struct.pack("<iq", 0, gid)            # m_GameObject
    raw[12:16] = struct.pack("<I", 1)                 # m_Enabled
    raw[16:28] = struct.pack("<iq", *script)          # m_Script
    raw[28:32] = struct.pack("<i", 0)                 # m_Name ""
    body = struct.pack("<i", 0)            # m_UiScaleMode = ConstantPixelSize
    body += struct.pack("<f", 100.0)       # m_ReferencePixelsPerUnit
    body += struct.pack("<f", 1.0)         # m_ScaleFactor
    body += struct.pack("<ff", 1280.0, 720.0)  # m_ReferenceResolution
    body += struct.pack("<i", 0)           # m_ScreenMatchMode
    body += struct.pack("<f", 0.0)         # m_MatchWidthOrHeight
    body += struct.pack("<i", 3)           # m_PhysicalUnit
    body += struct.pack("<ff", 96.0, 96.0) # m_FallbackScreenDPI, m_DefaultSpriteDPI
    body += struct.pack("<f", DPU)         # m_DynamicPixelsPerUnit
    raw[32:] = body
    assert len(raw) == 76
    new = copy.copy(tmpl)
    new.path_id = next_id
    new.set_raw_data(bytes(raw))
    objs[next_id] = new
    # GameObject m_Component 에 추가
    go = objs[gid]
    g = bytearray(go.get_raw_data())
    n = struct.unpack("<i", g[0:4])[0]
    g[0:4] = struct.pack("<i", n + 1)
    pos = 4 + 12 * n
    g[pos:pos] = struct.pack("<iq", 0, next_id)
    go.set_raw_data(bytes(g))
    added.append((name, gid, next_id))
    next_id += 1

open(DST, "wb").write(sf.save())
print(added)

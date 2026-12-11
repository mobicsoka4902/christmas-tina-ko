"""한글 없는 Source Han Sans CN 글꼴을 Noto Sans KR로 바꿈.
사용:
  python3 font_swap.py fonts <NotoSansKR-Regular.otf> <NotoSansKR-Bold.otf> <출력폴더>
      → 줄 간격 지표를 원래 글꼴(Source Han Sans CN)에 맞춘 *-ct.otf 두 개
  python3 font_swap.py assets <resources.assets(UI 번역본)> <sharedassets1.assets(원본)> <Regular-ct> <Bold-ct> <출력폴더>
      → resources.assets: 294·297(Normal)←Regular, 296(Bold)←Bold, 293(喜鹊古字典) 대체 글꼴=292(SourceHanSerifSC)
      → sharedassets1.assets: 382(Bold)←Bold
글꼴 원본: notofonts/noto-cjk Sans/SubsetOTF/KR (SIL OFL 1.1)
"""
import sys, os

def fonts(reg, bold, out):
    from fontTools.ttLib import TTFont
    os.makedirs(out, exist_ok=True)
    win = {"Regular": (1073, 302), "Bold": (1132, 314)}   # SourceHanSansCN 값
    for path, w in ((reg, "Regular"), (bold, "Bold")):
        f = TTFont(path)
        f["hhea"].ascent, f["hhea"].descent, f["hhea"].lineGap = 880, -120, 500
        o = f["OS/2"]
        o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap = 880, -120, 500
        o.usWinAscent, o.usWinDescent = win[w]
        f.save(os.path.join(out, f"NotoSansKR-{w}-ct.otf"))

def assets(res, sa1, reg, bold, out):
    import UnityPy
    os.makedirs(out, exist_ok=True)
    R, B = open(reg, "rb").read(), open(bold, "rb").read()

    env = UnityPy.load(res)
    sf = list(env.files.values())[0]
    for pid, data in ((294, R), (297, R), (296, B)):
        o = sf.objects[pid]; t = o.read_typetree()
        t["m_FontData"] = list(data); o.save_typetree(t)
    o = sf.objects[293]; t = o.read_typetree()
    t["m_FallbackFonts"] = [{"m_FileID": 0, "m_PathID": 292}]; o.save_typetree(t)
    open(os.path.join(out, "resources.assets"), "wb").write(sf.save())

    raw = open(sa1, "rb").read()
    env = UnityPy.load(sa1)
    sf = list(env.files.values())[0]
    o = sf.objects[382]; t = o.read_typetree()
    t["m_FontData"] = list(B); o.save_typetree(t)
    data = bytearray(sf.save())
    # UnityPy가 끝에 붙이는 정렬용 0 바이트를 원본처럼 걷어 냄
    open(os.path.join(out, "sharedassets1.assets"), "wb").write(trim(data))

def trim(data):
    import struct
    # 헤더(버전 17): metadata_size, file_size(4~8바이트), version, data_offset (big endian)
    import UnityPy
    sf = list(UnityPy.load(bytes(data)).files.values())[0]
    last = max(o.byte_start + o.byte_size for o in sf.objects.values())  # byte_start는 파일 기준
    if last < len(data):
        data = data[:last]
        data[4:8] = struct.pack(">I", last)
    return bytes(data)

if __name__ == "__main__":
    if sys.argv[1] == "fonts": fonts(*sys.argv[2:5])
    else: assets(*sys.argv[2:7])

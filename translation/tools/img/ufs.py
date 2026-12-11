import struct, lz4.block, io
def rstr(f):
    b=b''
    while True:
        c=f.read(1)
        if c==b'\0': return b.decode()
        b+=c
class UFS:
    def __init__(self,path):
        self.path=path
        f=open(path,'rb'); self.f=f
        self.sig=rstr(f); self.ver=struct.unpack('>I',f.read(4))[0]
        self.uver=rstr(f); self.urev=rstr(f)
        self.size,self.cbi,self.ubi,self.flags=struct.unpack('>QIII',f.read(20))
        self.hdr_end=f.tell()
        if self.flags&0x80:
            f.seek(self.size-self.cbi); raw=f.read(self.cbi); self.data_start=self.hdr_end
        else:
            raw=f.read(self.cbi); self.data_start=f.tell()
        comp=self.flags&0x3f
        self.bi_raw=lz4.block.decompress(raw,uncompressed_size=self.ubi) if comp in(2,3) else raw
        b=io.BytesIO(self.bi_raw)
        self.guid=b.read(16)
        n=struct.unpack('>I',b.read(4))[0]
        self.blocks=[struct.unpack('>IIH',b.read(10)) for _ in range(n)]  # usize, csize, flags
        m=struct.unpack('>I',b.read(4))[0]
        self.nodes=[]
        for _ in range(m):
            off,sz,fl=struct.unpack('>QQI',b.read(20)); self.nodes.append((off,sz,fl,rstr(b)))
if __name__=='__main__':
    import sys,collections
    u=UFS(sys.argv[1])
    print(u.sig,u.ver,u.uver,u.urev,u.size,u.cbi,u.ubi,hex(u.flags),u.hdr_end,u.data_start)
    print(len(u.blocks),collections.Counter((b[0],b[2]) for b in u.blocks).most_common(5))
    print(u.nodes, sum(b[0] for b in u.blocks), sum(b[1] for b in u.blocks))

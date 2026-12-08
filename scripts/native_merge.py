"""Offline delta merge into a separate Ultra pack; preserves all non-trunk sections."""
import argparse, collections, hashlib, json, math, os, pathlib, re, shutil, struct, sys
import numpy as np

sys.path.insert(0, str(pathlib.Path(os.environ.get("STRATA_SRC", "./Strata")) / "tools"))
from custom_strata_pack import zstd_decompress, decode_sk, encode_sk
SEC=struct.Struct("<QQ32sIIQ")
PREFIX="base_model.model."
PATTERN=re.compile(r"(.+)\.lora_([AB])(?:\.default)?\.weight$")
ALLOWED={
 "self_attn.q_proj","self_attn.k_proj","self_attn.v_proj","self_attn.o_proj",
 "linear_attn.in_proj_qkv","linear_attn.in_proj_z","linear_attn.in_proj_b",
 "linear_attn.in_proj_a","linear_attn.out_proj","mlp.shared_expert.gate_proj",
 "mlp.shared_expert.up_proj","mlp.shared_expert.down_proj",
}
LAYER=re.compile(r"model\.language_model\.layers\.(\d+)\.(.+)\.weight$")

def fwht128(x):
    assert x.shape[-1]%128==0
    v=np.array(x,dtype=np.float32,copy=True,order="C")
    for step in [1,2,4,8,16,32,64]:
        g=v.reshape(-1,2,step)
        a,b=g[:,0,:].copy(),g[:,1,:].copy()
        g[:,0,:],g[:,1,:]=a+b,a-b
    return v*np.float32(1/math.sqrt(128))

def f32_bf16(n): return (np.frombuffer(n,dtype="<u2").astype(np.uint32)<<16).view(np.float32)
def bf16_round(x):
    n=np.asarray(x,dtype="<f4").view(np.uint32)
    return ((n+0x7fff+((n>>16)&1))>>16).astype("<u2").tobytes()

def sfinfo(f):
    n=struct.unpack("<Q",f.read(8))[0]
    assert 0<n<8*1024*1024
    return 8+n,json.loads(f.read(n))

def sfread(f,off,rec):
    start,end=rec["data_offsets"]
    f.seek(off+start); raw=f.read(end-start)
    assert len(raw)==end-start
    x=f32_bf16(raw) if rec["dtype"]=="BF16" else np.frombuffer(raw,dtype={"F32":"<f4","F16":"<f2"}[rec["dtype"]]).astype(np.float32)
    return x.reshape(rec["shape"])

def sha_region(f,start,size):
    h=hashlib.sha256(); f.seek(start)
    while size:
        d=f.read(min(size,16*1024*1024)); assert d
        h.update(d); size-=len(d)
    return h.digest()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--src",type=pathlib.Path,required=True); p.add_argument("--dst",type=pathlib.Path)
    a=p.parse_args()
    conf=json.loads(pathlib.Path("adapter_config.json").read_bytes())
    assert conf["peft_type"]=="LORA" and conf["r"]==32 and conf["lora_alpha"]==64
    assert not conf.get("rank_pattern") and not conf.get("alpha_pattern") and not conf.get("use_dora") and not conf.get("use_rslora") and not conf.get("fan_in_fan_out")
    assert conf.get("bias","none")=="none" and not conf.get("lora_bias") and not conf.get("modules_to_save")
    scale=np.float32(conf["lora_alpha"]/conf["r"])
    with a.src.open("rb") as source, open("adapter_model.safetensors","rb") as adapter:
        hdr=source.read(16384); assert hdr[:8]==b"STRATA\0\1"
        t=[SEC.unpack_from(hdr,32+i*SEC.size) for i in range(6)]
        assert [x[3] for x in t]==list(range(6))
        source.seek(t[0][0]); m=json.loads(zstd_decompress(source.read(t[0][1])))
        assert m["tier"].lower()=="ultra" and m["fwht_block"]==128 and m["geometry"] in ("q4_lite","q4-lite"), (m["tier"],m["fwht_block"],m["geometry"])
        orig={x["name"]:x for x in m["trunk_tensors"]}
        soff,meta=sfinfo(adapter); pairs=collections.defaultdict(dict)
        for k,rec in meta.items():
            if k=="__metadata__": continue
            match=PATTERN.fullmatch(k); assert match,k
            name,kind=match.groups(); assert name.startswith(PREFIX),name
            name=name[len(PREFIX):]+".weight"
            assert kind not in pairs[name]
            pairs[name][kind]=rec
        counts=collections.Counter()
        for name,pair in pairs.items():
            l=LAYER.fullmatch(name); assert l and int(l[1])<40 and l[2] in ALLOWED,name
            entry=orig[name]; assert entry["format"] in ("BF16","S8_K"),entry
            rows,cols=entry["shape"]; assert pair["A"]["shape"]==[32,cols] and pair["B"]["shape"]==[rows,32], (name,pair,entry)
            assert (rows*cols*2 if entry["format"]=="BF16" else rows*cols//256*262)==entry["bytes"],entry
            if entry["format"]=="S8_K": assert cols%256==0
            off=entry["offset"]; assert 0<=off<=t[1][1]-entry["bytes"]
            counts[(l[2],entry["format"])]+=1
        print("MAP",len(pairs),sorted(counts.items()),flush=True)
        assert len(pairs)==310
        rng=np.random.default_rng(123); xx=rng.normal(size=(4,512)).astype(np.float32); w=rng.normal(size=(6,512)).astype(np.float32)
        np.testing.assert_allclose(fwht128(w)@fwht128(xx).T,w@xx.T,rtol=3e-5,atol=4e-5)
        if not a.dst: return
        assert not a.dst.exists() and a.dst.resolve()!=a.src.resolve()
        part=a.dst.with_suffix(a.dst.suffix+".part")
        with part.open("xb+") as out:
            source.seek(0); shutil.copyfileobj(source,out,length=16*1024*1024)
            for i,(name,pair) in enumerate(pairs.items(),1):
                e=orig[name]; rows,cols=e["shape"]; fmt=e["format"]
                A=sfread(adapter,soff,pair["A"]); B=sfread(adapter,soff,pair["B"])
                if fmt=="S8_K": A=fwht128(A)
                rowbytes=e["bytes"]//rows
                off=t[1][0]+e["offset"]
                delta_err=delta_norm=0.0
                for first in range(0,rows,128):
                    width=min(128,rows-first)
                    source.seek(off+first*rowbytes); raw=source.read(width*rowbytes)
                    x=(decode_sk(raw,fmt) if fmt=="S8_K" else f32_bf16(raw)).astype(np.float32).reshape(width,cols)
                    d=(B[first:first+width]@A)*scale
                    target=x+d
                    assert np.isfinite(target).all()
                    enc=encode_sk(target,fmt) if fmt=="S8_K" else bf16_round(target)
                    assert len(enc)==len(raw)
                    restored=(decode_sk(enc,fmt) if fmt=="S8_K" else f32_bf16(enc)).reshape(width,cols)
                    delta_err+=float(np.square(restored-target).sum()); delta_norm+=float(np.square(d).sum())
                    out.seek(off+first*rowbytes); out.write(enc)
                print("MERGE",i,name,fmt,"error_vs_delta",round(math.sqrt(delta_err/max(delta_norm,1e-30)),6),flush=True)
            out.flush()
            off,n,old,idx,flags,aux=t[1]
            new=sha_region(out,off,n); assert new!=old
            out.seek(32+SEC.size); out.write(SEC.pack(off,n,new,idx,flags,aux)); out.flush(); os.fsync(out.fileno())
            assert out.seek(0,2)==a.src.stat().st_size
        part.rename(a.dst)
        print("MERGE_COMPLETE",a.dst.name, "TRUNK_SHA256",new.hex(),flush=True)

if __name__=="__main__": main()

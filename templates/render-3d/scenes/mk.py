import sys
src=open('/tmp/fl/scene.py').read()
geo=open(sys.argv[1]).read(); shots=open(sys.argv[2]).read(); out=sys.argv[3]
a=src.index("alu = mat("); b=src.index("# lights")
s=src[:a]+geo+"\n"+src[b:]
a=s.index("shots={"); b=s.index("loc,tgt,fl,_,fs=shots[shot]")
s=s[:a]+shots+"\n"+s[b:]
open(out,'w').write(s)

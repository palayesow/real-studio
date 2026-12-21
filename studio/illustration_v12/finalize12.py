from pathlib import Path
import subprocess as sp
R=Path(__file__).resolve().parent;OUT=Path('/mnt/data')
def run(args):sp.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
def finalize():
 out=OUT/'Airport_V12_Pilote_Romain_1080p.mp4'
 temp=OUT/'Airport_V12_mix_tmp.mp4'
 run(['-i',R/'edit/picture.mp4','-i',OUT/'Airport_V11_Pilote_Romain.mp4','-i',R/'foley.wav','-filter_complex','[2:a]volume=0.75[fx];[1:a][fx]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.86:level=false[a]','-map','0:v','-map','[a]','-map','1:s:0','-c:v','copy','-c:s','copy','-c:a','aac','-b:a','192k','-ar','48000','-metadata','title=La Mécanique du Réel | Airport V12','-t','300','-movflags','+faststart',temp])
 temp.replace(out)
if __name__=='__main__':finalize()

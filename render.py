from pathlib import Path
import sys,subprocess,imageio_ffmpeg
root=Path(__file__).resolve().parent
out=root/'output'
out.mkdir(exist_ok=True)
if sys.argv[1:] not in ([], ['v5'], ['v6']):
    raise SystemExit('Usage: python render.py [v5|v6]')
version = sys.argv[1] if len(sys.argv)>1 else 'v6'
name = 'Sail - Red Planet ' + {'v5':'V5 Epic','v6':'V6 Extended Vocal'}[version]
subprocess.run([sys.executable,version+'.py'],cwd=root/'project',check=True)
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-i',str(out/(name+'.wav')),'-i',str(root/'masters'/(name+'.mp3')),'-map','0:a','-map_metadata','1','-b:a','320k',str(out/(name+'.mp3'))],check=True)

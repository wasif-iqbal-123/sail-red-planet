from pathlib import Path
import sys,subprocess,imageio_ffmpeg
root=Path(__file__).resolve().parent
out=root/'output'
out.mkdir(exist_ok=True)
name='Sail - Red Planet V6 Extended Vocal'
subprocess.run([sys.executable,'v6.py'],cwd=root/'project',check=True)
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-i',str(out/(name+'.wav')),'-i',str(root/'masters'/(name+'.mp3')),'-map','0:a','-map_metadata','1','-b:a','320k',str(out/(name+'.mp3'))],check=True)

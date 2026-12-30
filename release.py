from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,shutil,time,sys

def run():
    source=Path(__file__).resolve().parent
    command=['python', 'main.py']
    if command[0]=='python':
        command[0]=sys.executable
    with TemporaryDirectory() as root:
        stage=Path(root)/'stage'
        live=Path(root)/'current'
        stage.mkdir()
        for f in source.iterdir():
            if f.is_file() and f.suffix in {'.py','.java','.srt','.html','.txt'}:
                shutil.copy2(f,stage/f.name)
        for target in (stage,live):
            if target==live:
                stage.rename(live)
            start=time.perf_counter()
            result=subprocess.run(command,cwd=target,check=True,text=True,capture_output=True,timeout=35)
            if result.stdout != (source/'results.txt').read_text():
                raise RuntimeError('Output mismatch')
            print(target.name,'verified in',round(time.perf_counter()-start,3),'seconds')
        print('Local promotion verified. Temporary candidate removed on exit.')

if __name__=='__main__':
    run()

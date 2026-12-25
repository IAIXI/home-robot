"""Build one offline HTML. Install three@0.170.0 esbuild@0.24.2 in the scratch directory."""
import sys,subprocess,shutil
from pathlib import Path
here=Path(__file__).resolve().parent
work,out=map(lambda x:Path(x).resolve(),sys.argv[1:3])
subprocess.run([sys.executable,'-B',here/'kinematics.py',work/'data.json'],check=True)
shutil.copy(here/'viewer.js',work/'viewer.js')
subprocess.run([work/'node_modules/.bin/esbuild','viewer.js','--bundle','--minify','--outfile=app.js'],cwd=work,check=True)
html=(here/'viewer.html').read_text()
license=(work/'node_modules/three/LICENSE').read_text()
out.write_text(html.replace('/*THREE_LICENSE*/','/*'+license+'*/').replace('/*BUNDLE*/',(work/'app.js').read_text().replace('</script','<\\/script')))

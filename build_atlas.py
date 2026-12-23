import re, ast, shutil, subprocess
from pathlib import Path
import fitz
from PIL import Image
ROOT=Path(__file__).resolve().parent
data=ast.parse((ROOT/'formulas.py').read_text())
settings={n.targets[0].id:ast.literal_eval(n.value) for n in data.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)}
formulas=[s for _,row in settings['ROWS'] for s in row]+settings['TRUNK']+[settings['CROWN']]
out=ROOT/'latex'; out.mkdir(exist_ok=True)
tex=r"""\documentclass[12pt,multi=mathpage,border=1pt]{standalone}
\usepackage{amsmath,amssymb}
\newenvironment{mathpage}{}{}
\standaloneenv{mathpage}
\begin{document}
\boldmath
"""+'\n'.join(r"\begin{mathpage}$\displaystyle "+s+r"$\end{mathpage}" for s in formulas)+r"\end{document}"
(out/'atlas.tex').write_text(tex)
subprocess.run(['tectonic','-X','compile','atlas.tex'],cwd=out,check=True)
with fitz.open(out/'atlas.pdf') as doc:
 assert len(doc)==len(formulas)
 for i,page in enumerate(doc):
  p=page.get_pixmap(matrix=fitz.Matrix(8,8),alpha=True)
  a=Image.frombytes('RGBA',(p.width,p.height),p.samples).getchannel('A')
  a.crop(a.getbbox()).save(out/f'{i:02d}.png')
print('LaTeX atlas:',len(formulas),'formulas')

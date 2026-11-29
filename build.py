from pathlib import Path
p=Path(__file__).resolve().parent
(p/'index.html').write_text((p/'index.template').read_text(encoding='utf-8').replace('__PYTHON_SOURCE__',(p/'model.py').read_text(encoding='utf-8')),encoding='utf-8')

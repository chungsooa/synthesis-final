from rdkit import Chem
from pathlib import Path
sources = [r'C:\Users\DS\sdfcheck_0.sdf', r'C:\Users\DS\sdfcheck_2.sdf']
outdir = Path(r'C:\Users\DS\mopac_charges')
outdir.mkdir(exist_ok=True)
records=[]
for src in sources:
    records.extend(m for m in Chem.SDMolSupplier(src, removeHs=False) if m is not None)
for i,mol in enumerate(records,1):
    conf=mol.GetConformer()
    name=mol.GetProp('_Name') if mol.HasProp('_Name') else f'molecule_{i}'
    safe=f'mol_{i}_{name.replace("_3D", "")}'
    lines=['PM7 MULLIK CHARGE=0','MOPAC Mulliken charges; neutral molecule',safe]
    for atom in mol.GetAtoms():
        p=conf.GetAtomPosition(atom.GetIdx())
        lines.append(f'{atom.GetSymbol():2s} {p.x: .8f} 1 {p.y: .8f} 1 {p.z: .8f} 1')
    (outdir/f'{safe}.mop').write_text('\n'.join(lines)+'\n')
print('Created',len(records),'MOPAC input files in',outdir)

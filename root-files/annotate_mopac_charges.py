from rdkit import Chem
from pathlib import Path
import re, csv
base=Path(r'C:\Users\DS')
outdir=base/'mopac_charges'
source_paths=[base/'sdfcheck_0.sdf',base/'sdfcheck_2.sdf']
records=[]
for p in source_paths:
    records.extend(m for m in Chem.SDMolSupplier(str(p),removeHs=False) if m is not None)
if len(records)!=7:
    raise RuntimeError(f'Expected 7 records, found {len(records)}')
writer=Chem.SDWriter(str(outdir/'mopac_PM7_Mulliken_charges.sdf'))
with (outdir/'mopac_PM7_Mulliken_charges.csv').open('w',newline='',encoding='utf-8-sig') as f:
    cw=csv.writer(f)
    cw.writerow(['record','molecule','atom_index_1based','element','MOPAC_PM7_Mulliken_partial_charge_e'])
    for i,mol in enumerate(records,1):
        name=mol.GetProp('_Name') if mol.HasProp('_Name') else f'molecule_{i}'
        tag=f'mol_{i}_{name.replace("_3D", "")}'
        out=(outdir/f'{tag}.out').read_text(errors='replace')
        match=re.search(r'MULLIKEN POPULATIONS AND CHARGES\s+NO\.\s+ATOM\s+POPULATION\s+CHARGE\s+(.*?)(?:\n\s*\*{5,}|\Z)',out,re.S)
        if not match:
            raise RuntimeError(f'Mulliken charges not found in {tag}.out')
        charges=[]
        for line in match.group(1).splitlines():
            m=re.match(r'\s*(\d+)\s+([A-Za-z]+)\s+([-+\d.]+)\s+([-+\d.]+)',line)
            if m: charges.append((int(m.group(1)),m.group(2),float(m.group(4))))
        if len(charges)!=mol.GetNumAtoms():
            raise RuntimeError(f'{tag}: found {len(charges)} charges for {mol.GetNumAtoms()} atoms')
        total=sum(x[2] for x in charges)
        if abs(total)>0.03: raise RuntimeError(f'{tag}: charge sum {total}')
        mol.SetProp('MOPAC_Method','PM7')
        mol.SetProp('MOPAC_Charge_Model','Mulliken atomic partial charge')
        mol.SetProp('MOPAC_Total_Charge','0')
        mol.SetProp('MOPAC_Mulliken_Charge_Sum_e',f'{total:.6f}')
        for idx,(num,element,q) in enumerate(charges):
            if num!=idx+1 or element!=mol.GetAtomWithIdx(idx).GetSymbol():
                raise RuntimeError(f'Atom mapping mismatch in {tag} atom {idx+1}')
            mol.GetAtomWithIdx(idx).SetDoubleProp('MOPAC_Mulliken_charge',q)
            cw.writerow([i,name,num,element,f'{q:.6f}'])
        Chem.CreateAtomDoublePropertyList(mol,'MOPAC_Mulliken_charge')
        writer.write(mol)
writer.close()
validated=list(Chem.SDMolSupplier(str(outdir/'mopac_PM7_Mulliken_charges.sdf'),removeHs=False))
assert len(validated)==7 and all(m is not None for m in validated)
print('Validated annotated SDF with',len(validated),'records; atom charges sum to neutral charge in every record.')
for m in validated: print(m.GetProp('_Name'),m.GetProp('MOPAC_Mulliken_Charge_Sum_e'),m.GetNumAtoms())

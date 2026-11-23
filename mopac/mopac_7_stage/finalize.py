from rdkit import Chem
from pathlib import Path
import re
stage=Path(r'C:\Users\DS\mopac_7_stage')
items=[
 ('aspirin_neutral',0),('acetaminophen_neutral',0),('benzocaine_neutral',0),('caffeine_neutral',0),
 ('aspirin_carboxylate',-1),('acetaminophen_phenolate',-1),('benzocaine_ammonium',1),
]
for name,expected_charge in items:
    mol=Chem.SDMolSupplier(str(stage/f'{name}.sdf'),removeHs=False)[0]
    out=(stage/f'{name}.out').read_text(errors='replace')
    if '* JOB ENDED NORMALLY *' not in out or 'SCF FIELD WAS ACHIEVED' not in out:
        raise RuntimeError(f'MOPAC did not finish successfully for {name}')
    mt=re.search(r'MULLIKEN POPULATIONS AND CHARGES\s+NO\.\s+ATOM\s+POPULATION\s+CHARGE\s+(.*?)(?:\n\s*\*{5,}|\Z)',out,re.S)
    if not mt: raise RuntimeError(f'Mulliken block missing: {name}')
    charges=[]
    for line in mt.group(1).splitlines():
        m=re.match(r'\s*(\d+)\s+([A-Za-z]+)\s+([-+\d.]+)\s+([-+\d.]+)',line)
        if m: charges.append((int(m.group(1)),m.group(2),float(m.group(4))))
    if len(charges)!=mol.GetNumAtoms(): raise RuntimeError(f'{name}: atom count mismatch')
    total=sum(x[2] for x in charges)
    if abs(total-expected_charge)>0.02: raise RuntimeError(f'{name}: charge sum {total}, expected {expected_charge}')
    # Replace RDKit starting geometry with MOPAC's optimized final geometry.
    arc=(stage/f'{name}.arc').read_text(errors='replace')
    section=arc.split('FINAL GEOMETRY OBTAINED',1)[1]
    xyz=[]
    for line in section.splitlines():
        m=re.match(r'\s*([A-Z][a-z]?)\s+([-+\d.]+)\s+\+?1\s+([-+\d.]+)\s+\+?1\s+([-+\d.]+)\s+\+?1\s*$',line)
        if m: xyz.append((m.group(1),float(m.group(2)),float(m.group(3)),float(m.group(4))))
    if len(xyz)!=mol.GetNumAtoms(): raise RuntimeError(f'{name}: final geometry atom count mismatch {len(xyz)}')
    conf=mol.GetConformer()
    for idx,(num,element,q) in enumerate(charges):
        atom=mol.GetAtomWithIdx(idx)
        if num!=idx+1 or element!=atom.GetSymbol() or xyz[idx][0]!=atom.GetSymbol():
            raise RuntimeError(f'{name}: atom mapping mismatch at {idx+1}')
        conf.SetAtomPosition(idx,(xyz[idx][1],xyz[idx][2],xyz[idx][3]))
        atom.SetDoubleProp('MOPAC_PM7_Mulliken_charge_e',q)
    mol.SetProp('MOPAC_Method','PM7')
    mol.SetProp('MOPAC_Charge_Model','Mulliken atomic partial charge')
    mol.SetProp('MOPAC_Total_Charge_e',str(expected_charge))
    mol.SetProp('MOPAC_Mulliken_Charge_Sum_e',f'{total:.6f}')
    mol.SetProp('Geometry','MOPAC PM7 optimized; hydrogens explicit')
    Chem.CreateAtomDoublePropertyList(mol,'MOPAC_PM7_Mulliken_charge_e')
    w=Chem.SDWriter(str(stage/f'{name}.sdf')); w.write(mol); w.close()
    check=Chem.SDMolSupplier(str(stage/f'{name}.sdf'),removeHs=False)[0]
    if check is None or check.GetNumAtoms()!=mol.GetNumAtoms() or not check.GetConformer().Is3D():
        raise RuntimeError(f'SDF validation failed: {name}')
    if abs(sum(float(a.GetProp('MOPAC_PM7_Mulliken_charge_e')) for a in check.GetAtoms())-expected_charge)>0.02:
        raise RuntimeError(f'Charge property round-trip failed: {name}')
    print(name,'atoms=',mol.GetNumAtoms(),'net=',expected_charge,'partial_charge_sum=',f'{total:.6f}')
print('All seven SDFs validated.')

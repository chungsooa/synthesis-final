from rdkit import Chem
from rdkit.Chem import AllChem
from pathlib import Path

stage=Path(r'C:\Users\DS\mopac_7_stage')
items=[
 ('aspirin_neutral','CC(=O)OC1=CC=CC=C1C(=O)O',0),
 ('acetaminophen_neutral','CC(=O)NC1=CC=C(C=C1)O',0),
 ('benzocaine_neutral','CCOC(=O)C1=CC=C(C=C1)N',0),
 ('caffeine_neutral','CN1C=NC2=C1C(=O)N(C(=O)N2C)C',0),
 ('aspirin_carboxylate','CC(=O)OC1=CC=CC=C1C(=O)[O-]',-1),
 ('acetaminophen_phenolate','CC(=O)NC1=CC=C(C=C1)[O-]',-1),
 ('benzocaine_ammonium','CCOC(=O)C1=CC=C(C=C1)[NH3+]',1),
]
for idx,(name,smi,charge) in enumerate(items,1):
    mol=Chem.MolFromSmiles(smi)
    if mol is None: raise ValueError(f'Invalid: {name}')
    mol=Chem.AddHs(mol)
    if AllChem.EmbedMolecule(mol,randomSeed=20260928+idx)!=0: raise RuntimeError('Embedding failed: '+name)
    if AllChem.MMFFHasAllMoleculeParams(mol): AllChem.MMFFOptimizeMolecule(mol)
    mol.SetProp('_Name',name)
    mol.SetProp('Input_SMILES',smi)
    mol.SetProp('Formal_Charge',str(charge))
    mol.SetProp('MOPAC_Method','PM7')
    mol.SetProp('MOPAC_Charge_Model','Mulliken atomic partial charges')
    conf=mol.GetConformer()
    # Save an initial structure for matching and final annotation.
    w=Chem.SDWriter(str(stage/f'{name}.sdf')); w.write(mol); w.close()
    lines=[f'PM7 MULLIK CHARGE={charge}',f'{name} PM7 Mulliken charge calculation','3D conformer from RDKit; explicit hydrogens']
    for atom in mol.GetAtoms():
        p=conf.GetAtomPosition(atom.GetIdx())
        lines.append(f'{atom.GetSymbol():2s} {p.x: .8f} 1 {p.y: .8f} 1 {p.z: .8f} 1')
    (stage/f'{name}.mop').write_text('\n'.join(lines)+'\n',encoding='ascii')
print('Prepared',len(items),'structures')

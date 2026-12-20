from rdkit import Chem
expected=['CC(=O)OC1=CC=CC=C1C(=O)O','CC(=O)NC1=CC=C(C=C1)O','CCOC(=O)C1=CC=C(C=C1)N','CN1C=NC2=C1C(=O)N(C(=O)N2C)C']
can=[Chem.MolToSmiles(Chem.MolFromSmiles(s),isomericSmiles=True) for s in expected]
for p in [r'C:\Users\DS\previous_three.sdf',r'C:\Users\DS\previous_charges.sdf']:
    ms=list(Chem.SDMolSupplier(p,removeHs=False))
    print(p,'records',len(ms))
    print([(m.GetProp('_Name'),Chem.MolToSmiles(Chem.RemoveHs(m),isomericSmiles=True),m.GetNumAtoms()) for m in ms])
    print('matched input:',[i+1 for i,c in enumerate(can) if any(Chem.MolToSmiles(Chem.RemoveHs(m),isomericSmiles=True)==c for m in ms)])

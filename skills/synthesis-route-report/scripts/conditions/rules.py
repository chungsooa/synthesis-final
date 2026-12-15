"""Knowledge-based reaction-condition recommender.

This is the offline default.  When the ASKCOSv2 `context_recommender` service
or Parrot are reachable, `conditions/recommend.py` queries them first and uses
this module only as a cross-check -- see `references/models.md`.

Each rule gives two or three condition sets per reaction class, ordered
best-first, with the substrate-dependent caveats that matter in practice.
Numbers are the conditions reported in the cited process/medicinal-chemistry
literature for that transformation class, not model output; the report always
labels them as `knowledge-base` so the provenance of every number is explicit.
"""

from __future__ import annotations

from typing import Any

from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")


def _c(
    reagent: str,
    catalyst: str,
    base: str,
    solvent: str,
    temperature_c: str,
    time_h: str,
    atmosphere: str = "air",
    workup: str = "",
    rationale: str = "",
) -> dict[str, Any]:
    return {
        "reagent": reagent,
        "catalyst": catalyst,
        "base": base,
        "solvent": solvent,
        "temperature_c": temperature_c,
        "time_h": time_h,
        "atmosphere": atmosphere,
        "workup": workup,
        "rationale": rationale,
    }


RULES: dict[str, dict[str, Any]] = {
    "amide_coupling": {
        "conditions": [
            _c("HATU (1.1 eq), DIPEA (3 eq)", "-", "DIPEA", "DMF", "20-25", "2-16",
               workup="aqueous NaHCO3 wash, then silica or reverse-phase",
               rationale="Uronium activation is fast and epimerisation-poor; the standard first choice."),
            _c("EDC.HCl (1.2 eq), HOBt (1.2 eq)", "-", "Et3N (2 eq)", "DCM or DMF", "0 to 25", "4-18",
               workup="dilute HCl wash removes the urea by-product",
               rationale="Cheaper than HATU and the water-soluble urea simplifies work-up; preferred on scale."),
            _c("T3P (50% in EtOAc, 1.5 eq)", "-", "pyridine (3 eq)", "EtOAc", "20-60", "1-6",
               rationale="Best option when the amine is poorly nucleophilic or the acid is hindered."),
        ],
        "notes": [
            "With more than one free NH2 the acylation is not chemoselective; protect the "
            "less reactive nitrogen or run the coupling before the amine is unmasked.",
        ],
    },
    "schotten_baumann": {
        "conditions": [
            _c("acid chloride (1.05 eq)", "-", "Et3N or DIPEA (2 eq)", "DCM or THF", "0 to 25", "0.5-2",
               workup="quench with water, separate, dry",
               rationale="Fast and essentially irreversible; the low temperature limits bis-acylation."),
            _c("acid chloride (1.05 eq)", "-", "aq. NaOH (2 eq)", "DCM/H2O biphasic", "0-10", "0.5-1",
               rationale="Classical biphasic Schotten-Baumann; the base stays in the aqueous phase."),
        ],
        "notes": [
            "Acryloyl chloride must be added last and at 0 C: the product is a Michael acceptor "
            "and will react with any remaining amine.",
        ],
    },
    "sulfonamide": {
        "conditions": [
            _c("sulfonyl chloride (1.1 eq)", "-", "pyridine (solvent or 3 eq)", "pyridine or DCM", "0 to 25", "2-12",
               rationale="Pyridine both deprotonates and catalyses through the N-sulfonylpyridinium."),
            _c("sulfonyl chloride (1.2 eq)", "-", "aq. NH3 (excess)", "THF/H2O", "0 to 25", "1-4",
               rationale="For primary sulfonamides; excess ammonia suppresses the bis-sulfonyl product."),
        ],
        "notes": ["Sulfonyl chlorides hydrolyse; keep the water content low until the amine is in."],
    },
    "snar": {
        "conditions": [
            _c("-", "-", "DIPEA (2 eq)", "n-BuOH or i-PrOH", "80-110", "4-24",
               rationale="Protic solvents stabilise the Meisenheimer intermediate; alcohols are the usual choice."),
            _c("-", "-", "K2CO3 (2 eq)", "DMF or NMP", "80-120", "2-16",
               rationale="Dipolar aprotic alternative; faster but harder to remove."),
            _c("cat. HCl or TsOH (0.1 eq)", "-", "-", "n-BuOH", "100-120", "6-24",
               rationale="Acid catalysis helps when the azine is only weakly activated."),
        ],
        "notes": [
            "Fluoride beats chloride as the leaving group here, because addition and not "
            "C-X cleavage is rate-determining.",
            "On a dichloroazine the 4-position reacts before the 2-position; running the "
            "reaction cold preserves the second chloride for a later step.",
        ],
    },
    "buchwald_hartwig": {
        "conditions": [
            _c("-", "Pd2(dba)3 (2 mol%) / BINAP (4 mol%)", "NaOtBu (1.4 eq)", "toluene", "80-100", "2-16",
               atmosphere="N2 or Ar",
               rationale="The classic system; strong alkoxide base, works for most anilines."),
            _c("-", "Pd(OAc)2 (2 mol%) / XPhos (4 mol%)", "Cs2CO3 (2 eq)", "1,4-dioxane", "90-110", "4-18",
               atmosphere="N2 or Ar",
               rationale="Milder base, tolerates esters and nitriles that NaOtBu destroys."),
        ],
        "notes": [
            "Rigorous degassing matters more than catalyst loading; oxygen kills the Pd(0).",
            "Free NH or OH groups coordinate Pd and can stall the catalytic cycle.",
        ],
    },
    "suzuki": {
        "conditions": [
            _c("boronic acid (1.2 eq)", "Pd(PPh3)4 (5 mol%)", "Na2CO3 (2 M aq., 3 eq)",
               "1,4-dioxane/H2O 4:1", "80-100", "2-12", atmosphere="N2 or Ar",
               rationale="Workhorse conditions; the aqueous base is needed to form the active boronate."),
            _c("pinacol boronate (1.3 eq)", "Pd(dppf)Cl2 (5 mol%)", "K2CO3 (3 eq)",
               "DMF/H2O 5:1", "85-100", "3-16", atmosphere="N2 or Ar",
               rationale="dppf tolerates heteroaryl halides better than PPh3."),
            _c("boronic acid (1.5 eq)", "XPhos Pd G3 (2 mol%)", "K3PO4 (3 eq)",
               "THF/H2O 4:1", "40-70", "1-6", atmosphere="N2 or Ar",
               rationale="Precatalyst system for unstable 2-heteroaryl boronates; runs cool and fast."),
        ],
        "notes": [
            "2-Pyridyl and other alpha-heteroaryl boronic acids protodeboronate quickly. If the "
            "yield is poor, swap the polarity: put the boron on the carbocycle and the halide on "
            "the heterocycle.",
        ],
    },
    "friedel_crafts_heteroaryl": {
        "conditions": [
            _c("chloroazine (1.0 eq)", "AlCl3 (1.2 eq)", "-", "1,2-dichloroethane", "20-80", "2-16",
               atmosphere="N2",
               workup="careful aqueous quench at 0 C (exothermic)",
               rationale="The Lewis acid activates the azine; the electron-rich indole C3 attacks."),
            _c("chloroazine (1.0 eq)", "-", "-", "MeCN, microwave", "120-150", "0.5-2",
               rationale="Thermal variant when the indole is sufficiently nucleophilic; avoids AlCl3 work-up."),
        ],
        "notes": [
            "C3 is intrinsically favoured over C2 in indoles; N-protection is not needed when the "
            "nitrogen is already alkylated.",
        ],
    },
    "friedel_crafts": {
        "conditions": [
            _c("acid chloride (1.1 eq)", "AlCl3 (1.2 eq)", "-", "DCM or CS2", "0 to 25", "1-6",
               atmosphere="N2",
               rationale="Stoichiometric Lewis acid is required: the ketone product complexes AlCl3."),
        ],
        "notes": ["Fails on deactivated rings; regiochemistry follows the existing substituents."],
    },
    "sonogashira": {
        "conditions": [
            _c("terminal alkyne (1.2 eq)", "Pd(PPh3)2Cl2 (3 mol%) / CuI (6 mol%)",
               "Et3N (solvent or 3 eq)", "THF or Et3N", "20-60", "2-12", atmosphere="N2 or Ar",
               rationale="Copper co-catalysis forms the acetylide in situ."),
            _c("terminal alkyne (1.5 eq)", "Pd(PPh3)4 (5 mol%), no Cu", "Cs2CO3 (2 eq)",
               "MeCN", "60-80", "4-16", atmosphere="N2 or Ar",
               rationale="Copper-free variant; avoids Glaser homocoupling of the alkyne."),
        ],
        "notes": ["Degas thoroughly: oxygen drives the Glaser diyne by-product."],
    },
    "heck": {
        "conditions": [
            _c("alkene (1.5 eq)", "Pd(OAc)2 (5 mol%) / P(o-tol)3 (10 mol%)", "Et3N (2 eq)",
               "DMF", "80-120", "4-24", atmosphere="N2 or Ar",
               rationale="Standard ligand-accelerated Heck; gives the E-alkene."),
        ],
        "notes": ["Regiochemistry on 1,2-disubstituted alkenes is substrate-controlled."],
    },
    "reductive_amination": {
        "conditions": [
            _c("NaBH(OAc)3 (1.5 eq)", "-", "AcOH (cat.)", "DCE or THF", "20-25", "2-16",
               rationale="Mild hydride source that reduces the iminium much faster than the aldehyde."),
            _c("NaBH3CN (1.2 eq)", "-", "AcOH to pH 5-6", "MeOH", "20-25", "4-18",
               rationale="Classical Borch conditions; the pH window keeps the iminium populated."),
        ],
        "notes": ["Pre-form the imine for 30-60 min before adding hydride when the ketone is hindered."],
    },
    "n_alkylation": {
        "conditions": [
            _c("alkyl halide (1.1 eq)", "-", "K2CO3 (2 eq)", "MeCN or DMF", "50-80", "4-16",
               rationale="Mild inorganic base; KI (0.1 eq) accelerates chlorides through Finkelstein exchange."),
            _c("alkyl halide (1.05 eq)", "-", "NaH (1.2 eq)", "DMF or THF", "0 to 25", "1-6",
               atmosphere="N2",
               rationale="For azole and amide N-H, where carbonate is not basic enough."),
        ],
        "notes": [
            "Over-alkylation to the tertiary amine or quaternary salt is the main failure mode; "
            "use the amine in excess or go through reductive amination instead.",
        ],
    },
    "nitro_reduction": {
        "conditions": [
            _c("H2 (1-4 bar)", "10% Pd/C (5-10 wt%)", "-", "MeOH, EtOH or EtOAc", "20-40", "1-6",
               atmosphere="H2",
               workup="filter through Celite",
               rationale="Cleanest and most atom-economical; filtration is the whole work-up."),
            _c("Fe powder (5 eq), NH4Cl (2 eq)", "-", "-", "EtOH/H2O 4:1", "70-80", "1-3",
               rationale="Chemoselective: leaves alkenes, alkynes and aryl halides untouched."),
            _c("SnCl2.2H2O (3 eq)", "-", "-", "EtOAc or EtOH", "60-70", "2-6",
               rationale="Works on substrates that poison Pd; tin removal is the drawback."),
        ],
        "notes": [
            "Hydrogenation also reduces alkenes, benzyl groups and aryl halides. With an "
            "acrylamide or a vinyl group in the molecule, use Fe/NH4Cl.",
        ],
    },
    "reduction": {
        "conditions": [
            _c("NaBH4 (1.5 eq)", "-", "-", "MeOH or EtOH", "0 to 25", "0.5-2",
               rationale="Reduces aldehydes and ketones but not esters or amides."),
            _c("LiAlH4 (2 eq)", "-", "-", "THF or Et2O", "0 to 65", "1-6", atmosphere="N2",
               workup="Fieser quench",
               rationale="Needed for amides and esters; poor functional-group tolerance."),
            _c("BH3.THF (3 eq)", "-", "-", "THF", "0 to 65", "2-12", atmosphere="N2",
               rationale="Amide to amine without touching an ester in the same molecule."),
        ],
        "notes": [],
    },
    "hydrogenation": {
        "conditions": [
            _c("H2 (1-4 bar)", "10% Pd/C (5 wt%)", "-", "MeOH or EtOAc", "20-40", "1-8",
               atmosphere="H2", rationale="Standard heterogeneous alkene reduction."),
        ],
        "notes": ["Also cleaves benzyl ethers and reduces aryl halides."],
    },
    "oxidation": {
        "conditions": [
            _c("Dess-Martin periodinane (1.2 eq)", "-", "NaHCO3 (2 eq)", "DCM", "0 to 25", "0.5-3",
               rationale="Stops cleanly at the aldehyde; mild and pH-neutral."),
            _c("(COCl)2 (1.5 eq), DMSO (3 eq)", "-", "Et3N (5 eq)", "DCM", "-78 to 25", "1-2",
               atmosphere="N2", rationale="Swern; cheap but the temperature control is strict."),
        ],
        "notes": ["Over-oxidation to the carboxylic acid is the usual failure."],
    },
    "esterification": {
        "conditions": [
            _c("MeOH (solvent)", "H2SO4 (cat.)", "-", "MeOH", "65", "4-16",
               rationale="Fischer esterification; drive the equilibrium with excess alcohol."),
            _c("TMS-diazomethane (1.2 eq)", "-", "-", "toluene/MeOH 4:1", "0 to 25", "0.5-1",
               rationale="Neutral and quantitative for acid-sensitive substrates."),
        ],
        "notes": [],
    },
    "hydrolysis": {
        "conditions": [
            _c("LiOH.H2O (3 eq)", "-", "-", "THF/MeOH/H2O 3:1:1", "20-40", "2-16",
               rationale="Mildest of the common saponifications; limits epimerisation."),
            _c("NaOH (3 eq)", "-", "-", "EtOH/H2O 3:1", "60-80", "1-6",
               rationale="Cheaper and faster when there is no stereocentre at risk."),
        ],
        "notes": [],
    },
    "aminolysis": {
        "conditions": [
            _c("amine (3-5 eq)", "-", "-", "MeOH or neat", "60-100", "8-48",
               rationale="Simplest option when the amine is cheap and volatile."),
            _c("amine (1.5 eq), AlMe3 (1.5 eq)", "-", "-", "toluene", "20-80", "2-12",
               atmosphere="N2", rationale="Weinreb amidation; required for unactivated esters."),
        ],
        "notes": [],
    },
    "cyclocondensation": {
        "conditions": [
            _c("hydrazine or amidine salt (1.1 eq)", "-", "AcOH (cat.) or NaOEt (1.1 eq)",
               "EtOH", "60-80", "2-12",
               rationale="Acid or base catalysis depending on whether the nucleophile is a salt."),
            _c("-", "-", "-", "AcOH (solvent)", "100-120", "2-8",
               rationale="Neat acetic acid at reflux for sluggish condensations."),
        ],
        "notes": [
            "With an unsymmetrical 1,3-dicarbonyl both regioisomers form; the ratio is set by "
            "the relative electrophilicity of the two carbonyls and usually needs separation.",
        ],
    },
    "cyclodehydration": {
        "conditions": [
            _c("POCl3 (3 eq)", "-", "-", "MeCN or neat", "80-110", "2-8", atmosphere="N2",
               workup="careful quench onto ice",
               rationale="Strong dehydrating agent; the standard oxadiazole closure."),
            _c("Burgess reagent (1.5 eq)", "-", "-", "THF", "60-80", "1-4",
               rationale="Neutral alternative for base-sensitive substrates."),
        ],
        "notes": [],
    },
    "claisen": {
        "conditions": [
            _c("ester (1.2 eq)", "-", "NaOEt (1.2 eq) or NaH (1.2 eq)", "EtOH or THF", "0 to 80", "2-12",
               atmosphere="N2",
               rationale="The thermodynamic sink is the stabilised 1,3-diketone enolate."),
        ],
        "notes": ["Use the ester in excess to suppress self-condensation of the ketone."],
    },
    "knoevenagel": {
        "conditions": [
            _c("-", "-", "piperidine (0.2 eq) / AcOH (0.2 eq)", "toluene or EtOH", "80-110", "2-12",
               workup="Dean-Stark removal of water",
               rationale="Classic amine/acid co-catalysis through the iminium."),
        ],
        "notes": [],
    },
    "cuaac": {
        "conditions": [
            _c("azide (1.1 eq)", "CuSO4.5H2O (5 mol%) / sodium ascorbate (10 mol%)", "-",
               "tBuOH/H2O 1:1", "20-40", "1-12",
               rationale="Ascorbate generates Cu(I) in situ; 1,4-regiospecific and near-quantitative."),
        ],
        "notes": ["Organic azides are energetic; do not isolate low-molecular-weight ones."],
    },
    "williamson": {
        "conditions": [
            _c("alkyl halide (1.2 eq)", "-", "K2CO3 (2 eq)", "DMF or MeCN", "50-80", "4-16",
               rationale="Mild enough for phenols; add KI for chlorides."),
            _c("alkyl halide (1.1 eq)", "-", "NaH (1.2 eq)", "THF or DMF", "0 to 25", "1-6",
               atmosphere="N2", rationale="For aliphatic alcohols, which carbonate cannot deprotonate."),
        ],
        "notes": ["E2 elimination competes with secondary and hindered halides."],
    },
    "mitsunobu": {
        "conditions": [
            _c("DIAD (1.3 eq), PPh3 (1.3 eq)", "-", "-", "THF", "0 to 25", "2-16", atmosphere="N2",
               rationale="Inverts the alcohol stereocentre; the acid partner must have pKa below ~13."),
        ],
        "notes": ["Removing triphenylphosphine oxide is the practical bottleneck."],
    },
    "c_o_coupling": {
        "conditions": [
            _c("-", "CuI (10 mol%) / 1,10-phenanthroline (20 mol%)", "Cs2CO3 (2 eq)",
               "1,4-dioxane or DMF", "100-120", "12-24", atmosphere="N2",
               rationale="Ullmann-type; cheaper than Pd for simple phenols."),
            _c("-", "Pd2(dba)3 (2 mol%) / tBuXPhos (4 mol%)", "K3PO4 (2 eq)", "toluene", "90-110", "4-16",
               atmosphere="N2", rationale="Pd system for hindered or electron-rich partners."),
        ],
        "notes": [],
    },
    "n_arylation": {
        "conditions": [
            _c("-", "CuI (10 mol%) / trans-N,N'-dimethylcyclohexane-1,2-diamine (20 mol%)",
               "K3PO4 (2 eq)", "1,4-dioxane", "100-120", "12-24", atmosphere="N2",
               rationale="Goldberg-type azole arylation."),
            _c("-", "-", "K2CO3 (2 eq)", "DMSO or NMP", "100-140", "6-24",
               rationale="Plain SNAr when the aryl halide is activated."),
        ],
        "notes": ["N1 vs N2/N4 regiochemistry usually has to be settled by chromatography."],
    },
    "protection": {
        "conditions": [
            _c("Boc2O (1.1 eq)", "-", "Et3N or NaHCO3 (1.5 eq)", "DCM, THF or dioxane/H2O", "0 to 25", "1-6",
               rationale="Near-quantitative; DMAP (0.1 eq) if the amine is hindered."),
        ],
        "notes": [],
    },
    "deprotection": {
        "conditions": [
            _c("TFA (20-50% v/v)", "-", "-", "DCM", "0 to 25", "0.5-3",
               workup="concentrate, then free-base with aq. NaHCO3",
               rationale="Boc removal; scavenger (TIPS, 2.5%) if the cation can alkylate the substrate."),
            _c("HCl (4 M in dioxane, 5 eq)", "-", "-", "dioxane or EtOAc", "0 to 25", "1-4",
               rationale="Gives the hydrochloride salt directly, often easier to isolate."),
            _c("BBr3 (3 eq)", "-", "-", "DCM", "-78 to 25", "2-12", atmosphere="N2",
               rationale="Aryl methyl ether cleavage; strongly Lewis acidic, quench cold."),
        ],
        "notes": [],
    },
    "halogenation": {
        "conditions": [
            _c("NBS (1.05 eq)", "-", "-", "DMF or MeCN", "0 to 25", "1-6",
               rationale="Electrophilic bromination of electron-rich arenes; mild and selective."),
        ],
        "notes": ["Regiochemistry is dictated by the ring's substituents."],
    },
    "azide_reduction": {
        "conditions": [
            _c("PPh3 (1.2 eq), then H2O", "-", "-", "THF/H2O", "20-50", "4-16",
               rationale="Staudinger; avoids the hydrogenolysis conditions."),
            _c("H2 (1 bar)", "10% Pd/C", "-", "MeOH", "20-25", "1-4", atmosphere="H2",
               rationale="Faster when no other reducible group is present."),
        ],
        "notes": ["Treat low-molecular-weight azides as energetic materials."],
    },
    "nitrile_hydrolysis": {
        "conditions": [
            _c("NaOH (4 eq)", "-", "-", "EtOH/H2O 1:1", "80-100", "4-16",
               rationale="Basic hydrolysis through the amide; forcing conditions needed."),
            _c("H2SO4 (50% aq.)", "-", "-", "H2O", "100-120", "4-12",
               rationale="Acidic route; choose by what else is in the molecule."),
        ],
        "notes": ["The reaction often stalls at the primary amide; monitor by LC-MS."],
    },
    "urea": {
        "conditions": [
            _c("isocyanate (1.05 eq)", "-", "-", "DCM or THF", "0 to 25", "1-6",
               rationale="Addition is spontaneous; no base needed."),
            _c("CDI (1.2 eq), then second amine", "-", "Et3N (2 eq)", "THF or MeCN", "20-60", "4-16",
               rationale="Two-step alternative when the isocyanate is not available."),
        ],
        "notes": [],
    },
    "hydrazine": {
        "conditions": [
            _c("hydrazine hydrate (2 eq)", "-", "-", "EtOH", "60-80", "2-12",
               rationale="SNAr displacement or reduction of the diazonium; often simply purchased."),
        ],
        "notes": ["Hydrazine is a suspected carcinogen; handle in a fume hood."],
    },
}

# ----------------------------------------------------------------------
# Substrate-aware adjustments
# ----------------------------------------------------------------------
_ALERTS = [
    ("C=CC(=O)N", "Michael acceptor (acrylamide) present: avoid nucleophilic amines, "
                  "strong base and catalytic hydrogenation after this point."),
    ("[CX3](=O)[OX2H1]", "Free carboxylic acid: it will consume amine base and can poison Pd."),
    ("[NX3;H2][cX3]", "Free aniline NH2: competes in acylations and coordinates Pd."),
    ("[OX2H][cX3]", "Free phenol: deprotonated under basic coupling conditions; consider protection."),
    ("[N+](=O)[O-]", "Nitro group: reduced by H2/Pd; use Fe/NH4Cl if it must survive."),
    ("[F,Cl,Br,I][cX3]", "Aryl halide: can be hydrodehalogenated under hydrogenation."),
    ("[SX2H]", "Free thiol: poisons palladium catalysts."),
    ("B(O)O", "Boronic acid: protodeboronates in hot aqueous base, especially alpha to a ring N."),
]


def _compiled_alerts() -> list[tuple[Chem.Mol, str]]:
    out = []
    for smarts, msg in _ALERTS:
        patt = Chem.MolFromSmarts(smarts)
        if patt is not None:
            out.append((patt, msg))
    return out


def substrate_alerts(smiles_list: list[str]) -> list[str]:
    """Functional-group warnings for the molecules involved in one step."""
    found: list[str] = []
    alerts = _compiled_alerts()
    for smi in smiles_list:
        mol = Chem.MolFromSmiles(smi)
        if mol is None:
            continue
        for patt, msg in alerts:
            if mol.HasSubstructMatch(patt) and msg not in found:
                found.append(msg)
    return found


def recommend(rxn_class: str, reactants: list[str] | None = None,
              product: str | None = None) -> dict[str, Any]:
    """Return ranked condition sets plus substrate-specific warnings."""
    rule = RULES.get(rxn_class)
    mols = list(reactants or []) + ([product] if product else [])
    alerts = substrate_alerts(mols)
    if rule is None:
        return {
            "source": "knowledge-base",
            "rxn_class": rxn_class,
            "conditions": [],
            "notes": [f"No curated rule for reaction class {rxn_class!r}."],
            "alerts": alerts,
            "covered": False,
        }
    return {
        "source": "knowledge-base",
        "rxn_class": rxn_class,
        "conditions": rule["conditions"],
        "notes": list(rule["notes"]),
        "alerts": alerts,
        "covered": True,
    }


def coverage() -> dict[str, Any]:
    return {"n_rules": len(RULES), "classes": sorted(RULES)}


if __name__ == "__main__":  # pragma: no cover
    import json

    print(json.dumps(coverage(), indent=2))
    print(json.dumps(
        recommend("snar", ["Clc1nccc(-c2cccnc2)n1", "Cc1ccc(N)cc1N"],
                  "Cc1ccc(N)cc1Nc1nccc(-c2cccnc2)n1"),
        indent=2,
    ))

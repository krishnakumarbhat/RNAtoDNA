# RNAtoDNA

A small web app that turns an RNA structure (PDB file) into the matching DNA structure.

1. The residues A, C, G and U become DA, DC, DG and DT.
2. The oxygen O2' and its hydrogen are removed.
3. In uracil the hydrogen H5 becomes C7, the methyl carbon of thymine.

Only names and atoms change. No coordinate moves, so C7 sits where the hydrogen was, about 1.1 Å from C5 instead of 1.5 Å. Run an energy minimization before you use the structure. Modified residues and `HETATM` lines are copied unchanged.

## Run it

```bash
git clone https://github.com/krishnakumarbhat/RNAtoDNA
cd RNAtoDNA
pip install -r requirements.txt
python main.py
```

Open `http://127.0.0.1:5000`, create an account and upload a `.pdb` file. The accounts are in `instance/database.db` on your computer; this file is not part of the repository. Set `SECRET_KEY` if users should stay logged in after a restart.

## Tests

```bash
pip install pytest
pytest
```

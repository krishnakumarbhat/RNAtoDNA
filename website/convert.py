"""Turn the atoms of an RNA structure in PDB format into DNA."""

RNA_TO_DNA = {"A": " DA", "C": " DC", "G": " DG", "U": " DT"}


def rna_to_dna(lines: list[str]) -> list[str]:
    """Rename the residues, drop the 2' oxygen and mark the methyl carbon of thymine.

    PDB columns count from 1: atom name 13-16, residue name 18-20, element 77-78.
    """
    result = []
    for line in lines:
        if line.startswith("ATOM"):
            residue = line[17:20].strip()
            atom = line[13:16].strip()
            if atom == "O2'":
                continue
            if residue in RNA_TO_DNA:
                line = line[:17] + RNA_TO_DNA[residue] + line[20:]
            # Only uracil gets a methyl group. Cytosine keeps its hydrogen H5.
            if residue == "U" and atom == "H5":
                line = line[:12] + " C7 " + line[16:]
                if len(line.rstrip("\n")) >= 78:
                    line = line[:76] + " C" + line[78:]
        result.append(line)
    return result

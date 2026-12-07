from pathlib import Path
from collections import defaultdict, Counter
import re

labels_dir = Path( "/path/to/brats_nnunet_work/raw/Dataset501_BraTS2024PT/labelsTr")

case_ids = []

for p in labels_dir.glob("*.nii.gz"):
    case_id = p.name.removesuffix(".nii.gz")
    case_ids.append(case_id)

case_ids.sort()

patients = defaultdict(list)
unmatched = []

for case_id in case_ids:
    match = re.fullmatch(r"(.+)[_-](\d{3})", case_id)

    if match is None:
        unmatched.append(case_id)
        continue

    patient_id = match.group(1)
    patients[patient_id].append(case_id)

print("Total cases:", len(case_ids))
print("Unique patients:", len(patients))
print("Unmatched case IDs:", len(unmatched))

if unmatched:
    print("Unmatched examples:", unmatched[:10])
    raise RuntimeError("Check naming before splitting")

assert len(case_ids) == 1621
assert sum(map(len, patients.values())) == len(case_ids)

counts = Counter(len(cases) for cases in patients.values())

print("Scans per patient:")

for n_scans in sorted(counts):
    n_patients = counts[n_scans]
    print(n_scans, "scan(s):", n_patients, "patients")

multiple = {}

for patient in patients:
    cases = patients[patient]

    if len(cases) > 1:
        multiple[patient] = cases

print("\nPatients with multiple scans:", len(multiple))

print("\nExamples:")
for patient, cases in list(sorted(multiple.items()))[:5]:
    print(patient, ":", cases)

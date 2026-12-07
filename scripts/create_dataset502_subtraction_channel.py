from pathlib import Path
import nibabel as nib
import numpy as np

base = Path.home() / "brats_nnunet_work"
images_dir = base / "raw/Dataset502_BraTS2024PT_Sub/imagesTr"

t1n_files = sorted(images_dir.glob("*_0000.nii.gz"))

print("Found T1n files:", len(t1n_files))

created = 0
skipped = 0

for t1n_path in t1n_files:
    case_id = t1n_path.name.replace("_0000.nii.gz", "")
    t1c_path = images_dir / f"{case_id}_0001.nii.gz"
    out_path = images_dir / f"{case_id}_0004.nii.gz"

    if out_path.exists():
        skipped += 1
        continue

    if not t1c_path.exists():
        print(f"Missing T1c for {case_id}")
        continue

    t1n_img = nib.load(str(t1n_path))
    t1c_img = nib.load(str(t1c_path))

    if t1n_img.shape != t1c_img.shape:
        print(f"Shape mismatch for {case_id}")
        continue

    if not np.allclose(t1n_img.affine, t1c_img.affine, rtol=0, atol=1e-4):
        print(f"Affine mismatch for {case_id}")
        continue

    t1n = t1n_img.get_fdata(dtype=np.float32)
    t1c = t1c_img.get_fdata(dtype=np.float32)

    if not np.isfinite(t1n).all() or not np.isfinite(t1c).all():
        print(f"Non-finite values in {case_id}")
        continue

    sub = (t1c - t1n).astype(np.float32)

    header = t1c_img.header.copy()
    header.set_data_dtype(np.float32)

    sub_img = nib.Nifti1Image(sub, t1c_img.affine, header)
    nib.save(sub_img, str(out_path))

    created += 1

    if created % 100 == 0:
        print(f"Created {created} subtraction channels so far...")

print()
print("DONE")
print("Created:", created)
print("Skipped existing:", skipped)

all_sub = list(images_dir.glob("*_0004.nii.gz"))
print("Total _0004 files now present:", len(all_sub))



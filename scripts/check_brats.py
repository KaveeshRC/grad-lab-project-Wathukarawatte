from pathlib import Path

source = Path("/path/to/data/train")

required_suffixes = [
    "t1n.nii.gz",
    "t1c.nii.gz",
    "t2w.nii.gz",
    "t2f.nii.gz",
    "seg.nii.gz",
]

cases = []

for p in source.iterdir():
    if p.is_dir():
        cases.append(p)

cases.sort()

print(f"Found {len(cases)} case directories.\n")

missing_cases = []

for case_dir in cases:
    case = case_dir.name

    missing = []

    for suffix in required_suffixes:
        expected = case_dir / f"{case}-{suffix}"

        if not expected.exists():
            missing.append(str(expected))

    if missing:
        missing_cases.append((case, missing))


if not missing_cases:
    print("SUCCESS")
    print("Every case contains:")
    print("  t1n")
    print("  t1c")
    print("  t2w")
    print("  t2f")
    print("  seg")
else:
    print(f"WARNING: {len(missing_cases)} cases have missing files.")

    for case, missing in missing_cases[:20]:
        print(f"\n{case}:")
        for filename in missing:
            print(f"  Missing: {filename}")

    if len(missing_cases) > 20:
        print("\nOnly first 20 problematic cases shown.")

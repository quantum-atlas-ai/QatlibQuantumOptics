"""Print candidate identities. Only admitted, versioned papers may be downloaded."""
import argparse
from check import load, require
from check_work_identities import candidates

p = argparse.ArgumentParser(description=__doc__)
mode = p.add_mutually_exclusive_group(required=True)
mode.add_argument("--check", action="store_true")
mode.add_argument("--list", action="store_true")
mode.add_argument("--download", metavar="DIR")
p.add_argument("--batch", type=int)
args = p.parse_args()
items = [r for r in candidates() if args.batch is None or int(r["batch"]) == args.batch]
require(items, "no candidate batch selected")
if args.list:
    for r in items:
        print(r["batch"], r["field"], r["ordinal"], r["qatlas_id"], r["arxiv"], r["title"], sep="\t")
elif args.download:
    require(not load("workflow/admitted.json")["papers"], "install verified acquisition for the first admission")
    print("No admitted editions. No files or network requests.")
else:
    print(len(items), "candidate identities checked")

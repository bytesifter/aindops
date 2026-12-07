import subprocess, sys, collections, zipfile, pathlib, time

repo = pathlib.Path('.')
execute = '--execute' in sys.argv
out = subprocess.check_output(['git','-C','.', 'ls-files', '--', 'dev-notes'], text=True, encoding='utf-8')
files = [p for p in out.splitlines() if p]
byroot = collections.defaultdict(lambda: collections.defaultdict(list))
for p in files:
    if '/runs/' not in p:
        continue
    idx = p.find('/runs/')
    root = p[:idx]
    seg = p[idx+6:].split('/')[0]
    byroot[root][seg].append(p)

kept_dirs = kept_bytes = arch_dirs = arch_bytes = 0
zips = 0
for root, dirs in sorted(byroot.items()):
    names = sorted(dirs)
    keep = names[-3:]
    arch = names[:-3]
    kept_dirs += len(keep)
    kept_bytes += sum(pathlib.Path(p).stat().st_size for n in keep for p in dirs[n])
    arch_dirs += len(arch)
    if not arch:
        continue
    zips += 1
    zpath = pathlib.Path(root) / 'runs' / 'archive.zip'
    if execute:
        with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for n in arch:
                for p in dirs[n]:
                    rel = p[p.find('/runs/')+6:]
                    zi = zipfile.ZipInfo(rel, date_time=(2026,12,5,0,0,0))
                    zi.compress_type = zipfile.ZIP_DEFLATED
                    zi.external_attr = 0o644 << 16
                    z.writestr(zi, pathlib.Path(p).read_bytes())
        arch_bytes += zpath.stat().st_size
        with zipfile.ZipFile(zpath) as z:
            assert z.testzip() is None
    else:
        arch_bytes += 0
print('roots', len(byroot), 'kept_dirs', kept_dirs, 'kept_bytes', kept_bytes,
      'arch_dirs', arch_dirs, 'zips', zips, 'zip_bytes', arch_bytes,
      'projected', kept_bytes + arch_bytes)
if execute:
    for root, dirs in sorted(byroot.items()):
        arch = sorted(dirs)[:-3]
        if not arch:
            continue
        subprocess.run(['git','-C','.', 'rm','-r','--quiet', *[f'{root}/runs/{n}' for n in arch]], check=True)
    print('git rm done')

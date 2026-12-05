import hashlib,json,pathlib,subprocess,sys
def main():
    dist=pathlib.Path(sys.argv[1])
    iso=dist/'FrameOS-Production-V2-Part24-amd64.iso'
    qa=json.loads((dist/'qa-report.json').read_text())
    if qa['required_files']!='PASS' or qa['boot_catalog']!='PASS':raise SystemExit('QA failed')
    digest=hashlib.sha256()
    with iso.open('rb') as stream:
        for chunk in iter(lambda:stream.read(8*1024*1024),b''):digest.update(chunk)
    checksum=digest.hexdigest()
    if checksum!= (dist/'SHA256SUMS').read_text().split()[0]:raise SystemExit('Checksum mismatch')
    gates=json.loads(pathlib.Path('production/config/release-gates.json').read_text())
    data={'name':'FrameOS Production V2 RC1','part':24,'channel':'rc1','stable_release':False,'commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'iso':iso.name,'bytes':iso.stat().st_size,'sha256':checksum,'package_count':len((dist/'package-manifest.txt').read_text().splitlines()),'qa':qa,'runtime_gates':{g:'NOT TESTED' for g in gates['gates']}}
    (dist/'release-manifest.json').write_text(json.dumps(data,indent=2)+'\n')
    (dist/'RELEASE-NOTES.md').write_text(pathlib.Path('production/RELEASE-RC1.md').read_text())
if __name__=='__main__':main()

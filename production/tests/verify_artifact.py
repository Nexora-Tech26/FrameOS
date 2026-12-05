"""Verify the final ISO structure without claiming it boots."""
import pathlib,subprocess,sys,json
def run(*args):
    return subprocess.check_output(args,stderr=subprocess.STDOUT,text=True)
def main():
    dist=pathlib.Path(sys.argv[1]);isos=list(dist.glob('FrameOS-Production-V2-Part23-amd64.iso'))
    if len(isos)!=1:raise SystemExit('Expected exactly one Part23 image')
    iso=isos[0]
    listing=run('xorriso','-indev',str(iso),'-find','/','-type','f','-exec','lsdl','--')
    required=['/casper/vmlinuz','/casper/initrd','/casper/filesystem.squashfs','/casper/filesystem.manifest','/casper/filesystem.size','/boot/grub/grub.cfg','/.disk/info']
    for path in required:
        if path not in listing:raise SystemExit('Missing ISO member: '+path)
    boot=(dist/'boot-report.txt').read_text()
    if not all(x in boot for x in ('BIOS','UEFI')):raise SystemExit('Missing BIOS or UEFI boot catalog')
    result={'iso':iso.name,'bytes':iso.stat().st_size,'required_files':'PASS','boot_catalog':'PASS','runtime':'NOT TESTED','physical_hardware':'NOT TESTED','installation':'NOT TESTED'}
    (dist/'qa-report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()

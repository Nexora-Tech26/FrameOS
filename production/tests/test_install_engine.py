import ast,pathlib,sys,tempfile,unittest
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'build'))
from install_verify_core import validate,fstab_mounts,local_users
class InstallEngine(unittest.TestCase):
 def test_target(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)
   self.assertFalse(all(validate(p,False).values()))
   for name,content in {'etc/os-release':'NAME=FrameOS','etc/fstab':'UUID=x / ext4 defaults 0 1\nUUID=y /boot/efi vfat defaults 0 2','etc/passwd':'test:x:1000:1000::/home/test:/bin/bash','boot/vmlinuz-test':'kernel','boot/initrd.img-test':'initrd','boot/grub/grub.cfg':'menuentry test {}','boot/efi/EFI/BOOT/BOOTX64.EFI':'loader'}.items():
    f=p/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(content)
   checks=validate(p,True)
   for name,ok in checks.items():
    with self.subTest(check=name):self.assertTrue(ok,name)
   loader=p/'boot/efi/EFI/BOOT/BOOTX64.EFI'
   lower=loader.with_name('bootx64.efi')
   loader.rename(lower)
   self.assertTrue(validate(p,True)['EFI loader present'])
   lower.write_bytes(b'')
   self.assertFalse(validate(p,True)['EFI loader present'])
   lower.unlink()
   self.assertFalse(validate(p,True)['EFI loader present'])
   (p/'boot/initrd.img-test').unlink()
   self.assertFalse(validate(p,True)['Kernel and initramfs pair'])
 def test_parsing(self):
  self.assertEqual(fstab_mounts('# comment\nUUID=x / ext4 defaults 0 1'),{'/'})
  self.assertEqual(local_users('frameos:x:1000:1000::/home/frameos:/bin/bash'),[])
 def test_sequence(self):
  s=(R/'build/installer/settings.conf').read_text()
  self.assertIn('bootloader, shellprocess@verify, umount',s)
  for n in ('install-verify.py','install_verify_core.py','framesetup.py'):ast.parse((R/'build'/n).read_text())
if __name__=='__main__':unittest.main()

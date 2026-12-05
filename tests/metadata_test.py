"""Source metadata consistency; real compiled packages are audited separately."""
import pathlib,plistlib,unittest
R=pathlib.Path(__file__).resolve().parents[1]
class Metadata(unittest.TestCase):
 def test_entry_and_bundle(self):
  entry=plistlib.loads((R/'packaging/PreferenceLoader.plist').read_bytes())['entry']
  info=plistlib.loads((R/'prefs/Info.plist').read_bytes())
  version=dict(line.split(': ',1) for line in (R/'control').read_text().splitlines() if ': ' in line)['Version']
  self.assertEqual(version,'0.1.3')
  self.assertEqual(info['CFBundleVersion'],version)
  self.assertEqual(info['CFBundleShortVersionString'],version)
  self.assertTrue(entry['isController'])
  self.assertEqual(entry['bundle'],info['CFBundleExecutable'])
  self.assertEqual(entry['detail'],info['NSPrincipalClass'])
  root=plistlib.loads((R/'prefs/Root.plist').read_bytes())
  switch=next(x for x in root['items'] if x['cell']=='PSSwitchCell')
  self.assertTrue(switch['default'])
if __name__=='__main__':unittest.main()

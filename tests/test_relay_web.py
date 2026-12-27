import unittest
from app import app, RELAY

class RelaySite(unittest.TestCase):
    def test_legacy(self):
        c=app.test_client()
        for path in ('/relay','/relay/support','/relay/privacy','/en/menuly','/en/vitwo'):
            self.assertEqual(c.get(path).status_code,200,path)
        self.assertEqual(c.head('/relay').status_code,200)

    def test_languages(self):
        c=app.test_client()
        self.assertEqual(len(RELAY),9)
        for lang,copy in RELAY.items():
            for suffix in ('','/support','/privacy'):
                r=c.get('/'+lang+'/relay'+suffix)
                self.assertEqual(r.status_code,200)
                self.assertIn('lang="'+copy['tag']+'"',r.get_data(as_text=True))
                if suffix!='/privacy':
                    for archive in (b'Relay-Windows-x64.zip',b'Relay-Mac.zip'):
                        self.assertIn(archive,r.data)
                else:
                    self.assertEqual(len(copy['policy']),4)
            for mode in ('Controller','Keyboard','Trackpad'):
                with c.get('/src/relay/'+lang+'-'+mode+'.jpg') as r:
                    self.assertEqual(r.status_code,200)

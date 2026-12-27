from video_yaz import *
from tempfile import TemporaryDirectory
from unittest.mock import Mock
import unittest
class Direct(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file=Path(tmp.name)/'example.mp4'
        self.file.write_bytes(b'0000ftyp'+bytes(100000))
        self.ro,self.rw=Mock(),Mock()
        self.meta=dict(id='id',parents=['folder'],name=self.file.name,size=self.file.stat().st_size,
               sha256Checksum=hashlib.sha256(self.file.read_bytes()).hexdigest(),trashed=False,mimeType='video/mp4')
        self.ro.get.return_value.json.return_value={'files':[self.meta]}
        self.rw.get.return_value.json.return_value={'storageQuota':{'limit':'5000000000','usage':'0'}}
        self.rw.post.return_value.headers={'Location':'https://www.googleapis.com/upload/drive/v3/files?upload_id=test'}
        self.rw.put.return_value.status_code=200
        self.rw.put.return_value.json.return_value=self.meta
    def upload(self):
        return save(self.ro,self.rw,'folder',self.file,self.file.name)
    def test_success(self):
        self.ro.get.return_value.json.side_effect=[{'files':[]},{'files': [self.meta]}]
        self.assertEqual(self.upload(),self.meta['sha256Checksum'])
        self.rw.put.assert_called_once()
    def test_duplicate(self):
        self.upload()
        self.rw.post.assert_not_called()
    def test_corrupt(self):
        self.meta['sha256Checksum']='bad'
        self.assertRaises(ArchiveError,self.upload)
        self.rw.post.assert_not_called()
    def test_conflict(self):
        self.ro.get.return_value.json.return_value={'files':[self.meta]*2}
        self.assertRaises(ArchiveError,self.upload)
    def test_quota(self):
        self.ro.get.return_value.json.return_value={'files':[]}
        self.rw.get.return_value.json.return_value={'storageQuota':{'limit':'1400000000','usage':'0'}}
        self.assertRaises(ArchiveError,self.upload)
        self.rw.post.assert_not_called()
    def test_bad_readback(self):
        self.ro.get.return_value.json.return_value={'files':[]}
        self.assertRaises(ArchiveError,self.upload)
if __name__=='__main__':unittest.main()

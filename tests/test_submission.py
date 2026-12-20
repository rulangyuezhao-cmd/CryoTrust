import csv
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image

from evaluate import metrics
from rank import points, run, score


class SubmissionTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        m = np.zeros((96, 128), dtype=np.uint8)
        m[12:70, 32:96] = 2
        m[70:75, 32:96] = 1
        m[75:, 32:96] = 4
        self.image = ((m == 2) * 170 + (m == 1) * 210).astype('uint8')
        self.masks = [m, np.roll(m, 2, 0), np.roll(m, 3, 1), m.copy()]
        self.masks[-1][47:70, 35:90] = 4

    def test_permutation_and_leakage(self):
        rows = score(self.image, self.masks)
        self.assertEqual(rows[-1]['label'], 'D')
        flip = score(self.image, self.masks[::-1])
        np.testing.assert_allclose([r['score'] for r in rows], [r['score'] for r in flip])
        np.testing.assert_allclose(points([1,1,1,1], 50), 0)

    def test_ties_and_missing_vacuum(self):
        rows = score(self.image, self.masks[:1] * 4)
        self.assertEqual([r['rank'] for r in rows], [1]*4)
        with self.assertRaises(ValueError):
            score(self.image, self.masks[:3] + [np.zeros_like(self.image)])

    def test_archive_matches_directory_without_key(self):
        root = self.root
        (root/'data.csv').write_text('image_id,image,label_A,label_B,label_C,label_D\nx,img,A,B,C,D\n')
        for k, pixels in zip(['img', *'ABCD'], [self.image, *self.masks]):
            Image.fromarray(pixels).save(root/k, format='TIFF')
        run(root, root/'plain')
        with ZipFile(root/'data.zip','w') as z:
            for k in ['img', *'ABCD']:
                z.write(root/k, k)
        run(root, root/'zip')
        for filename in ('ranking.csv', 'priority.csv'):
            self.assertEqual((root/'plain'/filename).read_bytes(), (root/'zip'/filename).read_bytes())
        with self.assertRaises(FileExistsError):
            run(root, root/'plain')

    def test_partial_invalid_and_tied_results(self):
        k, r = self.root/'key', self.root/'rows'
        key = 'image_id,A,B,C,D\nx,proofread,p,p,p\n'
        k.write_text(key)
        r.write_text('image_id,label,score\nx,A,1\nx,B,1\nx,C,0\nx,D,0\n')
        self.assertEqual(metrics(r,k), (0,1,1,1))
        for extra in ['x,p,p,p,proofread\n', 'y,p,p,p,proofread\n']:
            k.write_text(key + extra)
            with self.assertRaises(ValueError):
                metrics(r,k)
        k.write_text(key)
        r.write_text(r.read_text().replace('A,1','A,nan'))
        with self.assertRaises(ValueError):
            metrics(r,k)

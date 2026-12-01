import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook

from core import Alignment
from tunnel_designer import alignment_preview, from_active_alignment


class AlignmentFileImportTest(unittest.TestCase):
    def test_csv_supplied_stations_and_heights_become_the_design(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'alignment.csv'
            path.write_text('id,e,n,h,chainage\nSOP 01,100,200,51,2.393\nSOP 02,100,210,52,14.348\n')
            axis = Alignment.read(path)
        design, recalculated = from_active_alignment(axis)
        preview = alignment_preview(design)
        self.assertFalse(recalculated)
        self.assertEqual(preview['vertical'], [[2.393, 51.0], [14.348, 52.0]])
        self.assertAlmostEqual(preview['end'], 14.348)
        self.assertEqual(preview['alignment_labels'][1], {'id': 'SOP 02', 'point': [100., 210., 52.]})

    def test_excel_detects_headers_after_blank_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'alignment.xlsx'
            workbook = Workbook()
            workbook.active.append([None])
            workbook.active.append(['ID', 'Easting', 'Northing', 'Height', 'Chainage'])
            workbook.active.append(['A', 100, 200, 51, 12])
            workbook.active.append(['B', 103, 204, 52, 20])
            workbook.save(path)
            axis = Alignment.read(path, fallback_radius=4)
        self.assertEqual(axis.a.tolist(), [[12, 100, 200, 51, 4], [20, 103, 204, 52, 4]])
        self.assertEqual(axis.point_ids, ['A', 'B'])

    def test_headerless_coordinates_use_horizontal_distance(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'alignment.csv'
            path.write_text('SOP 01,100,200,51\nSOP 02,103,204,61\n')
            axis = Alignment.read(path)
        self.assertEqual(axis.a[:, 0].tolist(), [0, 5])

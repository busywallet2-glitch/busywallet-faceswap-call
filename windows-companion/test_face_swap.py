"""Small deterministic tests for the local image-processing primitives."""
import base64
import unittest

import cv2
import numpy as np

from face_swap import decode_image, warp_triangle


class ImageDecodeTests(unittest.TestCase):
    def jpeg_data_url(self, image):
        ok, encoded = cv2.imencode(".jpg", image)
        self.assertTrue(ok)
        return "data:image/jpeg;base64," + base64.b64encode(encoded).decode("ascii")

    def test_decodes_data_url(self):
        source = np.full((64, 96, 3), 90, dtype=np.uint8)
        decoded = decode_image(self.jpeg_data_url(source))
        self.assertEqual(decoded.shape, source.shape)

    def test_downscales_oversized_image(self):
        source = np.full((700, 1400, 3), 120, dtype=np.uint8)
        decoded = decode_image(self.jpeg_data_url(source))
        self.assertLessEqual(max(decoded.shape[:2]), 1280)

    def test_rejects_non_image_payload(self):
        with self.assertRaises((ValueError, cv2.error)):
            decode_image("not-an-image")

    def test_rejects_missing_image(self):
        with self.assertRaises(ValueError):
            decode_image(None)


class TriangleWarpTests(unittest.TestCase):
    def test_triangle_warp_changes_destination_inside_triangle(self):
        source = np.zeros((48, 48, 3), dtype=np.uint8)
        source[:] = (20, 120, 220)
        destination = np.zeros_like(source)
        triangle = np.float32([[5, 5], [40, 7], [20, 42]])
        warp_triangle(source, destination, triangle, triangle)
        self.assertGreater(int(destination.sum()), 0)
        self.assertEqual(tuple(destination[20, 20]), (20, 120, 220))


if __name__ == "__main__":
    unittest.main()

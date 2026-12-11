import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
STRIDE = 4
FOV = 55
EDGE_RATIO = 1.05
RGB_PATH = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
                     [0, 1, 1], [0, 0, 1], [1, 0, 1], [1, 1, 1]], np.float32)


def decode_depth(image):
    rgb = np.asarray(image.convert('RGB'), dtype=np.float32) / 255
    best = np.full(rgb.shape[:2], np.inf, np.float32)
    position = np.zeros_like(best)
    for i, (start, end) in enumerate(zip(RGB_PATH, RGB_PATH[1:])):
        axis = end - start
        delta = rgb - start
        along = np.clip(delta @ axis, 0, 1)
        distance = np.sum((delta - along[..., None] * axis) ** 2, axis=2)
        nearer = distance < best
        best[nearer] = distance[nearer]
        position[nearer] = (i + along[nearer]) / 7
    valid = (best <= .28 ** 2) & (position < .992)
    metres = np.full_like(best, np.nan)
    metres[valid] = 10 * ((1 - position[valid]) ** -.5 - 1)
    return metres


def build():
    names = ('color.jpg', 'depth.png', 'normals.png')
    color, depth, normals = [Image.open(ROOT / name) for name in names]
    if color.size != depth.size or color.size != normals.size:
        raise SystemExit(f'STOP: image sizes differ: {color.size}, {depth.size}, {normals.size}')

    metres = decode_depth(depth)
    finite = metres[np.isfinite(metres)]
    if finite.size < .95 * metres.size:
        raise SystemExit('STOP: fewer than 95% of depth pixels decoded')
    p05, median, p95 = np.percentile(finite, [5, 50, 95])
    if p95 - p05 <= max(.05, .02 * median):
        raise SystemExit('STOP: depth is nearly constant')
    normal_rgb = np.asarray(normals.convert('RGB'))
    if not np.any(normal_rgb != normal_rgb[0, 0]):
        raise SystemExit('STOP: normal map is a single color')

    width, height = color.size
    z = metres[::STRIDE, ::STRIDE].copy()
    z[z <= 0] = np.nan
    rows, cols = z.shape
    focal = height / (2 * np.tan(np.deg2rad(FOV / 2)))
    yy, xx = np.mgrid[:rows, :cols].astype(np.float32) * STRIDE + .5
    positions = np.stack([(xx - width / 2) * z / focal,
                          (height / 2 - yy) * z / focal, -z], axis=-1).reshape(-1, 3)
    normal = normal_rgb[::STRIDE, ::STRIDE].astype(np.float32).reshape(-1, 3) / 127.5 - 1
    normal[:, 0] *= -1
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    uv = np.stack([xx / width, 1 - yy / height], axis=-1).reshape(-1, 2)

    ids = np.arange(rows * cols, dtype=np.uint32).reshape(rows, cols)
    tl, tr, bl, br = ids[:-1, :-1], ids[:-1, 1:], ids[1:, :-1], ids[1:, 1:]
    triangles = np.stack([tl, bl, tr, tr, bl, br], axis=-1).reshape(-1, 3)
    depths = z.ravel()[triangles]
    keep = np.isfinite(depths).all(axis=1) & (np.max(depths, axis=1) <= EDGE_RATIO * np.min(depths, axis=1))
    kept = triangles[keep]
    if len(kept) == 0 or len(kept) == len(triangles):
        raise SystemExit('STOP: expected a non-empty mesh with cuts')
    vertices, index = np.unique(kept, return_inverse=True)
    for name, data in [('position', positions[vertices]), ('normal', normal[vertices]),
                       ('uv', uv[vertices]), ('index', index)]:
        data.astype('<u4' if name == 'index' else '<f4').tofile(ROOT / f'{name}.bin')

    result = dict(source='https://github.com/xikhar/playbanana3/tree/main/public/samples/cellar',
                  input=[width, height], sample_grid=[cols, rows], stride=STRIDE, vertical_fov=FOV,
                  depth_valid_fraction=float(finite.size / metres.size),
                  depth_m_p05_median_p95=[float(v) for v in (p05, median, p95)],
                  normal_channel_std=[float(v) for v in normal_rgb.std(axis=(0, 1))],
                  edge_depth_ratio=EDGE_RATIO, vertices=len(vertices), triangles=len(kept),
                  discarded_triangles=int((~keep).sum()),
                  sha256={name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in names})
    (ROOT / 'mesh.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    build()

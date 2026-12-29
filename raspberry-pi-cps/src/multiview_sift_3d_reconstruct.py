"""Pairwise multi-view 3D point-cloud reconstruction using OpenCV SIFT + RANSAC Essential Matrix.

Extracts SIFT descriptors across sequential views, filters correspondences via Lowe's 0.75 KNN
ratio test, recovers relative camera pose (E, R, t), triangulates positive-depth 3D points, and
exports an ASCII .ply point cloud.
"""

import os
import cv2
import numpy as np

IMAGE_DIR = "./data/input_views"
OUTPUT_PLY = "./outputs/point_cloud.ply"

# Baseline pinhole camera intrinsics (replace with checkerboard-calibrated K matrix for metric scale)
fx = 1200.0
fy = 1200.0
cx = 640.0
cy = 360.0

K = np.array([
    [fx, 0.0, cx],
    [0.0, fy, cy],
    [0.0, 0.0, 1.0],
], dtype=np.float64)


def load_images(image_dir):
    files = sorted([
        os.path.join(image_dir, f)
        for f in os.listdir(image_dir)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ])

    images = []
    valid_files = []

    for f in files:
        img = cv2.imread(f)
        if img is not None:
            images.append(img)
            valid_files.append(f)
        else:
            print(f"Skipping unreadable image: {f}")

    return valid_files, images


def extract_features(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    sift = cv2.SIFT_create()
    keypoints, descriptors = sift.detectAndCompute(gray, None)
    return keypoints, descriptors


def match_features(desc1, desc2):
    matcher = cv2.BFMatcher()
    matches = matcher.knnMatch(desc1, desc2, k=2)

    good_matches = []
    for pair in matches:
        if len(pair) < 2:
            continue
        m, n = pair
        if m.distance < 0.75 * n.distance:
            good_matches.append(m)

    return good_matches


def triangulate_pair(img1, img2):
    kp1, des1 = extract_features(img1)
    kp2, des2 = extract_features(img2)

    if des1 is None or des2 is None:
        return None, 0

    good_matches = match_features(des1, des2)
    if len(good_matches) < 20:
        return None, 0

    pts1 = np.float32([kp1[m.queryIdx].pt for m in good_matches])
    pts2 = np.float32([kp2[m.trainIdx].pt for m in good_matches])

    E, _ = cv2.findEssentialMat(
        pts1,
        pts2,
        K,
        method=cv2.RANSAC,
        prob=0.999,
        threshold=1.0,
    )

    if E is None:
        return None, 0

    _, R, t, pose_mask = cv2.recoverPose(E, pts1, pts2, K)

    inlier_idx = pose_mask.ravel() > 0
    pts1_in = pts1[inlier_idx]
    pts2_in = pts2[inlier_idx]

    if len(pts1_in) < 10:
        return None, 0

    P1 = K @ np.hstack((np.eye(3), np.zeros((3, 1))))
    P2 = K @ np.hstack((R, t))

    pts4d = cv2.triangulatePoints(P1, P2, pts1_in.T, pts2_in.T)
    pts3d = (pts4d[:3] / pts4d[3]).T

    valid = np.isfinite(pts3d).all(axis=1)
    pts3d = pts3d[valid]
    if len(pts3d) == 0:
        return None, 0

    # Keep positive-depth points in front of the camera
    z = pts3d[:, 2]
    pts3d = pts3d[(z > 0) & (z < 100)]
    if len(pts3d) == 0:
        return None, 0

    # Reject distant triangulation outliers
    norms = np.linalg.norm(pts3d, axis=1)
    pts3d = pts3d[norms < 50]
    if len(pts3d) == 0:
        return None, 0

    return pts3d, len(pts3d)


def save_ply(filename, points):
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    with open(filename, "w", encoding="utf-8") as f:
        f.write("ply\n")
        f.write("format ascii 1.0\n")
        f.write(f"element vertex {len(points)}\n")
        f.write("property float x\n")
        f.write("property float y\n")
        f.write("property float z\n")
        f.write("end_header\n")
        for p in points:
            f.write(f"{p[0]} {p[1]} {p[2]}\n")


def main():
    files, images = load_images(IMAGE_DIR)
    if len(images) < 2:
        print("At least two input views are required.")
        return

    all_points = []
    for i in range(len(images) - 1):
        name1 = os.path.basename(files[i])
        name2 = os.path.basename(files[i + 1])
        print(f"Processing stereo pair: {name1} - {name2}")

        pts3d, count = triangulate_pair(images[i], images[i + 1])
        if pts3d is not None and len(pts3d) > 0:
            all_points.append(pts3d)
            print(f"  Triangulated {count} valid 3D points")
        else:
            print("  Pair skipped (insufficient inliers)")

    if not all_points:
        print("No valid 3D point cloud generated; check texture and overlap.")
        return

    point_cloud = np.vstack(all_points)
    print(f"Total reconstructed vertices: {len(point_cloud)}")

    save_ply(OUTPUT_PLY, point_cloud)
    print(f"Saved point cloud to: {OUTPUT_PLY}")


if __name__ == "__main__":
    main()

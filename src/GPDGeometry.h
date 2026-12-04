// Copyright 2026 Ning. Apache-2.0. Shared by runtime guard and portable tests.
#ifndef GPD_GEOMETRY_H
#define GPD_GEOMETRY_H
#include <math.h>
static inline int GPDValidCapsule(double x, double y, double w, double h, double radius) {
    return isfinite(x) && isfinite(y) && isfinite(w) && isfinite(h) && isfinite(radius)
        && w >= 80 && w <= 1400 && h >= 20 && h <= 180 && w > h * 1.5
        && fabs(radius - h / 2) <= 1.5;
}
static inline int GPDValidTransform(double a, double b, double c, double d, double tx, double ty) {
    return isfinite(a) && isfinite(b) && isfinite(c) && isfinite(d) && isfinite(tx) && isfinite(ty)
        && fabs(a*d-b*c) >= 0.0001;
}
#endif

// Copyright 2026 Ning. Apache-2.0. Shared by runtime guard and portable tests.
#ifndef GPD_GEOMETRY_H
#define GPD_GEOMETRY_H
#include <math.h>
static inline int GPDValidCapsule(double x, double y, double w, double h, double radius) {
    return isfinite(x) && isfinite(y) && isfinite(w) && isfinite(h) && isfinite(radius)
        && w >= 80 && w <= 1400 && h >= 20 && h <= 180 && w > h * 1.5
        && fabs(radius - h / 2) <= 1.5;
}
static inline int GPDValidOutset(double dx, double dy, double dw, double dh,
                                 double x, double y, double w, double h) {
    // Native floating platters can extend 3.6667 pt above their Dock parent.
    // Eight points is a bounded layout allowance, not permission to cover content.
    return isfinite(dx) && isfinite(dy) && isfinite(dw) && isfinite(dh)
        && isfinite(x) && isfinite(y) && isfinite(w) && isfinite(h)
        && dw > 0 && dh > 0 && w > 0 && h > 0
        && x >= dx-8 && y >= dy-8 && x+w <= dx+dw+8 && y+h <= dy+dh+8;
}
static inline int GPDLayerCovers(double x, double y, double w, double h,
                                 double nx, double ny, double nw, double nh) {
    return isfinite(x) && isfinite(y) && isfinite(w) && isfinite(h)
        && fabs(x-nx)<=1 && fabs(y-ny)<=1 && fabs(w-nw)<=1 && fabs(h-nh)<=1;
}
static inline int GPDLayerCapsuleEvidence(double x, double y, double w, double h,
    double nx, double ny, double nw, double nh, double radius, int clipping) {
    return clipping && GPDLayerCovers(x,y,w,h,nx,ny,nw,nh)
        && GPDValidCapsule(nx,ny,nw,nh,radius);
}
static inline int GPDValidTransform(double a, double b, double c, double d, double tx, double ty) {
    return isfinite(a) && isfinite(b) && isfinite(c) && isfinite(d) && isfinite(tx) && isfinite(ty)
        && fabs(a*d-b*c) >= 0.0001;
}
// The named native floating-platter host can use private clipping not visible
// as public CALayer cornerRadius. Generic Dock hosts still require evidence.
static inline int GPDShapeAllowed(int capsuleEvidence, int knownFloating) {
    return capsuleEvidence || knownFloating;
}
#endif

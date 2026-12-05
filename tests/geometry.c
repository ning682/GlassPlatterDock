#include "../src/GPDGeometry.h"
#include <assert.h>
#include <stdio.h>
int main(void) {
    assert(GPDValidCapsule(0,0,383,62.666,31.333));
    assert(GPDValidCapsule(5,-3,383,62.666,31.333));
    assert(!GPDValidCapsule(0,0,383,62.666,12));
    assert(!GPDValidCapsule(0,0,383,62.666,0));
    assert(!GPDValidCapsule(0,0,60,62,31));
    assert(!GPDValidCapsule(0,0,383,0,0));
    assert(!GPDValidCapsule(0,0,1500,62,31));
    assert(!GPDValidCapsule(NAN,0,383,62,31));
    assert(!GPDValidCapsule(0,0,INFINITY,62,31));
    assert(!GPDValidCapsule(0,0,383,62,NAN));
    assert(GPDValidTransform(1,0,0,1,0,0));
    assert(GPDValidTransform(0,1,-1,0,4,8));
    assert(GPDValidTransform(.8,0,0,.8,11,-7));
    assert(!GPDValidTransform(0,0,0,1,0,0));
    assert(!GPDValidTransform(1,0,0,1,NAN,0));
    assert(!GPDValidTransform(INFINITY,0,0,1,0,0));
    // Screenshot: parent coordinates, conditional on the hooked parent matching.
    assert(GPDValidOutset(0,0,412.3334,55.3333,14.6667,-3.6667,383,62.6667));
    assert(!(-3.6667 >= -2)); // 0.1.0 necessarily rejected this y.
    assert(GPDValidOutset(0,0,412,63,14,-8,383,63));
    assert(!GPDValidOutset(0,0,412,63,14,-8.01,383,63));
    assert(!GPDValidOutset(0,0,412,63,14,0,500,63));
    assert(!GPDValidOutset(0,0,412,63,NAN,0,383,63));
    assert(GPDLayerCovers(0,0,383,62.6667,0,0,383,62.6667));
    assert(!GPDLayerCovers(0,0,383,30,0,0,383,62.6667));
    assert(!GPDLayerCovers(0,4,383,62.6667,0,0,383,62.6667));
    assert(!GPDLayerCovers(NAN,0,383,62.6667,0,0,383,62.6667));
    assert(GPDLayerCapsuleEvidence(0,0,383,62.6667,0,0,383,62.6667,31.33335,1));
    assert(!GPDLayerCapsuleEvidence(0,0,383,62.6667,0,0,383,62.6667,0,1));
    assert(!GPDLayerCapsuleEvidence(0,0,383,62.6667,0,0,383,62.6667,31.33335,0));
    assert(!GPDLayerCapsuleEvidence(0,0,383,20,0,0,383,62.6667,31.33335,1));
    assert(GPDShapeAllowed(1,0));
    assert(GPDShapeAllowed(0,1));
    assert(GPDShapeAllowed(1,1));
    assert(!GPDShapeAllowed(0,0));
    puts("34 production geometry assertions passed (host C, not Apple runtime)");
}

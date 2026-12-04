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
    puts("16 production geometry assertions passed (host C, not Apple runtime)");
}

#pragma once
// The buildings and big things of the island, each made once from kit.h and placed many times by island.cpp.
#include "kit.h"
namespace royale {
enum Model : int { mCasa, mCasaAlta, mCasona, mTienda, mDepto, mTorre, mOficina, mGalpon, mFabrica, mCuartel, mHangar, mBunker, mAtalaya, mCabana, mSilo, mTanque, mChimenea, mContenedor, mAbierto, mGrua, mBarco, mFaro, mSurtidor, mObservatorio, mAntena, mCancha, mFuente, mPileta, mMuelle, mRuina, mCarpa, mMuro, mReja, mFarol, mBanco, mCajones, mPlaza, mAuto, mVolquete, mCesto, mCantero, mParada, mKiosco, mPoste, mHidrante, mMesa, mCartelera, mModels };
void street(Kit& k,Model m,uint32_t seed); void dress(Kit& k,Model m,uint32_t seed);      // street.cpp: things of the street; what hangs on the buildings of the city
Kit build(Model m,uint32_t seed=1,bool record=false);
}

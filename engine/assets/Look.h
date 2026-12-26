#pragma once
// Looks: a character = a body + the garments she wears, each in its own GLB, put together when the model is loaded.
//   <name>.nxlook (JSON)  { "body":"callejera.glb", "wear":["vestido.glb","zapatillas.glb"] }      paths relative to the file (or absolute)
// The result is one ordinary skinned model: the renderer, the animation system, hair and cloth bones and the games need to know nothing about it.
//  - joints are matched by NAME; bones only the garment has (skirt_00, spring_...) are added under their parent of the same name.
//  - body triangles that lie well under the cloth are left out (never seen, never poke through). A rim stays under every opening.
//  - a garment (.glb) may have a description next to it, same name + .json:
//      { "name":"Vestido blanco", "slot":"entero", "hides":["calle_ropa"], "keepBody":false, "icon":"vestido.jpg" }      "basic":true = plain clothes the editor puts on where nothing else is worn
//    slot: entero (whole body) | arriba | abajo | calzado | cabeza | accesorio;  hides: materials of the body that go away while it is worn.
#include "Model.h"
#include <string>
#include <vector>
namespace nx {
enum class WearSlot:uint8_t { Whole, Top, Bottom, Shoes, Head, Accessory };
const char* toString(WearSlot); bool parseWearSlot(const std::string& s,WearSlot& out);
struct Garment { std::string id, name, file /* .glb */, icon; WearSlot slot=WearSlot::Accessory; std::vector<std::string> hides; bool keepBody=false, basic=false; };
struct Look { std::string body; std::vector<std::string> wear;           // files
  bool operator==(const Look& o)const{ return body==o.body&&wear==o.wear; } };
bool readGarment(const std::string& glb,Garment& out,std::string* err=nullptr);     // description, or sensible values when there is none
std::vector<Garment> wardrobeOf(const std::string& folder);                         // every garment of a folder (and of its folders), by name
bool sameplace(WearSlot a,WearSlot b);                                              // true: they cannot be worn together
// Puts `g` on: whatever is worn in the same place comes off. off=true takes it off.
void wear(Look& look,const Garment& g,const std::vector<Garment>& known,bool off=false);
bool loadLook(const std::string& path,Look& out,std::string* err=nullptr); bool saveLook(const std::string& path,const Look& look,std::string* err=nullptr);
struct DressStats { uint32_t bodyTriangles=0, hiddenTriangles=0, addedBones=0, addedTriangles=0; };
// Adds one garment to a body that is already loaded. false (body unchanged) when they do not share a skeleton.
bool dress(ModelData& body,const ModelData& garment,const Garment& g,std::string* err=nullptr,DressStats* stats=nullptr);
// Picture of a garment for a button (transparent background), drawn on the processor from its own mesh and textures. Images must be decoded.
Image garmentPicture(const ModelData& garment,uint32_t size);
bool importLook(const std::string& path,ModelData& out,std::string* err=nullptr,const ModelImportOptions& opt={});   // called by importModel for .nxlook
}

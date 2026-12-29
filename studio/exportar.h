#pragma once
// A project becomes a game of its own: an .ipa for the iPhone (unsigned) or a .zip with its .exe for Windows. Both are made on any machine: the program that plays them travels with RAGON
// as a template (datos/plantillas/iphone.zip and windows.zip, made by tools/plantillas.py), and only the name, the icon and the files of the game are new.
#include <atomic>
#include <string>
namespace ragon {
struct ExportJob { std::string project, scene /* the first one, relative */, name, id /* com.studio.game */, version="1.0", icon /* a picture of the project, relative; empty: a plain one */, templates, out /* folder */; bool phone=true; };
bool exportGame(const ExportJob& j,std::string& file,std::string& err,std::atomic<int>* percent=nullptr);
std::string gameSlug(const std::string& name);                     // letters and digits only, for file names and the identifier
struct GameInfo { std::string folder, name, scene; };
bool gameInside(const std::string& assets,GameInfo& g);            // is this program a game that was made with RAGON?
}

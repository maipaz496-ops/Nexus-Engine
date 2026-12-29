# RAGON: the engine with its editor in one program (Windows, Mac, Linux, iPhone, Android).
add_library(ragon_ui STATIC studio.cpp pincel.cpp ../third_party/imgui/imgui.cpp ../third_party/imgui/imgui_draw.cpp ../third_party/imgui/imgui_tables.cpp ../third_party/imgui/imgui_widgets.cpp)
target_compile_features(ragon_ui PUBLIC cxx_std_20)
target_include_directories(ragon_ui PUBLIC . ../third_party/imgui)
target_link_libraries(ragon_ui PUBLIC nexus_editor)
if(NOT ANDROID AND NOT WIN32)
  add_executable(ragon_preview tools/preview.cpp)
  target_link_libraries(ragon_preview PRIVATE ragon_ui nexus_rhi_vulkan)
endif()

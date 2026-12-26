import Foundation
// What the person reads, in Spanish. The core and the panels speak English; a text that is not in the table is shown as it is.
func L(_ s: String) -> String {
  if let t = spanish[s] { return t }
  for mark in ["● ", "○ ", "✓ ", "+ "] where s.hasPrefix(mark) { return mark + L(String(s.dropFirst(mark.count))) }
  for mark in [" ✓", " ✗"] where s.hasSuffix(mark) { return L(String(s.dropLast(mark.count))) + mark }
  if s.hasPrefix("Remove ") { return "Sacar " + L(String(s.dropFirst(7))) }
  return s
}
private let spanish: [String: String] = [
  // projects
  "Projects": "Proyectos", "New project": "Proyecto nuevo", "No projects yet.\nTap + or “New project” to create your first one.": "Todavía no hay proyectos.\nTocá + o “Proyecto nuevo” para crear el primero.",
  "Empty project": "Proyecto vacío", "Cancel": "Cancelar", "Create": "Crear", "Rename": "Cambiar nombre", "Rename project": "Cambiar nombre", "Delete": "Borrar", "OK": "Listo",
  "Starting…": "Abriendo…", "Preparing projects…": "Preparando los proyectos…", "No projects yet": "Todavía no hay proyectos",
  // tabs
  "Hierarchy": "Escena", "Inspector": "Detalles", "Assets": "Archivos", "Materials": "Materiales", "Scene": "Ajustes de la escena", "Physics": "Física", "Animation": "Animación", "Scripting": "Código", "Navigation": "Caminos", "Audio": "Sonido",
  "Particles": "Partículas", "Terrain": "Terreno", "Vegetation": "Vegetación", "Water": "Agua", "Environment": "Clima y hora", "Modeler": "Modelador", "Optimization": "Optimización", "Performance": "Rendimiento", "Profiler": "Mediciones", "Console": "Mensajes",
  // menus
  "File": "Archivo", "Edit": "Editar", "Play": "Jugar", "View": "Ver", "New Material": "Material nuevo", "Export FBX": "Exportar FBX", "Import Model…": "Traer un modelo…", "Open Scene…": "Abrir escena…", "New Scene": "Escena nueva", "Save Scene": "Guardar escena", "Save Scene As…": "Guardar escena como…",
  "Deselect": "No elegir nada", "Duplicate": "Duplicar", "Focus Selection": "Acercar a lo elegido", "Redo": "Rehacer", "Undo": "Deshacer", "Select All": "Elegir todo", "Remove Script": "Sacar código", "Enable / Disable Script": "Activar o apagar código", "Set Script Field": "Cambiar un dato del código",
  "Camera": "Cámara", "Cube": "Cubo", "Directional Light": "Sol", "Empty": "Vacío", "Static Floor (plane collider)": "Piso", "Static Plane": "Piso", "Physics Cube": "Cubo con física", "Physics Sphere": "Esfera con física", "Plane": "Plano", "Point Light": "Lámpara", "Reflection Probe": "Reflejos", "Sphere": "Esfera", "Spot Light": "Foco", "Static Collider Cube": "Cubo que no se mueve", "New Model": "Modelo nuevo", "Add Prop": "Agregar objeto", "Add Script": "Agregar código", "New C# Script…": "Código C# nuevo…",
  "Log Physics Events": "Anotar choques", "Pause / Resume": "Pausa / Seguir", "Step One Physics Frame": "Avanzar un cuadro", "Stop": "Parar", "Pause": "Pausa", "Resume": "Seguir", "Player Camera (first / second / third / next)": "Cambiar cámara", "Player Jump": "Saltar", "Player Look": "Mirar", "Player Move": "Mover", "Use Selected as Player": "Jugar con lo elegido", "Build Scripts": "Compilar código", "Keep Runtime Script Values": "Guardar valores del juego", "Load Scripts Assembly": "Cargar código compilado", "Build + Reload Scripts": "Compilar y recargar código",
  "Show All Skeletons": "Ver todos los huesos", "Toggle Skeleton Overlay": "Ver huesos", "Toggle Axes": "Ver ejes", "Toggle Selection Bounds": "Ver caja de lo elegido", "Toggle Collider Gizmos": "Ver choques", "Toggle Grid": "Ver cuadrícula", "Toggle Light/Camera Icons": "Ver íconos", "View Through Active Camera": "Ver por la cámara",
  // panels
  "Empty scene. Use the menu → Create.": "La escena está vacía. Tocá el menú ☰ → Crear.", "Nothing selected.": "No hay nada elegido.", "Hide": "Ocultar", "Show": "Mostrar", "Lock": "Trabar", "Unlock": "Destrabar", "Make child of selection": "Poner dentro de lo elegido", "Unparent": "Sacar de adentro",
  "Position": "Posición", "Rotation°": "Giro°", "Scale": "Tamaño", "Add component": "Agregar parte", "Filter": "Buscar", "Import model… (glb / gltf / obj)": "Traer un modelo… (glb / gltf / obj)", "No limit": "Sin límite", "Limit 1K (1024)": "Hasta 1K (1024)", "Limit 2K (2048)": "Hasta 2K (2048)", "Limit 4K (4096)": "Hasta 4K (4096)",
  "Tap: model → add to scene · scene → open · material → assign to selection.": "Tocá: modelo → va a la escena · escena → se abre · material → se pone en lo elegido.", "Applies to models loaded from now on: after changing it, reopen the project so models already loaded are decoded again.": "Vale para los modelos que se abran desde ahora: cerrá y abrí el proyecto para que cambien los demás.",
  "New material (assign to selection)": "Material nuevo (para lo elegido)", "Glass (see-through) → assign to selection": "Vidrio → ponerlo en lo elegido", "Save material": "Guardar material", "Material file missing": "Falta el archivo del material", "Cameras": "Cámaras", "View: through active camera": "Mirar: por la cámara", "View: editor camera": "Mirar: libre",
  "Simulation: paused": "Física: en pausa", "Simulation: playing": "Física: andando", "Simulation: stopped": "Física: parada", "Step one physics frame": "Avanzar un cuadro", "▶ Play (joystick + camera when a Player object exists)": "▶ Jugar", "Set selected object as Player": "Jugar con lo elegido", "Fit selected object's collider to its model": "Ajustar el choque al modelo", "Collider gizmos": "Ver choques", "Log events to console": "Anotar choques", "Layers": "Capas", "Collision matrix (named layers)": "Qué choca con qué", "Recent events": "Últimos choques",
  "Bundled characters (tap to add to the scene)": "Personajes de la app (tocá para agregar)", "Toggle animation preview": "Animación al editar", "Toggle skeleton overlay": "Ver huesos", "Toggle all skeletons": "Ver todos los huesos", "Use selected as player (Play)": "Jugar con lo elegido", "Pause / resume animation": "Pausar o seguir la animación", "Speed ×0.5": "Velocidad ×0,5", "Speed ×1": "Velocidad ×1", "Speed ×2": "Velocidad ×2",
  "Save scene as": "Guardar escena como", "Open scene": "Abrir escena", "Delete selected": "Borrar lo elegido",
  // play
  "JUMP": "SALTAR", "  No Player object. Stop, select your character, Inspector → Add component → Player, then press Play.  ": "  No hay a quién manejar. Pará, elegí a tu personaje y tocá Jugar otra vez.  "]

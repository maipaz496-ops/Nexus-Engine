import UIKit
// Materials with the thumb: a sheet at the bottom over the live 3D view. Pick a part, tap a picture, move one big slider; hold "Antes" to see how it was.
// Drag and pinch on the model keep working above the sheet (EditorViewController's gestures). All state lives in the C++ core (commands material.*, panel "materials").
// UNVERIFIED: never compiled (no macOS in the development sandbox); the commands it calls are covered by tests/editor_tests.cpp (testMaterialPanel).
final class MaterialSheet: UIView, UIColorPickerViewControllerDelegate {
  static let openHeight: CGFloat = 318, foldedHeight: CGFloat = 74
  var perform: ((_ action: String, _ args: JSONObject) -> JSONObject)?      // runs a command and returns its answer
  var panel: (() -> JSONObject)?                                            // the "materials" panel
  var presentColor: ((UIColorPickerViewController) -> Void)?
  var onClose: (() -> Void)?
  var onHeight: ((CGFloat) -> Void)?

  private struct Part { let index: Int; let name: String }                  // index -1: the object itself
  private var object: NSNumber = 0, parts: [Part] = [], part = 0, path = "", kind = "", preset = ""
  private var kinds: [JSONObject] = [], knobs: [JSONObject] = [], knob = ""
  private var folded = false, chipCache: [String: UIImage] = [:], colorKey = ""

  private let title = UILabel(), kindRow = UIStackView(), chipRow = UIStackView(), knobRow = UIStackView()
  private let kindScroll = UIScrollView(), chipScroll = UIScrollView(), knobScroll = UIScrollView()
  private let slider = ThumbSlider(), value = UILabel(), colorButton = UIButton(type: .system), sliderRow = UIStackView()
  private let previous = BoxButton(type: .system), following = BoxButton(type: .system), before = BoxButton(type: .system), undo = BoxButton(type: .system), done = BoxButton(type: .system)

  override init(frame: CGRect) { super.init(frame: frame); build() }
  required init?(coder: NSCoder) { fatalError() }

  // MARK: opening
  /// The selected object: every part of its model, or the object itself when it is a plain shape. Returns false when there is nothing to dress.
  func open() -> Bool {
    guard let p = panel?() else { return false }
    object = p["objectId"] as? NSNumber ?? 0; if object == 0 { return false }
    kinds = p.arr("kinds")
    var hair = false      // the core changes all the hair of a head together: one part is enough
    parts = p.arr("importedMaterials").compactMap { m in let n = m.str("name"); if n.hasPrefix("pelo") { if hair { return nil }; hair = true; return Part(index: Int(m.num("index")), name: "Pelo") }; return Part(index: Int(m.num("index")), name: MaterialSheet.friendly(n)) }
    if parts.isEmpty { parts = [Part(index: -1, name: "Objeto")] }
    part = 0; return show(part)
  }
  private static let names = ["calle_cabeza": "Cara", "calle_ojos": "Ojos", "calle_piel": "Piel", "calle_piel_piernas": "Piernas", "calle_ropa": "Ropa", "calle_vestido": "Vestido"]
  private static func friendly(_ n: String) -> String { if let s = names[n] { return s }; let t = n.replacingOccurrences(of: "_", with: " "); return t.isEmpty ? "Parte" : t.prefix(1).uppercased() + t.dropFirst() }
  @discardableResult private func show(_ i: Int) -> Bool {
    part = (i + parts.count) % parts.count
    let r = perform?("material.edit", ["id": object, "index": parts[part].index]) ?? [:]
    path = r.str("path"); knob = ""; reload(); return !path.isEmpty
  }
  /// Reads the material again from the core (after a preset, an undo or another part).
  func reload() {
    guard !path.isEmpty, let m = panel?().arr("materials").first(where: { $0.str("path") == path }) else { title.text = parts.isEmpty ? "" : parts[part].name; return }
    kind = m.str("kind"); preset = m.str("preset"); knobs = m.arr("knobs")
    title.text = parts[part].name; previous.isHidden = parts.count < 2; following.isHidden = parts.count < 2
    fillKinds(); fillChips(); fillKnobs()
  }

  // MARK: rows
  private func pill(_ text: String, on: Bool, _ action: @escaping () -> Void) -> BoxButton {
    let b = BoxButton(type: .system); b.style(onDark: true, corner: 20); b.setTitle(text, for: .normal); b.titleLabel?.font = .systemFont(ofSize: 16, weight: .semibold); b.isOn = on
    b.contentEdgeInsets = UIEdgeInsets(top: 0, left: 16, bottom: 0, right: 16); b.heightAnchor.constraint(equalToConstant: 40).isActive = true
    b.addAction(UIAction { _ in action() }, for: .touchUpInside); return b
  }
  private func refill(_ row: UIStackView, _ views: [UIView]) { row.arrangedSubviews.forEach { $0.removeFromSuperview() }; views.forEach { row.addArrangedSubview($0) } }
  private func fillKinds() {
    refill(kindRow, kinds.map { k in pill(k.str("label"), on: k.str("id") == kind) { [weak self] in
      guard let self = self, let first = k.arr("presets").first else { return }
      if k.str("id") != self.kind { self.choose(first.str("id")) } } })
  }
  private func fillChips() {
    let k = kinds.first(where: { $0.str("id") == kind }) ?? kinds.first ?? [:]
    refill(chipRow, k.arr("presets").map { p in
      let id = p.str("id"), b = BoxButton(type: .system); b.style(onDark: true, corner: 16); b.isOn = id == preset; b.accessibilityLabel = p.str("label")
      let im = UIImageView(image: chip(id)), l = UILabel(); im.contentMode = .scaleAspectFit; l.text = p.str("label"); l.font = .systemFont(ofSize: 13, weight: .medium); l.textColor = .white; l.textAlignment = .center; l.adjustsFontSizeToFitWidth = true; l.minimumScaleFactor = 0.75
      for v in [im, l] as [UIView] { v.translatesAutoresizingMaskIntoConstraints = false; v.isUserInteractionEnabled = false; b.addSubview(v) }
      NSLayoutConstraint.activate([b.widthAnchor.constraint(equalToConstant: 88), b.heightAnchor.constraint(equalToConstant: 92), im.topAnchor.constraint(equalTo: b.topAnchor, constant: 6), im.centerXAnchor.constraint(equalTo: b.centerXAnchor),
        im.widthAnchor.constraint(equalToConstant: 60), im.heightAnchor.constraint(equalToConstant: 60), l.leadingAnchor.constraint(equalTo: b.leadingAnchor, constant: 4), l.trailingAnchor.constraint(equalTo: b.trailingAnchor, constant: -4), l.bottomAnchor.constraint(equalTo: b.bottomAnchor, constant: -6)])
      b.addAction(UIAction { [weak self] _ in self?.choose(id) }, for: .touchUpInside); return b })
  }
  private func fillKnobs() {
    // the main ones first; the rest follow to the right
    let order = knobs.filter { $0.bool("main") } + knobs.filter { !$0.bool("main") }
    if !order.contains(where: { $0.str("key") == knob }) { knob = order.first(where: { $0.str("type") == "float" })?.str("key") ?? order.first?.str("key") ?? "" }
    refill(knobRow, order.map { k in pill(k.str("label"), on: k.str("key") == knob) { [weak self] in self?.knob = k.str("key"); self?.fillKnobs() } })
    guard let k = order.first(where: { $0.str("key") == knob }) else { sliderRow.isHidden = true; return }
    sliderRow.isHidden = false; let color = k.str("type") == "color3"; slider.isHidden = color; value.isHidden = color; colorButton.isHidden = !color
    if color { colorButton.backgroundColor = MaterialSheet.color(k["value"]) } else { slider.minimumValue = Float(k.num("min")); slider.maximumValue = Float(k.num("max")); slider.value = Float(k.num("value")); showValue() }
  }
  private func showValue() { let r = slider.maximumValue - slider.minimumValue; value.text = "\(Int(((slider.value - slider.minimumValue) / max(r, 0.0001) * 100).rounded()))" }
  private static func color(_ v: Any?) -> UIColor { let c = (v as? [NSNumber])?.map { CGFloat($0.doubleValue) } ?? [1, 1, 1]; return c.count > 2 ? UIColor(red: c[0], green: c[1], blue: c[2], alpha: 1) : .white }

  /// Picture of a preset, drawn by the core (material.chip) and kept.
  private func chip(_ id: String) -> UIImage? {
    if let i = chipCache[id] { return i }
    let r = perform?("material.chip", ["preset": id, "size": 128]) ?? [:], w = Int(r.num("width")), h = Int(r.num("height"))
    guard w > 0, h > 0, let d = Data(base64Encoded: r.str("rgba")), d.count == w * h * 4, let p = CGDataProvider(data: d as CFData),
      let c = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.last.rawValue), provider: p, decode: nil, shouldInterpolate: true, intent: .defaultIntent) else { return nil }
    let i = UIImage(cgImage: c); chipCache[id] = i; return i
  }

  // MARK: changes
  private func choose(_ id: String) { _ = perform?("material.preset", ["path": path, "preset": id]); UISelectionFeedbackGenerator().selectionChanged(); reload() }
  private func send(_ action: String, _ key: String, _ v: Any) { _ = perform?(action, ["path": path, "key": key, "value": v]) }
  private func remember(_ v: Any) { if let i = knobs.firstIndex(where: { $0.str("key") == knob }) { knobs[i]["value"] = v } }
  private func pickColor() {
    let c = UIColorPickerViewController(); c.supportsAlpha = false; c.selectedColor = colorButton.backgroundColor ?? .white; c.delegate = self; colorKey = knob; presentColor?(c)
  }
  private func rgb(_ c: UIColor) -> [Double] { var r: CGFloat = 0, g: CGFloat = 0, b: CGFloat = 0, a: CGFloat = 0; c.getRed(&r, green: &g, blue: &b, alpha: &a); return [r, g, b].map { Double(min(max($0, 0), 1)) } }
  func colorPickerViewController(_ v: UIColorPickerViewController, didSelect color: UIColor, continuously: Bool) { colorButton.backgroundColor = color; send("material.preview", colorKey, rgb(color)) }
  func colorPickerViewControllerDidFinish(_ v: UIColorPickerViewController) { let c = rgb(v.selectedColor); send("material.setParam", colorKey, c); remember(c.map { NSNumber(value: $0) }); reload() }      // one step to undo, however long the search for the colour

  private func close() { compare(false); if !path.isEmpty { _ = perform?("material.save", ["path": path]) }; onClose?() }
  private func compare(_ on: Bool) { if !path.isEmpty { _ = perform?("material.compare", ["path": path, "before": on]) } }
  private func fold(_ f: Bool) { folded = f; onHeight?(f ? MaterialSheet.foldedHeight : MaterialSheet.openHeight) }

  // MARK: building
  private func icon(_ b: BoxButton, _ symbol: String, _ label: String, _ action: @escaping () -> Void) {
    b.style(onDark: true, corner: 14); b.setImage(UIImage(systemName: symbol, withConfiguration: UIImage.SymbolConfiguration(pointSize: 18, weight: .semibold)), for: .normal); b.accessibilityLabel = label
    b.widthAnchor.constraint(equalToConstant: 48).isActive = true; b.heightAnchor.constraint(equalToConstant: 48).isActive = true; b.addAction(UIAction { _ in action() }, for: .touchUpInside)
  }
  private func build() {
    let glass = UIVisualEffectView(effect: UIBlurEffect(style: .systemThinMaterialDark)); glass.frame = bounds; glass.autoresizingMask = [.flexibleWidth, .flexibleHeight]; addSubview(glass)
    overrideUserInterfaceStyle = .dark; layer.cornerRadius = 24; layer.cornerCurve = .continuous; layer.maskedCorners = [.layerMinXMinYCorner, .layerMaxXMinYCorner]; clipsToBounds = true
    let bar = UIView(); bar.backgroundColor = UIColor.white.withAlphaComponent(0.4); bar.layer.cornerRadius = 2.5
    title.font = .systemFont(ofSize: 20, weight: .bold); title.textColor = .white; title.textAlignment = .center; title.adjustsFontSizeToFitWidth = true
    icon(previous, "chevron.left", "Parte anterior") { [weak self] in guard let s = self else { return }; s.show(s.part - 1) }
    icon(following, "chevron.right", "Parte siguiente") { [weak self] in guard let s = self else { return }; s.show(s.part + 1) }
    icon(undo, "arrow.uturn.backward", "Deshacer") { [weak self] in _ = self?.perform?("edit.undo", [:]); self?.reload() }
    icon(done, "checkmark", "Listo") { [weak self] in self?.close() }
    before.style(onDark: true, corner: 14); before.setTitle("Antes", for: .normal); before.titleLabel?.font = .systemFont(ofSize: 15, weight: .semibold); before.widthAnchor.constraint(equalToConstant: 66).isActive = true; before.heightAnchor.constraint(equalToConstant: 48).isActive = true
    before.accessibilityHint = "Mantené apretado para ver cómo estaba"
    before.addAction(UIAction { [weak self] _ in self?.compare(true) }, for: .touchDown)
    before.addAction(UIAction { [weak self] _ in self?.compare(false) }, for: [.touchUpInside, .touchUpOutside, .touchCancel])
    let top = UIStackView(arrangedSubviews: [previous, title, following, before, undo, done]); top.spacing = 6; top.alignment = .center; title.setContentHuggingPriority(.defaultLow, for: .horizontal); title.setContentCompressionResistancePriority(.defaultLow, for: .horizontal)
    slider.addAction(UIAction { [weak self] _ in guard let s = self else { return }; s.showValue(); s.send("material.preview", s.knob, Double(s.slider.value)) }, for: .valueChanged)      // live
    slider.addAction(UIAction { [weak self] _ in guard let s = self else { return }; let v = Double(s.slider.value); s.send("material.setParam", s.knob, v); s.remember(NSNumber(value: v)) }, for: [.touchUpInside, .touchUpOutside, .touchCancel])      // one step to undo
    value.font = .monospacedDigitSystemFont(ofSize: 20, weight: .semibold); value.textColor = .white; value.textAlignment = .right; value.widthAnchor.constraint(equalToConstant: 46).isActive = true
    colorButton.setTitle("Tocá para elegir el color", for: .normal); colorButton.setTitleColor(.white, for: .normal); colorButton.titleLabel?.font = .systemFont(ofSize: 16, weight: .semibold); colorButton.titleLabel?.layer.shadowOpacity = 0.7; colorButton.titleLabel?.layer.shadowRadius = 2; colorButton.titleLabel?.layer.shadowOffset = .zero
    colorButton.layer.cornerRadius = 16; colorButton.layer.borderWidth = 1; colorButton.layer.borderColor = UIColor.white.withAlphaComponent(0.4).cgColor; colorButton.addAction(UIAction { [weak self] _ in self?.pickColor() }, for: .touchUpInside)
    sliderRow.spacing = 10; sliderRow.alignment = .fill; [colorButton, slider, value].forEach { sliderRow.addArrangedSubview($0) }; sliderRow.heightAnchor.constraint(equalToConstant: 52).isActive = true
    for (s, r) in [(kindScroll, kindRow), (chipScroll, chipRow), (knobScroll, knobRow)] {
      r.spacing = 8; r.translatesAutoresizingMaskIntoConstraints = false; s.showsHorizontalScrollIndicator = false; s.alwaysBounceHorizontal = true; s.contentInset = UIEdgeInsets(top: 0, left: 14, bottom: 0, right: 14); s.addSubview(r)
      NSLayoutConstraint.activate([r.topAnchor.constraint(equalTo: s.contentLayoutGuide.topAnchor), r.bottomAnchor.constraint(equalTo: s.contentLayoutGuide.bottomAnchor), r.leadingAnchor.constraint(equalTo: s.contentLayoutGuide.leadingAnchor), r.trailingAnchor.constraint(equalTo: s.contentLayoutGuide.trailingAnchor), r.heightAnchor.constraint(equalTo: s.frameLayoutGuide.heightAnchor)])
    }
    for v in [bar, top, kindScroll, chipScroll, knobScroll, sliderRow] as [UIView] { v.translatesAutoresizingMaskIntoConstraints = false; addSubview(v) }
    let g = safeAreaLayoutGuide
    NSLayoutConstraint.activate([
      bar.topAnchor.constraint(equalTo: topAnchor, constant: 7), bar.centerXAnchor.constraint(equalTo: centerXAnchor), bar.widthAnchor.constraint(equalToConstant: 44), bar.heightAnchor.constraint(equalToConstant: 5),
      top.topAnchor.constraint(equalTo: topAnchor, constant: 18), top.leadingAnchor.constraint(equalTo: g.leadingAnchor, constant: 12), top.trailingAnchor.constraint(equalTo: g.trailingAnchor, constant: -12), top.heightAnchor.constraint(equalToConstant: 48),
      kindScroll.topAnchor.constraint(equalTo: top.bottomAnchor, constant: 10), kindScroll.heightAnchor.constraint(equalToConstant: 40), chipScroll.topAnchor.constraint(equalTo: kindScroll.bottomAnchor, constant: 8), chipScroll.heightAnchor.constraint(equalToConstant: 92),
      knobScroll.topAnchor.constraint(equalTo: chipScroll.bottomAnchor, constant: 8), knobScroll.heightAnchor.constraint(equalToConstant: 40),
      sliderRow.topAnchor.constraint(equalTo: knobScroll.bottomAnchor, constant: 2), sliderRow.leadingAnchor.constraint(equalTo: g.leadingAnchor, constant: 20), sliderRow.trailingAnchor.constraint(equalTo: g.trailingAnchor, constant: -20)]
      + [kindScroll, chipScroll, knobScroll].flatMap { [$0.leadingAnchor.constraint(equalTo: g.leadingAnchor), $0.trailingAnchor.constraint(equalTo: g.trailingAnchor)] })
    let pan = UIPanGestureRecognizer(target: self, action: #selector(onPan(_:))); top.addGestureRecognizer(pan)      // pull the title down to see the whole model
  }
  @objc private func onPan(_ g: UIPanGestureRecognizer) { if g.state == .ended { let v = g.velocity(in: self).y, t = g.translation(in: self).y; if v > 300 || t > 50 { fold(true) } else if v < -300 || t < -30 { fold(false) } } }
}

/// A slider for the thumb: a 14 point track, a 34 point knob, and the finger may land anywhere on it.
final class ThumbSlider: UISlider {
  override init(frame: CGRect) {
    super.init(frame: frame); minimumTrackTintColor = .systemBlue; maximumTrackTintColor = UIColor.white.withAlphaComponent(0.25)
    let d: CGFloat = 34; setThumbImage(UIGraphicsImageRenderer(size: CGSize(width: d, height: d)).image { c in UIColor.white.setFill(); c.cgContext.fillEllipse(in: CGRect(x: 1, y: 1, width: d - 2, height: d - 2)) }, for: .normal)
  }
  required init?(coder: NSCoder) { fatalError() }
  override func trackRect(forBounds b: CGRect) -> CGRect { CGRect(x: b.minX, y: b.midY - 7, width: b.width, height: 14) }
  override func beginTracking(_ touch: UITouch, with event: UIEvent?) -> Bool {      // jumps to the finger
    let x = touch.location(in: self).x, w = max(bounds.width - 34, 1); value = minimumValue + Float(min(max((x - 17) / w, 0), 1)) * (maximumValue - minimumValue); sendActions(for: .valueChanged); _ = super.beginTracking(touch, with: event); return true
  }
}

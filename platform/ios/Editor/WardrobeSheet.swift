import UIKit
// Vestidor: a sheet at the bottom over the live character. Tap a garment and she wears it; tap it again and it comes off (plain clothes take its place).
// Everything is decided in the C++ core (panel "wardrobe", commands wardrobe.*), so undo, saving and the game see the same thing.
// The commands it calls are covered by tests/wardrobe_tests.cpp.
final class WardrobeSheet: UIView {
  static let openHeight: CGFloat = 268
  var perform: ((_ action: String, _ args: JSONObject) -> JSONObject)?
  var panel: (() -> JSONObject)?
  var onClose: (() -> Void)?
  private var target: NSNumber = 0, tabs: [JSONObject] = [], tab = "", pictures: [String: UIImage] = [:], busy = false
  private let title = UILabel(), tabRow = UIStackView(), row = UIStackView(), tabScroll = UIScrollView(), scroll = UIScrollView(), note = UILabel()
  private let undo = BoxButton(type: .system), done = BoxButton(type: .system)

  override init(frame: CGRect) { super.init(frame: frame); build() }
  required init?(coder: NSCoder) { fatalError() }

  /// The selected character, or the player. Returns false when the scene has nobody to dress.
  func open() -> Bool {
    let p = panel?() ?? [:]; target = p["id"] as? NSNumber ?? 0; if target == 0 { return false }
    title.text = "Vestidor"; reload(p); return true
  }
  func reload(_ given: JSONObject? = nil) {
    let p = given ?? panel?() ?? [:]; tabs = p.arr("tabs"); undo.isEnabled = p.bool("canUndo")
    if !tabs.contains(where: { $0.str("slot") == tab }) { tab = tabs.first?.str("slot") ?? "" }
    refill(tabRow, tabs.map { t in
      let b = BoxButton(type: .system); b.style(onDark: true, corner: 20); b.setTitle(t.str("title"), for: .normal); b.titleLabel?.font = .systemFont(ofSize: 16, weight: .semibold); b.isOn = t.str("slot") == tab
      b.contentEdgeInsets = UIEdgeInsets(top: 0, left: 16, bottom: 0, right: 16); b.heightAnchor.constraint(equalToConstant: 40).isActive = true
      b.addAction(UIAction { [weak self] _ in self?.tab = t.str("slot"); self?.scroll.setContentOffset(CGPoint(x: -14, y: 0), animated: false); self?.reload() }, for: .touchUpInside); return b })
    let gs = tabs.first(where: { $0.str("slot") == tab })?.arr("garments") ?? []
    note.isHidden = !gs.isEmpty; refill(row, gs.map(card))
  }
  private func refill(_ r: UIStackView, _ v: [UIView]) { r.arrangedSubviews.forEach { $0.removeFromSuperview() }; v.forEach { r.addArrangedSubview($0) } }
  private func card(_ g: JSONObject) -> UIView {
    let id = g.str("id"), on = g.bool("on"), b = BoxButton(type: .system); b.style(onDark: true, corner: 18); b.isOn = on
    b.accessibilityLabel = g.str("name") + (on ? ", puesta" : "")
    let im = UIImageView(image: picture(id)), l = UILabel(); im.contentMode = .scaleAspectFit
    l.text = g.str("name"); l.font = .systemFont(ofSize: 13, weight: .medium); l.textColor = .white; l.textAlignment = .center; l.numberOfLines = 2; l.adjustsFontSizeToFitWidth = true; l.minimumScaleFactor = 0.8
    for v in [im, l] as [UIView] { v.translatesAutoresizingMaskIntoConstraints = false; v.isUserInteractionEnabled = false; b.addSubview(v) }
    NSLayoutConstraint.activate([b.widthAnchor.constraint(equalToConstant: 104), b.heightAnchor.constraint(equalToConstant: 132),
      im.topAnchor.constraint(equalTo: b.topAnchor, constant: 8), im.centerXAnchor.constraint(equalTo: b.centerXAnchor), im.widthAnchor.constraint(equalToConstant: 84), im.heightAnchor.constraint(equalToConstant: 84),
      l.leadingAnchor.constraint(equalTo: b.leadingAnchor, constant: 6), l.trailingAnchor.constraint(equalTo: b.trailingAnchor, constant: -6), l.bottomAnchor.constraint(equalTo: b.bottomAnchor, constant: -6), l.heightAnchor.constraint(equalToConstant: 32)])
    if on {
      let t = UIImageView(image: UIImage(systemName: "checkmark.circle.fill")); t.tintColor = .systemGreen; t.translatesAutoresizingMaskIntoConstraints = false; b.addSubview(t)
      NSLayoutConstraint.activate([t.topAnchor.constraint(equalTo: b.topAnchor, constant: 6), t.trailingAnchor.constraint(equalTo: b.trailingAnchor, constant: -6), t.widthAnchor.constraint(equalToConstant: 22), t.heightAnchor.constraint(equalToConstant: 22)])
    }
    b.addAction(UIAction { [weak self] _ in self?.tapped(id, on: on) }, for: .touchUpInside); return b
  }
  private func tapped(_ id: String, on: Bool) {
    if busy { return }; busy = true; UISelectionFeedbackGenerator().selectionChanged()
    _ = perform?("wardrobe.wear", ["id": target, "garment": id, "off": on]); reload(); busy = false
  }
  /// Drawn once by the core and kept.
  private func picture(_ id: String) -> UIImage? {
    if let i = pictures[id] { return i }
    let r = perform?("wardrobe.picture", ["garment": id, "size": 176]) ?? [:], w = Int(r.num("width")), h = Int(r.num("height"))
    guard w > 0, h > 0, let d = Data(base64Encoded: r.str("rgba")), d.count == w * h * 4, let p = CGDataProvider(data: d as CFData),
      let c = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.last.rawValue), provider: p, decode: nil, shouldInterpolate: true, intent: .defaultIntent) else { return nil }
    let i = UIImage(cgImage: c); pictures[id] = i; return i
  }
  private func icon(_ b: BoxButton, _ symbol: String, _ label: String, _ action: @escaping () -> Void) {
    b.style(onDark: true, corner: 14); b.setImage(UIImage(systemName: symbol, withConfiguration: UIImage.SymbolConfiguration(pointSize: 18, weight: .semibold)), for: .normal); b.accessibilityLabel = label
    b.widthAnchor.constraint(equalToConstant: 48).isActive = true; b.heightAnchor.constraint(equalToConstant: 48).isActive = true; b.addAction(UIAction { _ in action() }, for: .touchUpInside)
  }
  private func build() {
    let glass = UIVisualEffectView(effect: UIBlurEffect(style: .systemThinMaterialDark)); glass.frame = bounds; glass.autoresizingMask = [.flexibleWidth, .flexibleHeight]; addSubview(glass)
    overrideUserInterfaceStyle = .dark; layer.cornerRadius = 24; layer.cornerCurve = .continuous; layer.maskedCorners = [.layerMinXMinYCorner, .layerMaxXMinYCorner]; clipsToBounds = true
    title.font = .systemFont(ofSize: 20, weight: .bold); title.textColor = .white
    icon(undo, "arrow.uturn.backward", "Deshacer") { [weak self] in _ = self?.perform?("edit.undo", [:]); self?.reload() }
    icon(done, "checkmark", "Listo") { [weak self] in self?.onClose?() }
    let top = UIStackView(arrangedSubviews: [title, undo, done]); top.spacing = 8; top.alignment = .center; title.setContentHuggingPriority(.defaultLow, for: .horizontal)
    note.text = "Todavía no hay ropa en tu guardarropa."; note.textColor = .white; note.font = .systemFont(ofSize: 16); note.textAlignment = .center
    for (s, r) in [(tabScroll, tabRow), (scroll, row)] {
      r.spacing = 10; r.translatesAutoresizingMaskIntoConstraints = false; s.showsHorizontalScrollIndicator = false; s.alwaysBounceHorizontal = true; s.contentInset = UIEdgeInsets(top: 0, left: 14, bottom: 0, right: 14); s.addSubview(r)
      NSLayoutConstraint.activate([r.topAnchor.constraint(equalTo: s.contentLayoutGuide.topAnchor), r.bottomAnchor.constraint(equalTo: s.contentLayoutGuide.bottomAnchor), r.leadingAnchor.constraint(equalTo: s.contentLayoutGuide.leadingAnchor), r.trailingAnchor.constraint(equalTo: s.contentLayoutGuide.trailingAnchor), r.heightAnchor.constraint(equalTo: s.frameLayoutGuide.heightAnchor)])
    }
    for v in [top, tabScroll, scroll, note] as [UIView] { v.translatesAutoresizingMaskIntoConstraints = false; addSubview(v) }
    let g = safeAreaLayoutGuide
    NSLayoutConstraint.activate([top.topAnchor.constraint(equalTo: topAnchor, constant: 10), top.leadingAnchor.constraint(equalTo: g.leadingAnchor, constant: 20), top.trailingAnchor.constraint(equalTo: g.trailingAnchor, constant: -12), top.heightAnchor.constraint(equalToConstant: 48),
      tabScroll.topAnchor.constraint(equalTo: top.bottomAnchor, constant: 8), tabScroll.heightAnchor.constraint(equalToConstant: 40), scroll.topAnchor.constraint(equalTo: tabScroll.bottomAnchor, constant: 12), scroll.heightAnchor.constraint(equalToConstant: 132),
      note.centerYAnchor.constraint(equalTo: scroll.centerYAnchor), note.leadingAnchor.constraint(equalTo: g.leadingAnchor, constant: 20), note.trailingAnchor.constraint(equalTo: g.trailingAnchor, constant: -20)]
      + [tabScroll, scroll].flatMap { [$0.leadingAnchor.constraint(equalTo: g.leadingAnchor), $0.trailingAnchor.constraint(equalTo: g.trailingAnchor)] })
  }
}

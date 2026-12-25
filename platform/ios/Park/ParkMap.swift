import UIKit

/// The plan of both cities (mapa.txt) drawn with shapes, so it stays sharp at any zoom. Counterpart of CityMap.java.
final class CityMap {
  static let tint: [UInt32] = [0x7FB2FF, 0x2FE3FF, 0xFFB02E, 0xFF4FB0, 0xFF5A46, 0xB085FF, 0x4FE79A]     // one colour per district
  static let shopNames = ["Ramen", "Juegos", "Ropa", "Farmacia", "Torre"]
  static let shopTint: [UInt32] = [0xFF5A46, 0xB085FF, 0xFF7FA8, 0x4FE79A, 0x7FB2FF, 0xFFC65C]
  struct House { let r: CGRect; let height: CGFloat; let district: Int }
  struct Shop { let p: CGPoint; let kind: Int }
  struct Dot { let p: CGPoint; let kind: Int }
  struct Loop { let r: CGRect; let bend: CGFloat }
  struct Title { let p: CGPoint; let name: String; let tint: UInt32 }
  private var land: [CGRect] = [], park: [CGRect] = [], road: [CGRect] = [], house: [House] = [], shop: [Shop] = [], stop: [CGPoint] = [], title: [Title] = []
  private var motorway: Loop?, railway: Loop?, circle: [CGFloat]?
  private(set) var ready = false
  // what changes
  var here = CGPoint.zero, heading: CGFloat = 0, driving = false, car = CGPoint.zero, indoors = false, dots: [Dot] = []

  func load(_ path: String) {
    guard let s = try? String(contentsOfFile: path, encoding: .utf8) else { return }
    for l in s.split(separator: "\n") {
      let p = l.split(separator: " ").map(String.init); guard p.count > 2 else { continue }
      let v: [CGFloat] = p.dropFirst().map { CGFloat(Double($0) ?? 0) }
      switch p[0] {
      case "L": if let r = box(v) { land.append(r) }
      case "P": if let r = box(v) { park.append(r) }
      case "R": if let r = box(v) { road.append(r) }
      case "B": if v.count > 4, let r = box(v) { house.append(House(r: r, height: v[4], district: CityMap.district(r.midX, r.midY))) }
      case "K": if v.count > 2 { shop.append(Shop(p: CGPoint(x: v[0], y: v[1]), kind: max(0, min(5, Int(v[2]))))) }
      case "S": stop.append(CGPoint(x: v[0], y: v[1]))
      case "O": if v.count > 3 { circle = v }
      case "M": if v.count > 4 { motorway = loop(v) }
      case "T": if v.count > 4 { railway = loop(v) }
      case "D": if p.count > 4 { let i = max(0, min(6, Int(v[2]))); title.append(Title(p: CGPoint(x: v[0], y: v[1]), name: p[4].replacingOccurrences(of: "_", with: " ").uppercased(), tint: CityMap.tint[i])) }
      default: break
      }
    }
    ready = !road.isEmpty
  }
  private func box(_ v: [CGFloat]) -> CGRect? { v.count > 3 ? CGRect(x: v[0], y: v[1], width: v[2] - v[0], height: v[3] - v[1]) : nil }
  private func loop(_ v: [CGFloat]) -> Loop { Loop(r: CGRect(x: v[0], y: v[2], width: v[1] - v[0], height: v[3] - v[2]), bend: v[4]) }
  /// The district of a point, as City2::district; -1 in the first city.
  static func district(_ x: CGFloat, _ z: CGFloat) -> Int {
    if x < 1200 { return -1 }
    if x < 1950 { return z < 200 ? 3 : 4 }
    if x < 2750 { return z < -200 ? 0 : z < 200 ? 1 : 5 }
    return z < 200 ? 2 : 6
  }
  static func color(_ h: UInt32, _ a: CGFloat = 1) -> UIColor { UIColor(red: CGFloat(h >> 16 & 255) / 255, green: CGFloat(h >> 8 & 255) / 255, blue: CGFloat(h & 255) / 255, alpha: a) }
  private static func mix(_ a: UInt32, _ b: UInt32, _ t: CGFloat) -> UIColor {
    func ch(_ s: UInt32) -> CGFloat { let x = CGFloat(a >> s & 255), y = CGFloat(b >> s & 255); return (x + (y - x) * t) / 255 }
    return UIColor(red: ch(16), green: ch(8), blue: ch(0), alpha: 1)
  }

  /// c: where on the screen `at` falls; k: points per metre; turn: radians; reach: metres in sight.
  func draw(_ g: CGContext, _ c: CGPoint, at: CGPoint, scale k: CGFloat, turn: CGFloat, reach: CGFloat, big: Bool) {
    let u: CGFloat = 1 / k, seen = CGRect(x: at.x - reach, y: at.y - reach, width: reach * 2, height: reach * 2)
    g.saveGState(); g.translateBy(x: c.x, y: c.y); g.rotate(by: turn); g.scaleBy(x: k, y: k); g.translateBy(x: -at.x, y: -at.y)
    g.setFillColor(CityMap.color(0x172030).cgColor); for r in land where r.intersects(seen) { g.fill(r) }
    g.setFillColor(CityMap.color(0x1E4B3A).cgColor); for r in park where r.intersects(seen) { g.fill(r) }
    g.setFillColor(CityMap.color(0x46526B).cgColor); for r in road where r.intersects(seen) { g.fill(r) }
    if let o = circle {
      g.fillEllipse(in: CGRect(x: o[0] - o[2], y: o[1] - o[2], width: o[2] * 2, height: o[2] * 2)); g.setFillColor(CityMap.color(0x1E4B3A).cgColor)
      g.fillEllipse(in: CGRect(x: o[0] - o[3], y: o[1] - o[3], width: o[3] * 2, height: o[3] * 2)) }
    if k > 0.55 {
      g.setStrokeColor(CityMap.color(0xFFD98A, 0.6).cgColor); g.setLineWidth(max(0.35, 0.7 * u))
      for r in road where r.intersects(seen) {
        if r.width > r.height { g.move(to: CGPoint(x: r.minX, y: r.midY)); g.addLine(to: CGPoint(x: r.maxX, y: r.midY)) } else { g.move(to: CGPoint(x: r.midX, y: r.minY)); g.addLine(to: CGPoint(x: r.midX, y: r.maxY)) } }
      g.strokePath() }
    for h in house where h.r.intersects(seen) {
      let t = min(1, h.height / 230), ink: UInt32 = h.district < 0 ? 0x8FA3C7 : CityMap.tint[h.district]
      g.setFillColor(CityMap.mix(0x26304A, ink, 0.10 + 0.32 * t).cgColor); g.fill(h.r)
      if k > 0.16 { g.setStrokeColor(CityMap.mix(0x3B4869, ink, 0.35 + 0.5 * t).cgColor); g.stroke(h.r, width: 1.1 * u) } }
    g.setLineJoin(.round)
    if at.x > 700 {
      if let m = motorway { track(g, m, max(9, 4.4 * u), CityMap.color(0x10151F, 0.8)); track(g, m, max(6, 2.6 * u), CityMap.color(0xFFB02E, 0.9)) }
      if let m = railway { track(g, m, max(4, 3.4 * u), CityMap.color(0x10151F, 0.8)); track(g, m, max(1.6, 1.5 * u), CityMap.color(0x2FE3FF)) } }
    g.restoreGState()
    // signs: always upright, always the same size
    let co = cos(turn) * k, si = sin(turn) * k
    func place(_ p: CGPoint) -> CGPoint { let x = p.x - at.x, z = p.y - at.y; return CGPoint(x: c.x + x * co - z * si, y: c.y + x * si + z * co) }
    let near: CGFloat = big ? 0.5 : 0.7
    for s in shop where (s.kind > 4 || k > near) && seen.contains(s.p) { icon(place(s.p), s.kind, s.kind > 4 ? 9 : big ? 7 : 6.2) }
    for s in stop where seen.contains(s) { let q = place(s); CityMap.color(0x0B1420).setFill(); UIBezierPath(roundedRect: CGRect(x: q.x - 6, y: q.y - 6, width: 12, height: 12), cornerRadius: 3).fill(); CityMap.text("T", q, 9.5, CityMap.color(0x2FE3FF)) }
    for d in dots where seen.contains(d.p) {
      let q = place(d.p)
      if d.kind == 2 { CityMap.disc(q, 4.6, CityMap.color(0x2FE3FF, 0.33)); CityMap.disc(q, 2.5, CityMap.color(0x2FE3FF)) }
      else { CityMap.disc(q, 3, CityMap.color(0x0B1420, 0.8)); CityMap.disc(q, 2, d.kind == 1 ? CityMap.color(0xFFD98A) : .white) } }
    if !driving, seen.contains(car) {
      let q = place(car); CityMap.color(0xFF7FA8).setFill(); UIBezierPath(roundedRect: CGRect(x: q.x - 6, y: q.y - 6, width: 12, height: 12), cornerRadius: 4).fill()
      CityMap.color(0x2A0D18).setFill(); UIBezierPath(roundedRect: CGRect(x: q.x - 4, y: q.y - 0.5, width: 8, height: 3), cornerRadius: 1.4).fill(); UIBezierPath(roundedRect: CGRect(x: q.x - 2.6, y: q.y - 3, width: 5.2, height: 3.5), cornerRadius: 1.3).fill() }
    if big { for t in title {
      let q = place(t.p), z = (t.name as NSString).size(withAttributes: [.font: UIFont.boldSystemFont(ofSize: 15)])
      CityMap.color(0x0B1420, 0.85).setFill(); UIBezierPath(roundedRect: CGRect(x: q.x - z.width / 2 - 10, y: q.y - 12, width: z.width + 20, height: 24), cornerRadius: 12).fill(); CityMap.text(t.name, q, 15, CityMap.color(t.tint)) } }
  }
  private func track(_ g: CGContext, _ l: Loop, _ w: CGFloat, _ c: UIColor) { g.setLineWidth(w); g.setStrokeColor(c.cgColor); g.addPath(CGPath(roundedRect: l.r, cornerWidth: l.bend, cornerHeight: l.bend, transform: nil)); g.strokePath() }
  static func disc(_ c: CGPoint, _ r: CGFloat, _ color: UIColor) { color.setFill(); UIBezierPath(ovalIn: CGRect(x: c.x - r, y: c.y - r, width: r * 2, height: r * 2)).fill() }
  static func text(_ s: String, _ c: CGPoint, _ size: CGFloat, _ color: UIColor) {
    let a: [NSAttributedString.Key: Any] = [.font: UIFont.boldSystemFont(ofSize: size), .foregroundColor: color], z = (s as NSString).size(withAttributes: a)
    (s as NSString).draw(at: CGPoint(x: c.x - z.width / 2, y: c.y - z.height / 2), withAttributes: a) }
  /// A disc with a drawing in it: bowl, joystick, shirt, cross, tower.
  func icon(_ c: CGPoint, _ kind: Int, _ q: CGFloat) {
    CityMap.disc(c, q * 1.18, CityMap.color(0x0B1420, 0.9)); CityMap.disc(c, q, CityMap.color(CityMap.shopTint[kind])); let s = q * 0.1, dark = CityMap.color(0x10151F); dark.setFill(); dark.setStroke()
    func rect(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat) { UIBezierPath(rect: CGRect(x: c.x + x * s, y: c.y + y * s, width: w * s, height: h * s)).fill() }
    func at(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: c.x + x * s, y: c.y + y * s) }
    switch kind {
    case 0:
      let b = UIBezierPath(arcCenter: c, radius: 5.2 * s, startAngle: 0, endAngle: .pi, clockwise: true); b.close(); b.fill(); rect(-2, 4, 4, 1.6)
      let l = UIBezierPath(); l.move(to: at(-1.5, -1)); l.addLine(to: at(4, -6)); l.move(to: at(0.8, -1)); l.addLine(to: at(5.6, -4.8)); l.lineWidth = 1.2 * s; l.stroke()
    case 1: CityMap.disc(at(0, -3.4), 2.3 * s, dark); rect(-0.8, -2, 1.6, 5); UIBezierPath(roundedRect: CGRect(x: c.x - 5 * s, y: c.y + 2 * s, width: 10 * s, height: 3.4 * s), cornerRadius: 1.4 * s).fill()
    case 2:
      let t = UIBezierPath(), pts: [CGPoint] = [at(-2, -5), at(-6, -2.6), at(-4.6, 0), at(-3, -1), at(-3, 5), at(3, 5), at(3, -1), at(4.6, 0), at(6, -2.6), at(2, -5)]
      t.move(to: pts[0]); for p in pts.dropFirst() { t.addLine(to: p) }; t.addQuadCurve(to: pts[0], controlPoint: at(0, -2.8)); t.close(); t.fill()
    case 3: rect(-1.7, -5, 3.4, 10); rect(-5, -1.7, 10, 3.4)
    case 5:
      UIBezierPath(roundedRect: CGRect(x: c.x - 6 * s, y: c.y - 0.8 * s, width: 12 * s, height: 3.8 * s), cornerRadius: 1.6 * s).fill()
      let t = UIBezierPath(); t.move(to: at(-4.4, 0)); t.addLine(to: at(-2.4, -3.8)); t.addLine(to: at(2, -3.8)); t.addLine(to: at(4.2, 0)); t.close(); t.fill()
      CityMap.disc(at(-3.3, 3.2), 1.5 * s, dark); CityMap.disc(at(3.3, 3.2), 1.5 * s, dark)
    default:
      rect(-3, -5.4, 6, 10.8); CityMap.color(CityMap.shopTint[4]).setFill()
      for i in 0..<3 { let y: CGFloat = -4 + CGFloat(i) * 3; rect(-1.9, y, 1.4, 1.6); rect(0.5, y, 1.4, 1.6) }
    }
  }
  func arrow(_ g: CGContext, _ c: CGPoint, _ turn: CGFloat, _ q: CGFloat) {
    g.saveGState(); g.translateBy(x: c.x, y: c.y); g.rotate(by: turn); let p = UIBezierPath(); p.move(to: CGPoint(x: 0, y: -q)); p.addLine(to: CGPoint(x: q * 0.72, y: q * 0.8)); p.addLine(to: CGPoint(x: 0, y: q * 0.42)); p.addLine(to: CGPoint(x: -q * 0.72, y: q * 0.8)); p.close()
    p.lineJoinStyle = .round; p.lineWidth = q * 0.42; CityMap.color(0x0B1420).setStroke(); p.stroke(); UIColor.white.setFill(); p.fill(); g.restoreGState() }
}

/// Round minimap that turns with the camera (small: true) or the whole map, dragged with one finger and zoomed with two.
final class MapView: UIView {
  static let size: CGFloat = 128, left: CGFloat = 12, top: CGFloat = 10
  private let map: CityMap, small: Bool
  var clock = "", onClose: (() -> Void)?
  private var seen: CGFloat = 62, turn: CGFloat = 0, middle = CGPoint.zero, k: CGFloat = 0.62
  init(_ map: CityMap, small: Bool) {
    self.map = map; self.small = small; super.init(frame: .zero); isOpaque = !small; backgroundColor = small ? .clear : CityMap.color(0x0C1C2E); contentMode = .redraw; isUserInteractionEnabled = !small
    if !small {
      let pan = UIPanGestureRecognizer(target: self, action: #selector(drag(_:))), pinch = UIPinchGestureRecognizer(target: self, action: #selector(zoom(_:))), tap = UITapGestureRecognizer(target: self, action: #selector(touch(_:)))
      for r in [pan, pinch, tap] as [UIGestureRecognizer] { addGestureRecognizer(r) } }
  }
  required init?(coder: NSCoder) { fatalError() }
  func centre() { middle = map.here; k = middle.x < 800 ? 1 : 0.62; setNeedsDisplay() }
  func step() {
    let want: CGFloat = map.driving ? 130 : map.indoors ? 34 : 62; seen += (want - seen) * 0.14
    turn += (map.heading - turn).remainder(dividingBy: 2 * .pi) * 0.6; setNeedsDisplay()
  }
  @objc private func drag(_ g: UIPanGestureRecognizer) { let t = g.translation(in: self); g.setTranslation(.zero, in: self); move(t.x / k, t.y / k) }
  private func move(_ x: CGFloat, _ y: CGFloat) { middle.x = max(-100, min(3300, middle.x - x)); middle.y = max(-650, min(1050, middle.y - y)); setNeedsDisplay() }
  @objc private func zoom(_ g: UIPinchGestureRecognizer) {
    let was = k, p = g.location(in: self); k = max(0.16, min(3, k * g.scale)); g.scale = 1; let f = 1 / was - 1 / k
    move(-(p.x - bounds.midX) * f, -(p.y - bounds.midY) * f) }
  private var cross: CGPoint { CGPoint(x: bounds.width - safeAreaInsets.right - 38, y: safeAreaInsets.top + 38) }
  @objc private func touch(_ g: UITapGestureRecognizer) { let p = g.location(in: self), c = cross; if hypot(p.x - c.x, p.y - c.y) < 40 { onClose?() } }

  override func draw(_ rect: CGRect) {
    guard map.ready, let g = UIGraphicsGetCurrentContext() else { return }
    if small { drawSmall(g) } else { drawBig(g) }
  }
  private func drawSmall(_ g: CGContext) {
    let R = MapView.size / 2, c = CGPoint(x: bounds.midX, y: R + 4), inner = R - 4
    CityMap.disc(CGPoint(x: c.x, y: c.y + 2), R + 1.5, UIColor(white: 0, alpha: 0.4))
    g.saveGState(); g.addEllipse(in: CGRect(x: c.x - inner, y: c.y - inner, width: inner * 2, height: inner * 2)); g.clip(); CityMap.color(0x0C1C2E).setFill(); g.fill(bounds)
    map.draw(g, c, at: map.here, scale: inner / seen, turn: -turn, reach: seen * 1.05, big: false)
    let cone = UIBezierPath(); cone.move(to: c); cone.addArc(withCenter: c, radius: inner * 0.62, startAngle: -122 * .pi / 180, endAngle: -58 * .pi / 180, clockwise: true); cone.close(); UIColor(white: 1, alpha: 0.2).setFill(); cone.fill()
    map.arrow(g, c, 0, 7.5); g.restoreGState()
    let d = CityMap.district(map.here.x, map.here.y), ink = d < 0 ? CityMap.color(0x4FE0C0) : CityMap.color(CityMap.tint[d]), r = R - 2.2
    let ring = UIBezierPath(arcCenter: c, radius: r, startAngle: 0, endAngle: 2 * .pi, clockwise: true); ring.lineWidth = 4.5; CityMap.color(0x0B1420, 0.95).setStroke(); ring.stroke(); ink.setStroke()
    for i in 0..<4 { let a: CGFloat = -turn - .pi / 2 + CGFloat(i) * .pi / 2, p = UIBezierPath(arcCenter: c, radius: r, startAngle: a + 0.245, endAngle: a + 1.327, clockwise: true); p.lineWidth = 2; p.lineCapStyle = .round; p.stroke() }
    for (i, s) in ["N", "E", "S", "O"].enumerated() {
      let a: CGFloat = -turn - .pi / 2 + CGFloat(i) * .pi / 2, p = CGPoint(x: c.x + cos(a) * r, y: c.y + sin(a) * r); if i == 0 { CityMap.disc(p, 7.5, CityMap.color(0x0B1420)) }
      CityMap.text(s, p, i == 0 ? 11.5 : 8.5, i == 0 ? .white : CityMap.color(0x9FB2D0)) }
    if !clock.isEmpty { let w = (clock as NSString).size(withAttributes: [.font: UIFont.boldSystemFont(ofSize: 11)]).width + 16; CityMap.color(0x0B1420, 0.9).setFill(); UIBezierPath(roundedRect: CGRect(x: c.x - w / 2, y: c.y + R - 9, width: w, height: 18), cornerRadius: 9).fill(); CityMap.text(clock, CGPoint(x: c.x, y: c.y + R), 11, .white) }
  }
  private func drawBig(_ g: CGContext) {
    CityMap.color(0x0C1C2E).setFill(); g.fill(bounds); let c = CGPoint(x: bounds.midX, y: bounds.midY)
    map.draw(g, c, at: middle, scale: k, turn: 0, reach: hypot(bounds.width, bounds.height) / 2 / k, big: true)
    map.arrow(g, CGPoint(x: c.x + (map.here.x - middle.x) * k, y: c.y + (map.here.y - middle.y) * k), map.heading, 11)
    let q = cross; CityMap.disc(q, 24, CityMap.color(0x0B1420, 0.95)); let x = UIBezierPath(); x.move(to: CGPoint(x: q.x - 7.5, y: q.y - 7.5)); x.addLine(to: CGPoint(x: q.x + 7.5, y: q.y + 7.5)); x.move(to: CGPoint(x: q.x - 7.5, y: q.y + 7.5)); x.addLine(to: CGPoint(x: q.x + 7.5, y: q.y - 7.5)); x.lineWidth = 3.4; x.lineCapStyle = .round; UIColor.white.setStroke(); x.stroke()
    let l = safeAreaInsets.left + 14, w = min(bounds.width - l - safeAreaInsets.right - 14, 464), y = bounds.height - safeAreaInsets.bottom - 50, step = (w - 16) / 5
    CityMap.color(0x0B1420, 0.9).setFill(); UIBezierPath(roundedRect: CGRect(x: l, y: y, width: w, height: 36), cornerRadius: 14).fill(); let font: CGFloat = w < 420 ? 10 : 12
    for i in 0..<5 { let at = l + 16 + CGFloat(i) * step; map.icon(CGPoint(x: at, y: y + 18), i, 8); (CityMap.shopNames[i] as NSString).draw(at: CGPoint(x: at + 12, y: y + 18 - font * 0.6), withAttributes: [.font: UIFont.systemFont(ofSize: font), .foregroundColor: UIColor.white]) }
  }
}

import UIKit

/// Same layout as the Android app (Controls.java): joystick on the left where the finger lands, drag on the right turns the camera, two fingers on the right zoom.
final class ParkControls: UIView {
  static let teal = UIColor(red: 0x4F/255, green: 0xE0/255, blue: 0xC0/255, alpha: 1), rose = UIColor(red: 1, green: 0x7F/255, blue: 0xA8/255, alpha: 1), ink = UIColor(red: 0x0B/255, green: 0x1A/255, blue: 0x1C/255, alpha: 1)
  var onSettings: (() -> Void)?
  var showInfo = true { didSet { setNeedsDisplay() } }
  var lookSpeed: CGFloat = 1
  var stickScale: CGFloat = 1 { didSet { setNeedsDisplay() } }
  var info = "" { didSet { if info != oldValue { setNeedsDisplay() } } }
  private var money = "", event = "", note = "", hush: Timer?
  /// Cyberbits: the balance and the last movement ("number:text"), shown for a moment below it.
  func setMoney(_ m: String, _ e: String) {
    if m == money, e == event { return }
    money = m
    if e != event {
      event = e; note = e.firstIndex(of: ":").map { String(e[e.index(after: $0)...]) } ?? ""
      hush?.invalidate(); hush = Timer.scheduledTimer(withTimeInterval: 2.6, repeats: false) { [weak self] _ in self?.note = ""; self?.setNeedsDisplay() }
    }
    setNeedsDisplay()
  }
  /// The sign Ƀ is missing from some fonts: a B is written and its bar is drawn.
  private func bits(_ t: String, _ c: CGPoint, _ size: CGFloat, _ color: UIColor, bold: Bool) {
    let f = bold ? UIFont.boldSystemFont(ofSize: size) : UIFont.systemFont(ofSize: size), a: [NSAttributedString.Key: Any] = [.font: f, .foregroundColor: color], s = t.replacingOccurrences(of: "\u{0243}", with: "B"), z = (s as NSString).size(withAttributes: a), o = CGPoint(x: c.x - z.width / 2, y: c.y - z.height / 2)
    (s as NSString).draw(at: o, withAttributes: a); color.setFill()
    for (k, ch) in t.enumerated() where ch == "\u{0243}" { let before: CGFloat = (String(s.prefix(k)) as NSString).size(withAttributes: a).width; UIBezierPath(rect: CGRect(x: o.x + before - 0.10 * size, y: o.y + f.ascender - 0.27 * size, width: 0.42 * size, height: 0.09 * size)).fill() }
  }
  private func pill(_ t: String, _ y: CGFloat, _ size: CGFloat, _ color: UIColor) {
    let a: [NSAttributedString.Key: Any] = [.font: UIFont.boldSystemFont(ofSize: size), .foregroundColor: color], s = t.replacingOccurrences(of: "\u{0243}", with: "B"), z = (s as NSString).size(withAttributes: a), r = CGRect(x: L + beside, y: T + y, width: z.width + 24, height: size + 11)
    UIColor(red: 8/255, green: 16/255, blue: 19/255, alpha: 0.75).setFill(); UIBezierPath(roundedRect: r, cornerRadius: r.height / 2).fill()
    (s as NSString).draw(at: CGPoint(x: r.minX + 12, y: r.midY - z.height / 2), withAttributes: a)
    color.setFill(); let base: CGFloat = r.midY - z.height / 2 + UIFont.boldSystemFont(ofSize: size).ascender
    for (k, ch) in t.enumerated() where ch == "\u{0243}" {
      let before: CGFloat = (String(s.prefix(k)) as NSString).size(withAttributes: a).width, x: CGFloat = r.minX + 12 + before
      UIBezierPath(rect: CGRect(x: x - 0.10 * size, y: base - 0.27 * size, width: 0.42 * size, height: 0.09 * size)).fill() }
  }
  private func drawMoney() {
    if money.isEmpty { return }
    pill(money, 12, 17, UIColor(red: 0x2F/255, green: 0xE3/255, blue: 1, alpha: 1))
    if !note.isEmpty { pill(note, 46, 15, note.hasPrefix("No") ? Self.rose : note.hasPrefix("+") ? Self.teal : .white) }
  }
  // ---- map: drawn by its own view, next to which the balance goes; talking: a card at the bottom; what others say: bubbles
  var onMap: (() -> Void)?
  private var beside: CGFloat { MapView.left + MapView.size + 10 }
  var mapFrame: CGRect { CGRect(x: L + MapView.left - 6, y: T + MapView.top - 4, width: MapView.size + 12, height: MapView.size + 20) }
  private struct Bubble { let p: CGPoint, k: CGFloat, s: String }
  private var talk = "", who = "", line = "", options: [String] = [], spots: [CGRect] = [], typed: CGFloat = 0, pressed: Int?, over = "", bubbles: [Bubble] = []
  private var talking: Bool { !talk.isEmpty }
  private func setTalk(_ t: String) {
    if t == talk { return }
    let fresh = talk.isEmpty; talk = t; pressed = nil; let p = t.components(separatedBy: "\t"); who = p[0]; line = p.count > 1 ? p[1] : ""; options = Array(p.dropFirst(2).prefix(6)); typed = 0
    if fresh { reset() }; setNeedsDisplay()
  }
  private func setCaptions(_ s: String) {
    if s == over { return }
    over = s; bubbles = []
    for l in s.split(separator: "\n") { let p = l.split(separator: "|", maxSplits: 3).map(String.init); if p.count == 4, let x = Double(p[0]), let y = Double(p[1]), let k = Double(p[2]) { bubbles.append(Bubble(p: CGPoint(x: x, y: y), k: CGFloat(k), s: p[3])) } }
    setNeedsDisplay()
  }
  private func block(_ s: String, _ font: UIFont, _ room: CGFloat) -> CGSize { let r = (s as NSString).boundingRect(with: CGSize(width: room, height: 900), options: .usesLineFragmentOrigin, attributes: [.font: font], context: nil); return CGSize(width: ceil(r.width), height: ceil(r.height)) }
  private func drawBubbles() {
    let centre = NSMutableParagraphStyle(); centre.alignment = .center
    for b in bubbles {
      let f = UIFont.systemFont(ofSize: 13.5 * b.k), z = block(b.s, f, 190), w = z.width + 22 * b.k, h = z.height + 12 * b.k, x = max(w / 2 + 6, min(bounds.width - w / 2 - 6, b.p.x * bounds.width)), y = max(h + 8, b.p.y * bounds.height), r = CGRect(x: x - w / 2, y: y - h, width: w, height: h)
      if r.intersects(mapFrame) { continue }
      CityMap.color(0x0B1420, 0.85).setFill(); UIBezierPath(roundedRect: r, cornerRadius: 12 * b.k).fill(); let t = UIBezierPath(); t.move(to: CGPoint(x: x - 6, y: y - 1)); t.addLine(to: CGPoint(x: x + 6, y: y - 1)); t.addLine(to: CGPoint(x: x, y: y + 7)); t.close(); t.fill()
      (b.s as NSString).draw(with: CGRect(x: r.midX - z.width / 2 - 1, y: r.minY + 6 * b.k, width: z.width + 2, height: z.height + 2), options: .usesLineFragmentOrigin, attributes: [.font: f, .foregroundColor: UIColor.white, .paragraphStyle: centre], context: nil) }
  }
  private func drawTalk() {
    let w = min(W - L - 24, 760), x = L + (W - L - w) / 2, pad: CGFloat = 16, n = options.count, wideCard = wide && w > 640
    let cols = wide ? min(wideCard ? 5 : 3, max(1, n)) : n > 3 ? 2 : 1, rows = n == 0 ? 0 : (n + cols - 1) / cols, bh: CGFloat = 40, gap: CGFloat = 8, f = UIFont.systemFont(ofSize: 16), z = block(line, f, w - 2 * pad), h = 22 + z.height + 10 + CGFloat(rows) * (bh + gap) + 8, y = H - h - 10
    CityMap.color(0x0B1420, 0.9).setFill(); UIBezierPath(roundedRect: CGRect(x: x, y: y, width: w, height: h), cornerRadius: 20).fill()
    let nw = (who as NSString).size(withAttributes: [.font: UIFont.boldSystemFont(ofSize: 13.5)]).width + 24, tag = CGRect(x: x + pad - 4, y: y - 12, width: nw, height: 26); Self.teal.setFill(); UIBezierPath(roundedRect: tag, cornerRadius: 13).fill(); text(who, CGPoint(x: tag.midX, y: tag.midY), 13.5, Self.ink, bold: true)
    (String(line.prefix(Int(typed))) as NSString).draw(with: CGRect(x: x + pad, y: y + 22, width: w - 2 * pad, height: z.height + 2), options: .usesLineFragmentOrigin, attributes: [.font: f, .foregroundColor: UIColor.white], context: nil)
    spots = []
    for i in 0..<n {
      let row = i / cols, inRow = min(cols, n - row * cols), bw = (w - 2 * pad - CGFloat(inRow - 1) * gap) / CGFloat(inRow), bx = x + pad + CGFloat(i % cols) * (bw + gap), by = y + 22 + z.height + 10 + CGFloat(row) * (bh + gap), r = CGRect(x: bx, y: by, width: bw, height: bh); spots.append(r)
      let on = pressed == i, back: UIColor = on ? Self.teal : i == n - 1 ? CityMap.color(0x26313F) : CityMap.color(0x1D3B45); back.setFill(); UIBezierPath(roundedRect: r, cornerRadius: 13).fill()
      var size: CGFloat = 14.5; while size > 10, (options[i] as NSString).size(withAttributes: [.font: UIFont.systemFont(ofSize: size)]).width > bw - 14 { size -= 0.5 }
      bits(options[i], CGPoint(x: r.midX, y: r.midY), size, on ? Self.ink : .white, bold: false) }
  }
  private var stick: UITouch?, look: UITouch?, look2: UITouch?, wheel: UITouch?, gas: UITouch?, brake: UITouch?, hand: UITouch?
  private var s0 = CGPoint.zero, knob = CGPoint.zero, last = CGPoint.zero, spread: CGFloat = 0, wheelX0: CGFloat = 0, steer: CGFloat = 0
  private var up = false, down = false
  private var car = [Float](repeating: 0, count: 9), place = [Float](repeating: 0, count: 6)
  private var timer: Timer?
  private var near: Bool { car[0] > 0 }
  private var driving = false

  override init(frame: CGRect) { super.init(frame: frame); isMultipleTouchEnabled = true; isOpaque = false; backgroundColor = .clear; contentMode = .redraw }
  required init?(coder: NSCoder) { fatalError() }

  func start() { timer?.invalidate(); timer = Timer.scheduledTimer(withTimeInterval: 0.06, repeats: true) { [weak self] _ in self?.tick() } }
  func reset() { stick = nil; look = nil; look2 = nil; wheel = nil; gas = nil; brake = nil; hand = nil; steer = 0; up = false; down = false; NXPark.moveX(0, y: 0); send(); setNeedsDisplay() }
  private func tick() {
    var c = car, p = place; for i in 0..<9 { c[i] = NXPark.car(Int32(i)) }; for i in 0..<6 { p[i] = NXPark.place(Int32(i)) }
    setTalk(NXPark.dialog()); setCaptions(NXPark.captions()); if talking, Int(typed) < line.count { typed += 3.4; setNeedsDisplay() }
    var same = p == place; for i in [0, 3, 4, 7, 8] where c[i] != car[i] { same = false }; car = c; place = p
    if (c[1] > 0) != driving { driving = c[1] > 0; reset() } else if !same { setNeedsDisplay() }
  }
  private func send() { NXPark.driveSteer(Float(steer), gas: gas != nil ? 1 : 0, brake: brake != nil ? 1 : 0, hand: hand != nil) }

  // ---- places, measured from the safe edges (notch, home bar)
  private var L: CGFloat { safeAreaInsets.left }
  private var W: CGFloat { bounds.width - safeAreaInsets.right }
  private var H: CGFloat { bounds.height - safeAreaInsets.bottom * 0.5 }
  private var T: CGFloat { safeAreaInsets.top * 0.8 }
  private var wide: Bool { bounds.width > bounds.height }
  private func spot(_ i: Int) -> CGPoint { if i == 0 { return CGPoint(x: W - 72, y: H - 96) }; if i == 2, wide { return CGPoint(x: W - 112, y: T + 70) }; let y: CGFloat = CGFloat(i) * 70; return CGPoint(x: W - 44, y: T + y) }        // 0 jump, 1 settings, 2 camera
  private func radius(_ i: Int) -> CGFloat { i == 0 ? 42 : 28 }
  private var act: CGPoint { CGPoint(x: spot(0).x, y: spot(0).y - 104) }
  private var wheelC: CGPoint { CGPoint(x: L + 92, y: H - 112) }
  private func pedal(_ g: Bool) -> CGRect { let h: CGFloat = g ? 138 : 104, right: CGFloat = g ? 80 : 154; return CGRect(x: W - right, y: H - 34 - h, width: 62, height: h) }
  private func side(_ i: Int) -> CGPoint {   // 0 handbrake, 1 camera, 2 lights, 3 get out
    if i == 0 { return CGPoint(x: W - 123, y: H - 172) }
    if !wide { let y: CGFloat = 140 + CGFloat(i - 1) * 64; return CGPoint(x: W - 44, y: T + y) }
    let x: CGFloat = i == 1 ? W - 108 : i == 2 ? L + 330 : L + 268, y: CGFloat = i == 1 ? 70 : 42
    return CGPoint(x: x, y: T + y) }
  private func gear(_ k: CGFloat) -> CGPoint { wide ? CGPoint(x: L + 236 + k * 60, y: H - 62) : CGPoint(x: wheelC.x + k * 62, y: H - 220) }
  private func hit(_ p: CGPoint, _ c: CGPoint, _ r: CGFloat) -> Bool { hypot(p.x - c.x, p.y - c.y) < r }

  // ---- lift: one button per storey, from the bottom up; the roof is the last one
  private var panel: Bool { place[1] > 0 && place[3] > 0 }
  private var cols: Int { wide ? 6 : 4 }
  private var levels: Int { Int(place[3]) + 2 }
  private var rows: Int { (levels + cols - 1) / cols }
  private var panelR: CGRect {
    let w: CGFloat = CGFloat(cols) * 58 + 20, full: CGFloat = CGFloat(rows) * 58 + 52, h: CGFloat = place[2] > 0 ? 52 : full, off: CGFloat = wide ? 0 : 22, y: CGFloat = wide ? 16 : 150
    return CGRect(x: (bounds.width - w) / 2 - off, y: T + y, width: w, height: h) }
  private func level(_ i: Int) -> CGPoint {
    let r = panelR, cx: CGFloat = CGFloat(i % cols) * 58 + 39, cy: CGFloat = CGFloat(rows - 1 - i / cols) * 58 + 71
    return CGPoint(x: r.minX + cx, y: r.minY + cy) }
  private func levelTouch(_ p: CGPoint) -> Bool {
    guard panel else { return false }
    if place[2] == 0 { for i in 0..<levels where hit(p, level(i), 29) { if i != Int(place[4]) { NXPark.go(toFloor: Int32(i)) }; return true } }
    return panelR.contains(p) }

  override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
    if talking { if let p = touches.first?.location(in: self) { pressed = spots.firstIndex { $0.contains(p) }; if pressed == nil { typed = 9999 } }; setNeedsDisplay(); return }
    for t in touches {
      let p = t.location(in: self)
      if hit(p, CGPoint(x: L + MapView.left + MapView.size / 2, y: T + MapView.top + MapView.size / 2), MapView.size / 2) { onMap?(); continue }
      if driving {
        if hit(p, spot(1), 36) { onSettings?() }
        else if hit(p, side(0), 32), hand == nil { hand = t }
        else if hit(p, side(1), 32) { NXPark.camera() } else if hit(p, side(2), 32) { NXPark.lamps() } else if hit(p, side(3), 32) { NXPark.action() }
        else if hit(p, gear(1), 30) { up = true; NXPark.shift(1) } else if hit(p, gear(-1), 30) { down = true; NXPark.shift(-1) } else if hit(p, gear(0), 28) { NXPark.manual() }
        else if grown(pedal(true)).contains(p), gas == nil { gas = t } else if grown(pedal(false)).contains(p), brake == nil { brake = t }
        else if p.x < bounds.width * 0.5, p.y > H - 230, wheel == nil { wheel = t; wheelX0 = p.x }
        else if look == nil { look = t; last = p } else if look2 == nil { look2 = t; spread = 0 }
      } else {
        if levelTouch(p) { continue }
        if near, hit(p, act, 50) { NXPark.action() } else if !near, place[0] >= 1, place[0] != 4, hit(p, act, 50) { NXPark.use() }
        else if hit(p, spot(0), 50) { NXPark.jump() } else if hit(p, spot(1), 36) { onSettings?() } else if hit(p, spot(2), 36) { NXPark.camera() }
        else if p.x < bounds.width * 0.45, stick == nil { stick = t; s0 = p; knob = p } else if look == nil { look = t; last = p } else if look2 == nil { look2 = t; spread = 0 }
      }
    }
    if driving { send() }; setNeedsDisplay()
  }
  private func grown(_ r: CGRect) -> CGRect { CGRect(x: r.minX - 6, y: r.minY - 6, width: r.width + 12, height: r.height + 36) }

  override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
    if let t = stick, touches.contains(t) {
      let r = 56 * stickScale, p = t.location(in: self); var dx = p.x - s0.x, dy = p.y - s0.y; let l = hypot(dx, dy); if l > r { dx *= r / l; dy *= r / l }
      knob = CGPoint(x: s0.x + dx, y: s0.y + dy); NXPark.moveX(Float(dx / r), y: Float(-dy / r)); setNeedsDisplay() }
    if let t = wheel, touches.contains(t) { let v = max(-1, min(1, (t.location(in: self).x - wheelX0) / (64 * stickScale))); steer = (v < 0 ? -1 : 1) * pow(abs(v), 1.35); setNeedsDisplay() }
    if let t = gas, brake == nil, pedal(false).contains(t.location(in: self)) { brake = t; gas = nil; setNeedsDisplay() }          // the finger may slide from one pedal to the other
    else if let t = brake, gas == nil, pedal(true).contains(t.location(in: self)) { gas = t; brake = nil; setNeedsDisplay() }
    if let a = look {
      let p = a.location(in: self)
      if let b = look2 { let q = b.location(in: self), d = hypot(p.x - q.x, p.y - q.y); if spread > 0, d > 0 { NXPark.zoom(Float(d / spread)) }; spread = d }
      else if touches.contains(a) { NXPark.lookX(Float((p.x - last.x) * lookSpeed), y: Float((p.y - last.y) * lookSpeed)) }
      last = p }
    if driving { send() }
  }
  override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
    if talking { if let i = pressed, i < spots.count, let p = touches.first?.location(in: self), spots[i].contains(p) { NXPark.answer(Int32(i)) }; pressed = nil; setNeedsDisplay(); return }
    up = false; down = false
    for t in touches {
      if t === stick { stick = nil; NXPark.moveX(0, y: 0) }
      if t === wheel { wheel = nil; steer = 0 }
      if t === gas { gas = nil }; if t === brake { brake = nil }; if t === hand { hand = nil }
      if t === look || t === look2 { let keep = t === look ? look2 : look; look = keep; look2 = nil; if let k = keep { last = k.location(in: self) } }
    }
    if driving { send() }; setNeedsDisplay()
  }
  override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) { touchesEnded(touches, with: event) }

  // ---- drawing
  private func text(_ s: String, _ c: CGPoint, _ size: CGFloat, _ color: UIColor, bold: Bool = false) {
    let a: [NSAttributedString.Key: Any] = [.font: bold ? UIFont.boldSystemFont(ofSize: size) : UIFont.systemFont(ofSize: size), .foregroundColor: color]; let z = (s as NSString).size(withAttributes: a)
    (s as NSString).draw(at: CGPoint(x: c.x - z.width / 2, y: c.y - z.height / 2), withAttributes: a) }
  private func disc(_ c: CGPoint, _ r: CGFloat, _ color: UIColor) { color.setFill(); UIBezierPath(ovalIn: CGRect(x: c.x - r, y: c.y - r, width: 2 * r, height: 2 * r)).fill() }
  private func button(_ c: CGPoint, _ r: CGFloat, _ s: String, _ size: CGFloat, _ bg: UIColor, _ fg: UIColor = .white) { disc(c, r, bg); text(s, c, size, fg) }
  private let shade = UIColor(white: 0, alpha: 0.45)
  private func icon() {
    let c = spot(1), hex = UIBezierPath(); for k in 0..<6 { let a = CGFloat.pi / 3 * CGFloat(k) - .pi / 2, p = CGPoint(x: c.x + 27 * cos(a), y: c.y + 27 * sin(a)); if k == 0 { hex.move(to: p) } else { hex.addLine(to: p) } }; hex.close()
    UIColor(red: 0x06/255, green: 0x20/255, blue: 0x24/255, alpha: 0.8).setFill(); hex.fill(); hex.lineWidth = 3; hex.lineJoinStyle = .round; Self.teal.setStroke(); hex.stroke()
    let n = UIBezierPath(); n.move(to: CGPoint(x: c.x - 7.5, y: c.y + 9.5)); n.addLine(to: CGPoint(x: c.x - 7.5, y: c.y - 9.5)); n.addLine(to: CGPoint(x: c.x + 7.5, y: c.y + 9.5)); n.addLine(to: CGPoint(x: c.x + 7.5, y: c.y - 9.5)); n.lineWidth = 4; n.lineCapStyle = .round; n.lineJoinStyle = .round; UIColor.white.setStroke(); n.stroke() }

  override func draw(_ rect: CGRect) {
    if talking { drawBubbles(); drawMoney(); drawTalk(); return }
    drawBubbles()
    if driving { drawCar() } else {
      let c = stick != nil ? s0 : CGPoint(x: L + 96, y: H - 120); disc(c, 56 * stickScale, UIColor(white: 1, alpha: 0.2)); disc(stick != nil ? knob : c, 24 * stickScale, UIColor(white: 1, alpha: 0.6))
      button(spot(0), 42, "Saltar", 13, UIColor(white: 0, alpha: 0.4)); button(spot(2), 28, "Cámara", 11, UIColor(white: 0, alpha: 0.4)); icon()
      if near { button(act, 42, "Subir", 15, Self.teal.withAlphaComponent(0.9), Self.ink) }
      else if place[0] >= 1 {
        let q = min(6, Int(place[0])), name = ["", "Abrir", "Cerrar", "Ascensor", "Ya viene", "Comprar", "Hablar"][q], size: CGFloat = q > 2 ? 13.5 : 15
        let back: UIColor = q == 4 ? UIColor(white: 0, alpha: 0.6) : Self.teal.withAlphaComponent(0.9), front: UIColor = q == 4 ? .white : Self.ink
        button(act, 42, name, size, back, front) }
      if panel { drawPanel() } }
    drawMoney()
    if showInfo, !info.isEmpty {
      let inCar = driving && wide, x: CGFloat = L + beside, end: CGFloat = inCar ? bounds.width * 0.5 : W - 94, room: CGFloat = end - x, sh = NSShadow(); sh.shadowColor = UIColor(white: 0, alpha: 0.7); sh.shadowOffset = CGSize(width: 1, height: 1)
      (info as NSString).draw(with: CGRect(x: x, y: T + (note.isEmpty ? 46 : 80), width: max(60, room), height: 200), options: .usesLineFragmentOrigin, attributes: [.font: UIFont.systemFont(ofSize: 11), .foregroundColor: UIColor.white, .shadow: sh], context: nil) }
  }
  private func drawPanel() {
    let r = panelR, go = place[2] > 0; UIColor(red: 0x08/255, green: 0x10/255, blue: 0x13/255, alpha: 0.8).setFill(); UIBezierPath(roundedRect: r, cornerRadius: 18).fill()
    let to: String = place[5] > place[3] ? "la terraza" : place[5] == 0 ? "planta baja" : "piso \(Int(place[5]))"
    let verb: String = place[5] > place[4] ? "Subiendo a " : place[5] < place[4] ? "Bajando a " : "Llegando a "
    text(go ? verb + to : "¿A qué piso vas?", CGPoint(x: r.midX, y: r.minY + 25), 16, .white); if go { return }
    let plain = UIColor(red: 0.11, green: 0.17, blue: 0.19, alpha: 1), roof = Int(place[3])
    for i in 0..<levels {
      let here = i == Int(place[4]), size: CGFloat = i == 0 || i > roof ? 17 : 19, name: String = i == 0 ? "PB" : i > roof ? "T" : "\(i)"
      let back: UIColor = here ? Self.teal : plain, front: UIColor = here ? Self.ink : .white
      button(level(i), 25, name, size, back, front) } }
  private func drawPedal(_ g: Bool, _ on: Bool) {
    let r = pedal(g), green = UIColor(red: 0.17, green: 0.72, blue: 0.60, alpha: 0.8), red = UIColor(red: 0.85, green: 0.27, blue: 0.37, alpha: 0.8)
    let back: UIColor = !on ? shade : g ? green : red; back.setFill(); UIBezierPath(roundedRect: r, cornerRadius: 14).fill()
    UIColor(white: 1, alpha: on ? 0.4 : 0.2).setFill(); let top: CGFloat = g ? 20 : 22, bars = g ? 5 : 3
    for k in 0..<bars { let y: CGFloat = r.minY + top + CGFloat(k) * 17; UIBezierPath(roundedRect: CGRect(x: r.minX + 13, y: y, width: r.width - 26, height: 6), cornerRadius: 3).fill() }
    let name: String = g ? "Acelerar" : car[3] == 1 ? "Atrás" : "Freno"; text(name, CGPoint(x: r.midX, y: r.maxY - 16), 12, .white) }
  private func drawCar() {
    guard let c = UIGraphicsGetCurrentContext() else { return }
    c.saveGState(); c.translateBy(x: wheelC.x, y: wheelC.y); c.rotate(by: steer * 100 * .pi / 180); c.setLineCap(.round); let ring = CGRect(x: -62, y: -62, width: 124, height: 124), white = UIColor(white: 1, alpha: wheel != nil ? 0.95 : 0.7)
    c.setStrokeColor(UIColor(white: 0, alpha: 0.35).cgColor); c.setLineWidth(17); c.strokeEllipse(in: ring); c.setStrokeColor(white.cgColor); c.setLineWidth(9); c.strokeEllipse(in: ring); c.setLineWidth(8)
    let spokes: [CGPoint] = [CGPoint(x: -62, y: 0), CGPoint(x: -18, y: 0), CGPoint(x: 18, y: 0), CGPoint(x: 62, y: 0), CGPoint(x: 0, y: 16), CGPoint(x: 0, y: 62)]
    for k in stride(from: 0, to: 6, by: 2) { c.move(to: spokes[k]); c.addLine(to: spokes[k + 1]); c.strokePath() }
    disc(.zero, 20, UIColor(red: 0x10/255, green: 0x22/255, blue: 0x26/255, alpha: 0.9)); text("N", .zero, 20, Self.teal, bold: true); disc(CGPoint(x: 0, y: -62), 4, Self.rose); c.restoreGState()
    drawPedal(false, brake != nil); drawPedal(true, gas != nil)
    let bright = Self.teal.withAlphaComponent(0.9), lit = car[4] > 0, skid: UIColor = hand != nil ? Self.rose.withAlphaComponent(0.9) : shade
    button(side(0), 26, "Derrape", 10.5, skid); button(side(1), 26, "Cámara", 10.5, shade); button(side(2), 26, "Luces", 11, lit ? bright : shade, lit ? Self.ink : .white); button(side(3), 26, "Bajar", 11, shade); icon()
    button(gear(-1), 26, "−", 28, down ? bright : shade); button(gear(1), 26, "+", 28, up ? bright : shade)
    let m = gear(0), man = car[8] > 0; UIColor(red: 0x06/255, green: 0x0B/255, blue: 0x0E/255, alpha: 0.6).setFill(); UIBezierPath(roundedRect: CGRect(x: m.x - 27, y: m.y - 26, width: 54, height: 52), cornerRadius: 12).fill()
    let number: String = car[3] == 0 ? "P" : car[3] == 1 ? "R" : "\(Int(car[7]))"
    text(number, CGPoint(x: m.x, y: m.y - 6), 23, .white, bold: true); text(man ? "Manual" : "Auto", CGPoint(x: m.x, y: m.y + 15), 10.5, man ? Self.rose : Self.teal) }
}

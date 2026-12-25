import UIKit

/// Settings sheet (SettingsPanel.java): slides over the lower part, the park keeps running above it.
final class ParkSettings: UIView {
  private let blue = UIColor(red: 0x1F/255, green: 0x6F/255, blue: 0xD6/255, alpha: 1), ink = UIColor(red: 0x14/255, green: 0x23/255, blue: 0x3A/255, alpha: 1), soft = UIColor(red: 0xE8/255, green: 0xEE/255, blue: 0xF6/255, alpha: 1), grey = UIColor(red: 0x4A/255, green: 0x5A/255, blue: 0x72/255, alpha: 1)
  private let names = ["Gráficos", "Sonido", "Controles", "Mundo"], modes = [("Fluido", "Más fps, menos detalle"), ("Medio", "La resolución se ajusta sola"), ("Nítido", "Siempre en resolución completa"), ("Máximo", "Reflejos y brillos. Puede ir lento")]
  private unowned let controls: ParkControls
  private let prefs = UserDefaults.standard, body = UIStackView()
  private var tabs: [UIButton] = [], tab = 0, actions: [ObjectIdentifier: (Float) -> Void] = [:]

  init(controls: ParkControls) {
    self.controls = controls; super.init(frame: .zero)
    prefs.register(defaults: ["detalle": 1, "sombras": true, "nitidez": Float(0.7), "datos": true, "volumen": Float(0.8), "camara": Float(0.5), "joystick": Float(0.5), "clima": 0])
    backgroundColor = .white; layer.cornerRadius = 24; layer.maskedCorners = [.layerMinXMinYCorner, .layerMaxXMinYCorner]
    let title = label("Configuración", 21, ink, bold: true), done = plain("Listo", ink, .white); done.addAction(UIAction { [weak self] _ in self?.toggle() }, for: .touchUpInside); done.widthAnchor.constraint(equalToConstant: 84).isActive = true; done.heightAnchor.constraint(equalToConstant: 44).isActive = true; done.layer.cornerRadius = 22
    let head = UIStackView(arrangedSubviews: [title, done]), row = UIStackView(); row.distribution = .fillEqually; row.spacing = 6
    for (i, n) in names.enumerated() { let b = plain(n, soft, ink); b.heightAnchor.constraint(equalToConstant: 46).isActive = true; b.addAction(UIAction { [weak self] _ in self?.open(i) }, for: .touchUpInside); tabs.append(b); row.addArrangedSubview(b) }
    body.axis = .vertical; body.spacing = 10
    let scroll = UIScrollView(); scroll.addSubview(body); body.translatesAutoresizingMaskIntoConstraints = false
    let fit = scroll.heightAnchor.constraint(equalTo: body.heightAnchor); fit.priority = .defaultLow
    NSLayoutConstraint.activate([body.topAnchor.constraint(equalTo: scroll.contentLayoutGuide.topAnchor), body.bottomAnchor.constraint(equalTo: scroll.contentLayoutGuide.bottomAnchor), body.leadingAnchor.constraint(equalTo: scroll.contentLayoutGuide.leadingAnchor), body.trailingAnchor.constraint(equalTo: scroll.contentLayoutGuide.trailingAnchor), body.widthAnchor.constraint(equalTo: scroll.frameLayoutGuide.widthAnchor), fit])
    let all = UIStackView(arrangedSubviews: [head, row, scroll]); all.axis = .vertical; all.spacing = 12; all.translatesAutoresizingMaskIntoConstraints = false; addSubview(all); let g = safeAreaLayoutGuide
    NSLayoutConstraint.activate([all.topAnchor.constraint(equalTo: topAnchor, constant: 14), all.leadingAnchor.constraint(equalTo: g.leadingAnchor, constant: 18), all.trailingAnchor.constraint(equalTo: g.trailingAnchor, constant: -18), all.bottomAnchor.constraint(equalTo: g.bottomAnchor, constant: -10)])
    controls.showInfo = prefs.bool(forKey: "datos"); controls.lookSpeed = camera(prefs.float(forKey: "camara")); controls.stickScale = stick(prefs.float(forKey: "joystick"))
  }
  required init?(coder: NSCoder) { fatalError() }
  func apply() { NXPark.setDetail(Int32(prefs.integer(forKey: "detalle")), shadows: prefs.bool(forKey: "sombras"), sharpness: prefs.float(forKey: "nitidez")); NXPark.setVolume(prefs.float(forKey: "volumen")); NXPark.setWeather(Int32(prefs.integer(forKey: "clima"))) }
  func toggle() { if isHidden { open(tab) }; isHidden.toggle() }
  private func camera(_ v: Float) -> CGFloat { CGFloat(pow(3, v * 2 - 1)) }
  private func stick(_ v: Float) -> CGFloat { CGFloat(0.7 + 0.6 * v) }

  private func open(_ k: Int) {
    tab = k; for (i, b) in tabs.enumerated() { b.backgroundColor = i == k ? blue : soft; b.setTitleColor(i == k ? .white : ink, for: .normal) }
    body.arrangedSubviews.forEach { $0.removeFromSuperview() }; actions = [:]
    let percent: (Float) -> String = { "\(Int(($0 * 100).rounded())) %" }
    switch k {
    case 0:
      let now = prefs.integer(forKey: "detalle")
      for (i, m) in modes.enumerated() {
        let b = UIButton(type: .custom), n = label(m.0, 16, ink, bold: true), d = label(m.1, 13, grey); d.textAlignment = .right; let s = UIStackView(arrangedSubviews: [n, d]); s.isUserInteractionEnabled = false; s.translatesAutoresizingMaskIntoConstraints = false; b.addSubview(s)
        b.layer.cornerRadius = 12; b.layer.borderWidth = 2; b.layer.borderColor = (i == now ? blue : UIColor(red: 0xD3/255, green: 0xDC/255, blue: 0xE8/255, alpha: 1)).cgColor; b.backgroundColor = i == now ? UIColor(red: 0xEA/255, green: 0xF2/255, blue: 0xFD/255, alpha: 1) : .white; b.heightAnchor.constraint(equalToConstant: 48).isActive = true; b.accessibilityLabel = m.0
        NSLayoutConstraint.activate([s.leadingAnchor.constraint(equalTo: b.leadingAnchor, constant: 14), s.trailingAnchor.constraint(equalTo: b.trailingAnchor, constant: -14), s.centerYAnchor.constraint(equalTo: b.centerYAnchor)])
        b.addAction(UIAction { [weak self] _ in self?.prefs.set(i, forKey: "detalle"); self?.apply(); self?.open(0) }, for: .touchUpInside); body.addArrangedSubview(b) }
      check("Sombras", "sombras") { [weak self] _ in self?.apply() }; slider("Nitidez", "nitidez", percent) { [weak self] _ in self?.apply() }; check("Mostrar fps y datos", "datos") { [weak self] v in self?.controls.showInfo = v }
    case 1: slider("Volumen", "volumen", percent) { [weak self] _ in self?.apply() }
    case 2: slider("Velocidad de la cámara", "camara", percent) { [weak self] v in guard let s = self else { return }; s.controls.lookSpeed = s.camera(v) }; slider("Tamaño del joystick", "joystick", percent) { [weak self] v in guard let s = self else { return }; s.controls.stickScale = s.stick(v) }
    default:
      let now = prefs.integer(forKey: "clima"), row = UIStackView(); row.distribution = .fillProportionally; row.spacing = 5
      for (i, n) in ["Cambia solo", "Despejado", "Nublado", "Lluvia", "Tormenta"].enumerated() {
        let b = plain(n, i == now ? blue : soft, i == now ? .white : ink); b.titleLabel?.font = .boldSystemFont(ofSize: 12); b.titleLabel?.minimumScaleFactor = 0.7; b.heightAnchor.constraint(equalToConstant: 44).isActive = true
        b.addAction(UIAction { [weak self] _ in self?.prefs.set(i, forKey: "clima"); NXPark.setWeather(Int32(i)); self?.open(3) }, for: .touchUpInside); row.addArrangedSubview(b) }
      body.addArrangedSubview(label("Clima", 16, ink)); body.addArrangedSubview(row)
      bar("Hora del día", NXPark.hour() / 24, { let m = min(1437, Int(($0 * 1440).rounded())); return String(format: "%02d:%02d", m / 60, m % 60) }) { NXPark.setHour(min($0 * 24, 23.95)) }
    }
  }
  private func label(_ s: String, _ z: CGFloat, _ c: UIColor, bold: Bool = false) -> UILabel { let l = UILabel(); l.text = s; l.font = bold ? .boldSystemFont(ofSize: z) : .systemFont(ofSize: z); l.textColor = c; l.adjustsFontSizeToFitWidth = true; l.minimumScaleFactor = 0.7; return l }
  private func plain(_ s: String, _ bg: UIColor, _ fg: UIColor) -> UIButton { let b = UIButton(type: .custom); b.setTitle(s, for: .normal); b.setTitleColor(fg, for: .normal); b.titleLabel?.font = .boldSystemFont(ofSize: 14); b.titleLabel?.adjustsFontSizeToFitWidth = true; b.backgroundColor = bg; b.layer.cornerRadius = 12; return b }
  private func check(_ n: String, _ key: String, _ set: @escaping (Bool) -> Void) {
    let s = UISwitch(); s.isOn = prefs.bool(forKey: key); s.onTintColor = blue; s.accessibilityLabel = n; s.addAction(UIAction { [weak self, weak s] _ in guard let on = s?.isOn else { return }; self?.prefs.set(on, forKey: key); set(on) }, for: .valueChanged); let r = UIStackView(arrangedSubviews: [label(n, 16, ink), s]); r.alignment = .center; r.heightAnchor.constraint(equalToConstant: 44).isActive = true; body.addArrangedSubview(r) }
  private func slider(_ n: String, _ key: String, _ show: @escaping (Float) -> String, _ set: @escaping (Float) -> Void) { bar(n, prefs.float(forKey: key), show) { [weak self] v in self?.prefs.set(v, forKey: key); set(v) } }
  private func bar(_ n: String, _ v: Float, _ show: @escaping (Float) -> String, _ set: @escaping (Float) -> Void) {
    let val = label(show(v), 16, ink, bold: true), s = UISlider(); val.setContentHuggingPriority(.required, for: .horizontal); s.value = v; s.minimumTrackTintColor = blue; s.accessibilityLabel = n; s.addAction(UIAction { [weak s] _ in guard let x = s?.value else { return }; val.text = show(x); set(x) }, for: .valueChanged)
    body.addArrangedSubview(UIStackView(arrangedSubviews: [label(n, 16, ink), val])); body.addArrangedSubview(s) }
}

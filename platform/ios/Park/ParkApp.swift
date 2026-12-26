import UIKit

@main
final class ParkAppDelegate: UIResponder, UIApplicationDelegate {
  var window: UIWindow?
  func application(_ app: UIApplication, didFinishLaunchingWithOptions o: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
    app.isIdleTimerDisabled = true
    let w = UIWindow(frame: UIScreen.main.bounds); w.rootViewController = ParkViewController(); w.makeKeyAndVisible(); window = w
    return true
  }
}

final class ParkSurface: UIView { override class var layerClass: AnyClass { CAMetalLayer.self } }

final class ParkViewController: UIViewController {
  private let surface = ParkSurface(), controls = ParkControls(), message = UILabel(), place = UILabel()
  private var district = ""
  private let city = CityMap()
  private lazy var mini = MapView(city, small: true)
  private lazy var atlas = MapView(city, small: false)
  private var mapTimer: Timer?
  private lazy var panel = ParkSettings(controls: controls)
  private var started = false, ready = false, active = true
  private var timer: Timer?
  private var intro: ParkIntro?                                                          // nil once the player is in the city
  private var asleep = false, readyAt: CFTimeInterval = 0
  override var prefersStatusBarHidden: Bool { true }
  override var prefersHomeIndicatorAutoHidden: Bool { true }
  override var preferredScreenEdgesDeferringSystemGestures: UIRectEdge { .all }          // the joystick sits next to the edges
  override var supportedInterfaceOrientations: UIInterfaceOrientationMask { intro == nil ? .all : .landscape }   // the intro is a wide picture

  override func viewDidLoad() {
    super.viewDidLoad()
    view.backgroundColor = .black; view.isMultipleTouchEnabled = true
    for v in [surface, controls] as [UIView] { v.frame = view.bounds; v.autoresizingMask = [.flexibleWidth, .flexibleHeight]; view.addSubview(v) }
    controls.isHidden = true; controls.onSettings = { [weak self] in self?.panel.toggle() }
    mini.isHidden = true; view.addSubview(mini); atlas.isHidden = true; atlas.frame = view.bounds; atlas.autoresizingMask = [.flexibleWidth, .flexibleHeight]
    controls.onMap = { [weak self] in self?.atlas.centre(); self?.atlas.isHidden = false }; atlas.onClose = { [weak self] in self?.atlas.isHidden = true }
    panel.isHidden = true; panel.translatesAutoresizingMaskIntoConstraints = false; view.addSubview(panel)
    let wide = panel.widthAnchor.constraint(equalTo: view.widthAnchor); wide.priority = .defaultHigh
    NSLayoutConstraint.activate([panel.centerXAnchor.constraint(equalTo: view.centerXAnchor), panel.bottomAnchor.constraint(equalTo: view.bottomAnchor), panel.widthAnchor.constraint(lessThanOrEqualToConstant: 560), wide, panel.heightAnchor.constraint(lessThanOrEqualTo: view.heightAnchor, multiplier: 0.72)])
    message.text = "BLOODLINE 2099\n\nCargando la ciudad…"; message.textColor = .white; message.font = .systemFont(ofSize: 17); message.numberOfLines = 0; message.textAlignment = .center
    message.frame = view.bounds.insetBy(dx: 24, dy: 24); message.autoresizingMask = [.flexibleWidth, .flexibleHeight]; view.addSubview(message)
    place.textColor = .white; place.font = .systemFont(ofSize: 30, weight: .heavy); place.textAlignment = .center; place.alpha = 0; place.isUserInteractionEnabled = false   // name of the district on the way in
    place.layer.shadowColor = UIColor.black.cgColor; place.layer.shadowOpacity = 0.9; place.layer.shadowRadius = 6; place.layer.shadowOffset = .zero
    place.translatesAutoresizingMaskIntoConstraints = false; view.addSubview(place)
    NSLayoutConstraint.activate([place.centerXAnchor.constraint(equalTo: view.centerXAnchor), place.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor, constant: 84)])
    view.addSubview(atlas)
    if !UserDefaults.standard.bool(forKey: "prueba") {                                    // the picture test on the Mac goes straight in (launch argument -prueba 1)
    let first = ParkIntro(volume: UserDefaults.standard.float(forKey: "volumen")) { [weak self] in self?.wake() }     // panel, above, has registered the default
    first.frame = view.bounds; first.autoresizingMask = [.flexibleWidth, .flexibleHeight]; view.addSubview(first); intro = first }
    let nc = NotificationCenter.default
    nc.addObserver(self, selector: #selector(leave), name: UIApplication.willResignActiveNotification, object: nil)
    nc.addObserver(self, selector: #selector(enter), name: UIApplication.didBecomeActiveNotification, object: nil)
    timer = Timer.scheduledTimer(withTimeInterval: 0.25, repeats: true) { [weak self] _ in self?.poll() }
  }

  override func viewDidLayoutSubviews() {
    super.viewDidLayoutSubviews()
    let b = view.bounds; guard b.width > 0, b.height > 0, let layer = surface.layer as? CAMetalLayer else { return }
    let scale = min(UIScreen.main.nativeScale, 1900 / max(b.width, b.height))              // beyond this the eye gains nothing and the battery pays
    layer.contentsScale = scale; layer.isOpaque = true
    let w = Int32((b.width * scale).rounded()), h = Int32((b.height * scale).rounded())
    if started { NXPark.resizeWidth(w, height: h); return }
    started = true; city.load(Bundle.main.bundlePath + "/nexus/models/park/mapa.txt")
    let fm = FileManager.default, base = fm.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]; try? fm.createDirectory(at: base, withIntermediateDirectories: true)
    panel.apply(); if intro != nil { NXPark.setVolume(0) }                                  // the city keeps quiet under the intro
    NXPark.start(withAssets: Bundle.main.bundlePath + "/nexus", data: base.appendingPathComponent("project").path, layer: layer, width: w, height: h)
  }

  private func poll() {
    let s = NXPark.status()
    if s.hasPrefix("error") {
      if let i = intro { i.destroy(); intro = nil; turn() }
      timer?.invalidate(); mapTimer?.invalidate(); mini.isHidden = true; atlas.isHidden = true; controls.isHidden = true; panel.isHidden = true; message.isHidden = false; message.backgroundColor = UIColor(white: 0, alpha: 0.88)
      message.text = "No se pudo abrir el juego\n\n\(s.dropFirst(6).trimmingCharacters(in: .whitespacesAndNewlines))\n\n\(UIDevice.current.model) · iOS \(UIDevice.current.systemVersion)\nMandame una captura de esta pantalla."
    } else if s.hasPrefix("ok"), let i = intro {                                           // a couple of seconds of city to warm up, then it sleeps until the touch
      if readyAt == 0 { readyAt = CACurrentMediaTime() } else if !asleep && active && CACurrentMediaTime() - readyAt > 2 { asleep = true; NXPark.setPaused(true); i.cityReady() }
    } else if s.hasPrefix("ok") {
      if !ready { ready = true; message.isHidden = true; controls.isHidden = false; controls.start(); mini.isHidden = false; mapTimer = Timer.scheduledTimer(withTimeInterval: 0.05, repeats: true) { [weak self] _ in self?.mapStep() }; setNeedsUpdateOfHomeIndicatorAutoHidden() }
      let parts = s.split(separator: "\n", maxSplits: 1, omittingEmptySubsequences: false)
      let f = parts[0].dropFirst(3).split(separator: "|", omittingEmptySubsequences: false).map(String.init), name = f.first ?? ""
      if f.count > 2 { controls.setMoney(f[1], f[2]) }
      if name != district { district = name; if !name.isEmpty { show(name) } }
      controls.info = parts.count > 1 ? parts[1].trimmingCharacters(in: .whitespacesAndNewlines) : ""
    }
  }
  private func mapStep() {
    let v = NXPark.mapState().map { CGFloat(truncating: $0) }; guard v.count >= 8 else { return }
    city.here = CGPoint(x: v[0], y: v[1]); city.heading = v[2]; city.driving = v[3] > 0; city.car = CGPoint(x: v[4], y: v[5]); city.indoors = v[7] > 0
    var d: [CityMap.Dot] = []; for i in stride(from: 8, to: v.count - 2, by: 3) { d.append(CityMap.Dot(p: CGPoint(x: v[i], y: v[i + 1]), kind: Int(v[i + 2]))) }; city.dots = d
    let m = Int((NXPark.hour() * 60).rounded()) % 1440; mini.clock = String(format: "%02d:%02d", m / 60, m % 60)
    if mini.frame != controls.mapFrame { mini.frame = controls.mapFrame }
    if atlas.isHidden { mini.step() } else { atlas.setNeedsDisplay() }
  }
  private func show(_ name: String) {
    place.layer.removeAllAnimations(); place.text = name.uppercased(); place.alpha = 0
    UIView.animate(withDuration: 0.5, animations: { self.place.alpha = 1 }, completion: { done in
      if done { UIView.animate(withDuration: 0.9, delay: 2.6, options: [], animations: { self.place.alpha = 0 }, completion: nil) }
    })
  }
  private func wake() { intro = nil; asleep = false; panel.apply(); if active { NXPark.setPaused(false) }; turn() }
  private func turn() { if #available(iOS 16.0, *) { setNeedsUpdateOfSupportedInterfaceOrientations() } else { UIViewController.attemptRotationToDeviceOrientation() } }
  @objc private func leave() { active = false; intro?.pause(); controls.reset(); NXPark.setPaused(true) }
  @objc private func enter() { active = true; intro?.resume(); if !asleep { NXPark.setPaused(false) } }
}

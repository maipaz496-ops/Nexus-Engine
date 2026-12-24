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
  private let surface = ParkSurface(), controls = ParkControls(), message = UILabel()
  private lazy var panel = ParkSettings(controls: controls)
  private var started = false, ready = false, active = true
  private var timer: Timer?
  override var prefersStatusBarHidden: Bool { true }
  override var prefersHomeIndicatorAutoHidden: Bool { true }
  override var preferredScreenEdgesDeferringSystemGestures: UIRectEdge { .all }          // the joystick sits next to the edges
  override var supportedInterfaceOrientations: UIInterfaceOrientationMask { .all }

  override func viewDidLoad() {
    super.viewDidLoad()
    view.backgroundColor = .black; view.isMultipleTouchEnabled = true
    for v in [surface, controls] as [UIView] { v.frame = view.bounds; v.autoresizingMask = [.flexibleWidth, .flexibleHeight]; view.addSubview(v) }
    controls.isHidden = true; controls.onSettings = { [weak self] in self?.panel.toggle() }
    panel.isHidden = true; panel.translatesAutoresizingMaskIntoConstraints = false; view.addSubview(panel)
    let wide = panel.widthAnchor.constraint(equalTo: view.widthAnchor); wide.priority = .defaultHigh
    NSLayoutConstraint.activate([panel.centerXAnchor.constraint(equalTo: view.centerXAnchor), panel.bottomAnchor.constraint(equalTo: view.bottomAnchor), panel.widthAnchor.constraint(lessThanOrEqualToConstant: 560), wide, panel.heightAnchor.constraint(lessThanOrEqualTo: view.heightAnchor, multiplier: 0.72)])
    message.text = "Nexus Park\n\nCargando el parque…"; message.textColor = .white; message.font = .systemFont(ofSize: 17); message.numberOfLines = 0; message.textAlignment = .center
    message.frame = view.bounds.insetBy(dx: 24, dy: 24); message.autoresizingMask = [.flexibleWidth, .flexibleHeight]; view.addSubview(message)
    let nc = NotificationCenter.default
    nc.addObserver(self, selector: #selector(leave), name: UIApplication.willResignActiveNotification, object: nil)
    nc.addObserver(self, selector: #selector(enter), name: UIApplication.didBecomeActiveNotification, object: nil)
    timer = Timer.scheduledTimer(withTimeInterval: 0.4, repeats: true) { [weak self] _ in self?.poll() }
  }

  override func viewDidLayoutSubviews() {
    super.viewDidLayoutSubviews()
    let b = view.bounds; guard b.width > 0, b.height > 0, let layer = surface.layer as? CAMetalLayer else { return }
    let scale = min(UIScreen.main.nativeScale, 1900 / max(b.width, b.height))              // beyond this the eye gains nothing and the battery pays
    layer.contentsScale = scale; layer.isOpaque = true
    let w = Int32((b.width * scale).rounded()), h = Int32((b.height * scale).rounded())
    if started { NXPark.resizeWidth(w, height: h); return }
    started = true
    let fm = FileManager.default, base = fm.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]; try? fm.createDirectory(at: base, withIntermediateDirectories: true)
    panel.apply()
    NXPark.start(withAssets: Bundle.main.bundlePath + "/nexus", data: base.appendingPathComponent("project").path, layer: layer, width: w, height: h)
  }

  private func poll() {
    let s = NXPark.status()
    if s.hasPrefix("error") {
      timer?.invalidate(); controls.isHidden = true; panel.isHidden = true; message.isHidden = false; message.backgroundColor = UIColor(white: 0, alpha: 0.88)
      message.text = "No se pudo abrir el juego\n\n\(s.dropFirst(6).trimmingCharacters(in: .whitespacesAndNewlines))\n\n\(UIDevice.current.model) · iOS \(UIDevice.current.systemVersion)\nMandame una captura de esta pantalla."
    } else if s.hasPrefix("ok") {
      if !ready { ready = true; message.isHidden = true; controls.isHidden = false; controls.start(); setNeedsUpdateOfHomeIndicatorAutoHidden() }
      controls.info = s.dropFirst(2).trimmingCharacters(in: .whitespacesAndNewlines)
    }
  }
  @objc private func leave() { controls.reset(); NXPark.setPaused(true) }
  @objc private func enter() { NXPark.setPaused(false) }
}

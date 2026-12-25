import AVFoundation
import CoreText
import UIKit

/// The way into the game (Intro.java): the film, then a scene that loops until the city is loaded and the player touches the circle. The engine loads underneath.
/// The first time it runs whole; afterwards a touch offers to skip it.
final class ParkIntro: UIView {
  private static let join = 0.6                                          // s: the sound of the scene comes in under the last of the film
  private let onEnter: () -> Void, volume: Float
  private let film: AVPlayer, scene = AVQueuePlayer(), filmLayer: AVPlayerLayer, sceneLayer: AVPlayerLayer
  private var looper: AVPlayerLooper?, air: AVAudioPlayer?, start: AVAudioPlayer?
  private let prompt = IntroPrompt()
  private var tick: Timer?, ready = false, waiting = false, gone = false, paused = false, swapped = false
  private let skippable = UserDefaults.standard.bool(forKey: "entrada"), born = CACurrentMediaTime()

  init(volume v: Float, onEnter: @escaping () -> Void) {
    let raw = { (n: String) in URL(fileURLWithPath: Bundle.main.bundlePath + "/raw/" + n) }
    try? AVAudioSession.sharedInstance().setCategory(.ambient)            // like the game: the silent switch rules
    self.onEnter = onEnter; volume = min(1, v * 1.25)
    film = AVPlayer(url: raw("entrada.mp4")); filmLayer = AVPlayerLayer(player: film); sceneLayer = AVPlayerLayer(player: scene)
    super.init(frame: .zero)
    backgroundColor = .black; clipsToBounds = true
    film.volume = volume; film.actionAtItemEnd = .pause; film.preventsDisplaySleepDuringVideoPlayback = true
    scene.isMuted = true; looper = AVPlayerLooper(player: scene, templateItem: AVPlayerItem(url: raw("escena.mp4")))
    for l in [sceneLayer, filmLayer] { l.videoGravity = .resize; layer.addSublayer(l) }
    air = try? AVAudioPlayer(contentsOf: raw("escena_aire.wav")); air?.numberOfLoops = -1; air?.volume = 0; air?.prepareToPlay()
    start = try? AVAudioPlayer(contentsOf: raw("arranque.wav")); start?.volume = volume; start?.prepareToPlay()
    prompt.isUserInteractionEnabled = false; prompt.isOpaque = false; prompt.backgroundColor = .clear; addSubview(prompt)
    film.play()
    let t = Timer(timeInterval: 1.0 / 30, repeats: true) { [weak self] _ in self?.step() }; RunLoop.main.add(t, forMode: .common); tick = t
  }
  required init?(coder: NSCoder) { fatalError() }

  /// As large as possible with the middle 1280 x 720 of the 1600 x 720 picture whole: wide phones see more at the sides.
  override func layoutSubviews() {
    super.layoutSubviews()
    let k = min(bounds.width / 1280, bounds.height / 720), r = CGRect(x: bounds.midX - 800 * k, y: bounds.midY - 360 * k, width: 1600 * k, height: 720 * k)
    CATransaction.begin(); CATransaction.setDisableActions(true); filmLayer.frame = r; sceneLayer.frame = r; CATransaction.commit()
    prompt.frame = bounds; prompt.inset = max(safeAreaInsets.right, 34)
  }

  func cityReady() { ready = true; prompt.ready = true }
  func pause() { paused = true; film.pause(); scene.pause(); air?.pause() }
  func resume() { paused = false; if !swapped { film.play() }; if waiting { if swapped { scene.play() }; air?.play() } }

  private func left() -> Double {
    guard let i = film.currentItem else { return 0 }; let d = i.duration.seconds; return d.isFinite && d > 0 ? d - film.currentTime().seconds : .infinity }
  private var broken: Bool { film.currentItem?.status == .failed || (film.currentItem?.status != .readyToPlay && CACurrentMediaTime() - born > 8) }

  private func step() {
    prompt.setNeedsDisplay()
    guard !gone, !paused else { return }
    if !waiting && (broken || left() <= Self.join) { toScene() }
    if waiting && !swapped && (broken || left() <= 0.05) {               // the last picture stays until the loop is drawing
      swapped = true; scene.play(); DispatchQueue.main.asyncAfter(deadline: .now() + 0.2) { [weak self] in self?.hideFilm() } }
  }
  private func hideFilm() { CATransaction.begin(); CATransaction.setDisableActions(true); filmLayer.isHidden = true; CATransaction.commit(); film.pause() }
  private func toScene() {
    guard !waiting else { return }
    waiting = true; UserDefaults.standard.set(true, forKey: "entrada"); prompt.since = CACurrentMediaTime()
    air?.play(); air?.setVolume(volume, fadeDuration: Self.join)
    if broken || left() > Self.join {                                    // skipped
      swapped = true; hideFilm(); scene.play()
      let a = CABasicAnimation(keyPath: "opacity"); a.fromValue = 0; a.toValue = 1; a.duration = 0.9; sceneLayer.add(a, forKey: "in") }
  }

  override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
    if waiting { if ready && !gone { go() } }
    else if skippable { let now = CACurrentMediaTime(); if prompt.hint > 0 && now - prompt.hint < 3 { toScene() } else { prompt.hint = now } }
  }

  private func go() {
    gone = true; prompt.pressed = CACurrentMediaTime(); start?.play(); air?.setVolume(0, fadeDuration: 0.6)
    DispatchQueue.main.asyncAfter(deadline: .now() + 0.25) { self.onEnter() }       // the engine wakes while the scene is still up
    UIView.animate(withDuration: 0.7, delay: 0.65, options: [], animations: { self.alpha = 0 }, completion: { _ in self.isHidden = true; self.film.pause(); self.scene.pause() })
    DispatchQueue.main.asyncAfter(deadline: .now() + 4.2) { self.destroy() }
  }
  func destroy() { gone = true; tick?.invalidate(); tick = nil; film.pause(); looper?.disableLooping(); scene.removeAllItems(); air?.stop(); start?.stop(); removeFromSuperview() }
}

private final class IntroPrompt: UIView {
  var ready = false, since: CFTimeInterval = 0, pressed: CFTimeInterval = 0, hint: CFTimeInterval = 0, inset: CGFloat = 34
  private let red = UIColor(red: 1, green: 0.07, blue: 0.14, alpha: 1)
  private static let registered: Bool = CTFontManagerRegisterFontsForURL(URL(fileURLWithPath: Bundle.main.bundlePath + "/font/rajdhani_bold.ttf") as CFURL, .process, nil)

  override func draw(_ rect: CGRect) {
    guard let c = UIGraphicsGetCurrentContext() else { return }
    let now = CACurrentMediaTime(), H = bounds.height, size = min(24, H * 0.062), y = H - size * 1.7, right = bounds.width - max(size * 1.6, inset)
    _ = Self.registered; let font = UIFont(name: "Rajdhani-Bold", size: size) ?? .boldSystemFont(ofSize: size)
    let width = { (s: String) -> CGFloat in (s as NSString).size(withAttributes: [.font: font]).width }
    let text = { (s: String, x: CGFloat, a: CGFloat) in (s as NSString).draw(at: CGPoint(x: x, y: y - font.ascender), withAttributes: [.font: font, .foregroundColor: UIColor(white: 0.97, alpha: a)]) }
    c.setShadow(offset: .zero, blur: 5, color: UIColor(white: 0, alpha: 0.8).cgColor)
    if since == 0 {
      let u = CGFloat(now - hint); if hint > 0 && u < 3 { let s = "Tocá otra vez para saltar"; text(s, right - width(s), min(1, min(u * 5, (3 - u) * 3))) }; return }
    var k = min(1, max(0, CGFloat(now - since) - 0.7) * 1.6); if pressed > 0 { k *= max(0, 1 - CGFloat(now - pressed) / 0.5) }; if k <= 0 { return }
    let r = size * 0.62, gap = size * 0.5, cy = y - size * 0.32, t = CGFloat(now.truncatingRemainder(dividingBy: 3600))
    let ring = { (x: CGFloat, q: CGFloat, w: CGFloat, a: CGFloat) in c.setStrokeColor(self.red.withAlphaComponent(a).cgColor); c.setLineWidth(w); c.strokeEllipse(in: CGRect(x: x - q, y: cy - q, width: 2 * q, height: 2 * q)) }
    if !ready {                                                          // still loading: an arc that turns
      let s = "Cargando la ciudad", x = right - width(s) - gap - r; ring(x, r * 0.8, size * 0.1, 0.3 * k)
      let a = t * 5; c.setStrokeColor(red.withAlphaComponent(k).cgColor); c.setLineWidth(size * 0.1); c.addArc(center: CGPoint(x: x, y: cy), radius: r * 0.8, startAngle: a, endAngle: a + 1.57, clockwise: false); c.strokePath(); text(s, x + r + gap, k)
    } else {
      let a = "Tocá", b = "para continuar", wa = width(a), x = right - wa - width(b) - 2 * gap - 2 * r, cx = x + wa + gap + r, f = (t * 0.6).truncatingRemainder(dividingBy: 1), br = 0.88 + 0.12 * sin(t * 3.2)
      text(a, x, k * br); text(b, cx + r + gap, k * br)
      c.setFillColor(red.withAlphaComponent(k * (pressed > 0 ? 1 : 0.22)).cgColor); c.fillEllipse(in: CGRect(x: cx - r, y: cy - r, width: 2 * r, height: 2 * r)); ring(cx, r, size * 0.1, k); ring(cx, r * (1 + 0.9 * f), size * 0.05, k * (1 - f) * 0.8)
      c.setFillColor(UIColor(white: 1, alpha: k).cgColor); let q = r * 0.32; c.fillEllipse(in: CGRect(x: cx - q, y: cy - q, width: 2 * q, height: 2 * q))
    }
  }
}

import UIKit
// UNVERIFIED on device: compiled in CI only. Entry point of the NexusEditor app target: splash -> project list -> editor.
@main
class EditorAppDelegate: UIResponder, UIApplicationDelegate {
  var window: UIWindow?
  func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
    window = UIWindow(frame: UIScreen.main.bounds)
    if let what = UserDefaults.standard.string(forKey: "prueba"), !what.isEmpty {   // the picture test on the Mac goes straight to the character
      ProjectStore.prepare()
      if let u = try? ProjectStore.create("Prueba") {
        ProjectStore.updateMeta(u, ["template": "personaje"]); let vc = EditorViewController(projectURL: u); window?.rootViewController = vc; window?.makeKeyAndVisible()
        DispatchQueue.main.asyncAfter(deadline: .now() + 30) { vc.demo(what) }
        return true
      }
    }
    window?.rootViewController = SplashViewController()
    window?.makeKeyAndVisible()
    return true
  }
}

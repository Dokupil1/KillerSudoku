import SwiftUI
import Capacitor
import WebKit
import StoreKit

public struct CapacitorView: UIViewControllerRepresentable {
    public func makeUIViewController(context: Context) -> CAPBridgeViewController {
        CageworkController()
    }
    public func updateUIViewController(_ vc: CAPBridgeViewController, context: Context) {}
}

// JavaScript may open the jar. Only a native button can request a purchase.
private final class JarBridge: NSObject, WKScriptMessageHandler {
    weak var owner: UIViewController?
    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        let origin = message.frameInfo.securityOrigin
        guard message.frameInfo.isMainFrame, origin.protocol == "capacitor",
              origin.host == "localhost", message.body as? String == "show",
              let owner = owner, owner.presentedViewController == nil else { return }
        owner.present(UIHostingController(rootView: TipJar()), animated: true)
    }
}

private let tips = ["coffee", "lunch", "dinner", "love"].map { "Com.dokupil.cagework.tip." + $0 }
private let titles = ["Buy me a coffee", "Buy me lunch", "Buy me dinner", "I really love this game"]
private let icons = ["☕", "🍔", "🍷", "🏆"]

private final class CageworkController: CAPBridgeViewController {
    private var listener: Task<Void, Never>?
    override func capacitorDidLoad() {
        super.capacitorDidLoad()
        let handler = JarBridge()
        handler.owner = self
        webView?.configuration.userContentController.add(handler, name: "cageworkTips")
        listener = Task {
            for await result in StoreKit.Transaction.updates {
                if case .verified(let t) = result, tips.contains(t.productID) {
                    await t.finish()
                }
            }
        }
    }
    deinit { listener?.cancel() }
}

private struct TipJar: View {
    @Environment(\.dismiss) private var dismiss
    @State private var products: [Product] = []
    @State private var loading = true
    @State private var paying = false
    @State private var message = ""
    @State private var finishedRequest = false
    @State private var retry = 0
    var body: some View {
        NavigationStack {
            List {
                Section {
                    Text("Cagework is my hobby and will always be free. If you enjoy playing, you can leave a one-time tip. Every feature is yours either way.")
                }
                if loading { ProgressView("Checking prices…") }
                else if !finishedRequest {
                    ForEach(tips.indices, id: \.self) { i in
                        if let product = products.first(where: { $0.id == tips[i] }) {
                            Button {
                                guard !paying else { return }
                                paying = true
                                message = ""
                                Task { await buy(product) }
                            } label: {
                                HStack {
                                    Text(icons[i]).accessibilityHidden(true)
                                    Text(titles[i])
                                    Spacer()
                                    Text(product.displayPrice).bold()
                                }.padding(.vertical, 6)
                            }.disabled(paying)
                        }
                    }
                }
                if paying { ProgressView("Waiting for Apple…") }
                if !message.isEmpty { Text(message) }
                if !loading && products.isEmpty && AppStore.canMakePayments {
                    Button("Try again") { retry += 1 }
                }
            }
            .navigationTitle("Tip Jar")
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Done") { dismiss() }.disabled(paying)
                }
            }
            .interactiveDismissDisabled(paying)
            .task(id: retry) {
                loading = true
                message = ""
                defer { loading = false }
                guard AppStore.canMakePayments else {
                    message = "Purchases are disabled on this device."
                    return
                }
                products = (try? await Product.products(for: tips)) ?? []
                if products.isEmpty { message = "Tips are unavailable right now. You can keep playing for free." }
            }
        }
    }
    @MainActor private func buy(_ product: Product) async {
        defer { paying = false }
        do {
            switch try await product.purchase() {
            case .success(.verified(let t)) where t.productID == product.id && t.revocationDate == nil:
                await t.finish()
                finishedRequest = true
                message = "Thank you for supporting Cagework! — Michael"
            case .pending:
                finishedRequest = true
                message = "Your tip is pending approval. No need to try again."
            case .userCancelled: break
            default:
                finishedRequest = true
                message = "Couldn’t verify this tip. Check your Apple purchase history before retrying."
            }
        } catch {
            message = "Apple couldn’t complete the request. Check your purchase history before retrying."
        }
    }
}

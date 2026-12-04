import UIKit

/// Objective-C-visible factory wrapper; upstream rendering implementation remains unchanged.
@objc(GPDGlassPlatterView)
public final class GPDGlassPlatterView: UIView {
    private let glass = GlassPlatterView(frame: .zero)
    public override init(frame: CGRect) {
        super.init(frame: frame)
        isUserInteractionEnabled = false
        backgroundColor = .clear
        isOpaque = false
        addSubview(glass)
    }
    public required init?(coder: NSCoder) {
        super.init(coder: coder)
        isUserInteractionEnabled = false
        backgroundColor = .clear
        isOpaque = false
        addSubview(glass)
    }
    public override func layoutSubviews() {
        super.layoutSubviews()
        glass.frame = bounds
    }
}

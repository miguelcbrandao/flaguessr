import 'package:flet/flet.dart';
import 'package:in_app_review/in_app_review.dart';

class InAppReviewService extends FletService {
  InAppReviewService({required super.control});

  @override
  void init() {
    super.init();
    control.addInvokeMethodListener(_invokeMethod);
  }

  @override
  void dispose() {
    control.removeInvokeMethodListener(_invokeMethod);
    super.dispose();
  }

  Future<dynamic> _invokeMethod(String name, dynamic args) async {
    switch (name) {
      case "request_review":
        final review = InAppReview.instance;
        // False off the Play Store (e.g. an APK from GitHub): nothing to ask.
        if (!await review.isAvailable()) {
          return false;
        }
        await review.requestReview();
        return true;
      default:
        throw Exception("Unknown InAppReview method: $name");
    }
  }
}

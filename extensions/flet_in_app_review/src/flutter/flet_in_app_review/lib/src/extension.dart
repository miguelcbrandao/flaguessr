import 'package:flet/flet.dart';

import 'in_app_review_service.dart';

class Extension extends FletExtension {
  @override
  FletService? createService(Control control) {
    switch (control.type) {
      case "InAppReview":
        return InAppReviewService(control: control);
      default:
        return null;
    }
  }
}

> ## Documentation Index
> Fetch the complete documentation index at: https://developer.flutterwave.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Getting Started

Create an account and learn how to start using Flutterwave

Flutterwave APIs help you collect payments seamlessly in your application. You can quickly integrate using our SDKs, prebuilt UIs or build custom solutions using our APIs.

[Create an account](https://onboarding.flutterwave.com/signup/steps/670fd6ca31db5a18fd7d03a7) to start integrating our payment solutions into your application.

[block:html]
{
  "html": "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n  <meta charset=\"UTF-8\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n  <title>Responsive Cards</title>\n  <style>\n    * {\n      box-sizing: border-box;\n    }\n\n    .card-container {\n      display: flex;\n      flex-wrap: wrap;\n      gap: 32px;\n      max-width: 1200px;\n      margin: 0 auto;\n      /* padding: 24px; */\n      justify-content: flex-start;\n    }\n\n    .card {\n      flex: 1 1 calc(50% - 16px);\n      text-decoration: none;\n      color: inherit;\n      text-align: left;\n    }\n\n    .card-inner {\n      background-color: #fff;\n      padding: 40px;\n      border-radius: 16px;\n      display: flex;\n      justify-content: center;\n      align-items: center;\n    }\n\n    .card img {\n      width: 138.23px;\n      height: 135.73px;\n      object-fit: contain;\n    }\n\n    .card h3 {\n      font-size: 1.5em;\n      font-family: Millik, sans-serif;\n      margin: 16px 0 8px 0;\n      font-weight: 700;\n      color: #100F0D;\n    }\n\n    .card p {\n      margin: 0;\n      font-size: 1em;\n      font-family: Moderat, sans-serif;\n      font-weight: 400;\n      color: #4F4F4F;\n    }\n    \n    .bg-new-orange {\n      width: 366.5px !important;  \n\t\t\tmax-width: 366.5px !important\n\n\t\t}\n\n\n\n    /* Card background variations */\n    .bg-orange { background-color: #fff3e0; }\n    .bg-purple { background-color: #e8e6ff; }\n    .bg-pink   { background-color: #FAD7E5; }\n\n    /* Responsive behavior */\n    @media (max-width: 768px) {\n      .card {\n        flex: 1 1 100%;\n      }\n    }\n  </style>\n</head>\n<body>\n\n<div class=\"card-container\">\n\n  <a href=\"/v4.0.0/docs/quickstart\" class=\"card\">\n    <div class=\"card-inner bg-orange\">\n      <img src=\"https://cdn.jsdelivr.net/gh/Flutterwave/lift@main/resources/toolbox.png?raw=true\" alt=\"Quick Start Icon\">\n    </div>\n    <h3>Quickstart</h3>\n    <p>Start building right away with these essential steps.</p>\n  </a>\n\n  <a href=\"/v4.0/docs/authentication\" class=\"card\">\n    <div class=\"card-inner bg-pink\">\n      <img src=\"https://cdn.jsdelivr.net/gh/Flutterwave/lift@main/resources/magnifier.png?raw=true\" alt=\"API Basics Icon\">\n    </div>\n    <h3>API Basics</h3>\n    <p>Understand the fundamentals of making API requests.</p>\n  </a>\n\n  <a href=\"/v4.0/docs/introduction-1#available-payment-methods\" class=\"card bg-new-orange\">\n    <div class=\"card-inner bg-orange\">\n      <img src=\"https://cdn.jsdelivr.net/gh/Flutterwave/lift@main/resources/worldplug.png?raw=true\" alt=\"Payment Methods Icon\">\n    </div>\n    <h3>Payment Methods</h3>\n    <p>Accept payments globally with different payment methods.</p>\n  </a>\n\n</div>\n\n</body>\n</html>\n"
}
[/block]

<br />

## Accept a Payment

Explore how our collections (inflow) work.

[block:html]
{
  "html": "<!-- Card payment widget -->\n<iframe src=\"https://console.dev-flutterwave.com/\" \n        data-feature=\"card\" \n        data-group=\"collection\"\n        width=\"100%\" height=\"400\" frameborder=\"0\" scrolling=\"no\">\n</iframe>"
}
[/block]

## Make a Transfer

Understand how transfers work with Flutterwave.

[block:html]
{
  "html": "<!-- Payout widget -->\n<iframe src=\"https://console.dev-flutterwave.com/?feature=transfer&group=payout\" width=\"100%\" height=\"400\" frameborder=\"0\" scrolling=\"no\">\n</iframe>"
}
[/block]
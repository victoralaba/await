> ## Documentation Index
> Fetch the complete documentation index at: https://developer.flutterwave.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Mobile Money

Collect mobile money payments from your customers.

Mobile money lets you accept payments from customers using their mobile wallets. It is a fast, secure, and convenient payment method that does not require a bank account.

> 📘 Supported networks and regions
>
> Flutterwave currently supports mobile money payments in several countries. [Here](https://flutterwave.com/ng/support/payment-methods/pay-with-mobile-money) is a comprehensive list of  supported networks in each region.

<br />

# Requirements

Before integrating mobile money payments, complete the following steps:

1. Review the [introduction section](/v4.0/docs/introduction-1) before you continue with this guide.
2. Retrieve your API keys from the [Flutterwave Dashboard](https://app.flutterwave.com/) to authorize requests.

<br />

# How Mobile Money Payments Work

When a customer selects **Mobile Money** as their payment method, a push notification is sent to their registered mobile device. To complete the transaction, the customer must:

1. Open the notification on their mobile device.
2. Authorize the payment by **inputting their PIN** or following the provider's authentication process.
3. Once authorized, the payment is processed, and both the customer and the merchant receive a confirmation.

After authorization:

* The customer’s mobile money wallet is debited.
* Flutterwave sends a successful webhook notification to your server.

<br />

## Payment Flow

To accept Mobile Money payments, follow these steps:

1. **Collect customer information**: Capture the customer’s `email`, `name`, and `phone` to initialize the transaction.
2. **Create a `mobile_money` payment method object**: Include `country_code`, `network`, and `phone_number`.
3. **Initiate a charge**: Pass in the `customer_id`, `payment_method_id`, and transaction details (`amount`, `currency`, and a unique `reference`).
4. **Prompt payment**: Ask the customer to complete the transaction on their mobile device.
5. **Verify the transaction**: Check the `status`, `amount`, `customer_id`, and `id` before delivering value or services.

## Steps to Collect Mobile Money Payments with Flutterwave

> 🚧 Integration Method
>
> This guide uses the general integration flow. Please refer to the [orchestrator flow](/v4.0/docs/payment-orchestrator-flow) for the alternative integration method.

<br />

### Step 1: Create a Customer

To create a customer,  send a request to the [create customer endpoint](/v4.0/reference/customers_create). The only required field is the `email`, but we recommend collecting additional data like `name`, `phone`, and `address` for better customer profiling.

You can also [retrieve customer details](/v4.0/reference/customers_get) using the customer `id`. This is useful for charging existing customers without collecting their information again.

```json cURL
curl --request POST \
--url 'https://developersandbox-api.flutterwave.com/customers' \
--header 'Authorization: Bearer {{YOUR_ACCESS_TOKEN}}' \
--header 'Content-Type: application/json' \
--header 'X-Trace-Id: {{YOUR_UNIQUE_TRACE_ID}}' \
--header 'X-Idempotency-Key: {{YOUR_UNIQUE_INDEMPOTENCY_KEY}}' \
--data '{
   "address":{
      "city":"Gotham",
      "country":"US",
      "line1":"221B Baker Street",
      "line2":"",
      "postal_code":"94105",
      "state":"Colorado"
   },
   "name":{
      "first":"King",
      "middle":"Leo",
      "last":"James"
   },
   "phone":{
      "country_code":"233",
      "number":"9012345678"
   },
   "email":"james@example.com"
}'
```

You'll get a response similar to this:

```json 201 Created
{
   "status":"success",
   "message":"Customer created",
   "data":{
      "id":"cus_X0yJv3ZMpL",
      "address":{
         "city":"Gotham",
         "country":"US",
         "line1":"221B Baker Street",
         "line2":"",
         "postal_code":"94105",
         "state":"Colorado"
      },
      "email":"james@example.com",
      "name":{
         "first":"King",
         "middle":"Leo",
         "last":"James"
      },
      "phone":{
         "country_code":"233",
         "number":"9012345678"
      },
      "meta":{},
      "created_datetime":"2025-01-29T12:44:53.049Z"
   }
}
```

<br />

### Step 2: Create a Mobile Money Payment Method Object

Next, create a payment method by sending a request to the [create payment method endpoint](/v4.0/reference/payment_methods_post). Set the `type` field to `mobile_money` and include the required `mobile_money` object:

* `country_code`: Country code of the phone number (e.g., "233" for Ghana).
* `network`: The telecom provider (e.g., "mtn", "airtel").
* `phone_number`: The mobile wallet number.

```json cURL
curl --request POST \
--url 'https://developersandbox-api.flutterwave.com/payment-methods' \
--header 'Authorization: Bearer {{YOUR_ACCESS_TOKEN}}' \
--header 'Content-Type: application/json' \
--header 'X-Trace-Id: {{YOUR_UNIQUE_TRACE_ID}}' \
--header 'X-Idempotency-Key: {{YOUR_UNIQUE_INDEMPOTENCY_KEY}}' \
--data '{
   "type": "mobile_money",
   "mobile_money": {
       "country_code": "233",
       "network": "MTN",
       "phone_number": "9012345678"
   }
}'
```

You'll get a response similar to this:

```json 201 Created
{
    "status": "success",
    "message": "Payment method created",
    "data": {
        "type": "mobile_money",
        "mobile_money": {
            "network": "MTN",
            "country_code": "233",
            "phone_number": "9012345678"
        },
        "id": "pmd_kwU1jeHpBC",
        "meta": {},
        "created_datetime": "2025-01-30T12:25:52.596970660Z"
    }
}
```

<br />

### Step 3: Create the Charge

To initiate the charge, send a request to the [create charge endpoint](/v4.0/reference/charges_post) with the following:

* `customer_id`: Returned after creating the customer.
* `payment_method_id`: Returned after creating the payment method.
* Transaction details: Include the `amount`, `currency`, and a unique `reference`.

> 🚧 Note on Currency and Country Code
>
> The charge `currency` must match the `currency_code` used when creating the payment method.

```json cURL
curl --request POST \
--url 'https://developersandbox-api.flutterwave.com/charges' \
--header 'Authorization: Bearer {{YOUR_ACCESS_TOKEN}}' \
--header 'Content-Type: application/json' \
--header 'X-Trace-Id: {{YOUR_UNIQUE_TRACE_ID}}' \
--header 'X-Idempotency-Key: {{YOUR_UNIQUE_INDEMPOTENCY_KEY}}' \
--data '{
   "currency": "GHS",
   "customer_id": "cus_X0yJv3ZMpL",
   "payment_method_id": "pmd_kwU1jeHpBC",
   "amount": 200,
   "reference": "{{UNIQUE_CHARGE_REFERENCE}}"
}'
```

On a successful request, you'll get a response similar to this:

```json 201 Created
{
    "status": "success",
    "message": "Charge created",
    "data": {
        "id": "chg_xdSlPfGXSp",
        "amount": 200,
        "fees": [
            {
                "type": "vat",
                "amount": 0
            },
            {
                "type": "app",
                "amount": 0
            },
            {
                "type": "merchant",
                "amount": 0
            },
            {
                "type": "stamp_duty",
                "amount": 0
            }
        ],
        "currency": "GHS",
        "customer_id": "cus_X0yJv3ZMpL",
        "settled": false,
        "settlement_id": [],
        "meta": {},
        "next_action": {
            "type": "payment_instruction",
            "payment_instruction": {
                "note": "Please authorise this payment on your mobile number: 2339012345678. It may take a few minutes to confirm this payment."
            }
        },
        "payment_method_details": {
            "type": "mobile_money",
            "mobile_money": {
                "network": "MTN",
                "country_code": "233",
                "phone_number": "9012345678"
            },
            "id": "pmd_kwU1jeHpBC",
            "meta": {},
            "created_datetime": "2025-01-30T12:25:52.596Z"
        },
        "reference": "69a26371-53d1-4b34-8dfa-ae7a33092b9b",
        "status": "pending",
        "processor_response": {
            "type": "pending",
            "code": "02"
        },
        "created_datetime": "2025-01-30T12:32:40.207870937Z"
    }
}
```

<br />

A failed request will return this error:

```json 400 Bad Request
{
   "status": "failed",
   "error": {
       "type": "REQUEST_NOT_VALID",
       "code": "10400",
       "message": "Currency not supported for GH Mobile Money.",
       "validation_errors": []
   }
}
```

<br />

### Step 4: Authorizing the Payment

After initiating a charge, the response includes a `next_action` object with a `type` of `payment_instruction`. This guides how the customer should complete the payment. There are two possible flows:

* **Push Notification Flow**: The customer receives a push notification on their mobile money-registered phone. They authorize the payment by entering their PIN or following their provider’s authentication process.
* **Redirect Flow**: The customer is redirected to a Flutterwave-hosted page where they can complete the payment authorization.

Once the payment is completed and funds are received, Flutterwave sends you a webhook with the final transaction status. The next section explains how to verify a transaction.

<br />

### Step 5: Verify the Payment

Before you provide value to the customer, confirm the transaction's final status and amount. You can verify the transaction information either using webhooks or by retrieving the charge details:

* ***Webhooks***: It is important to have webhooks enabled on your Flutterwave dashboard. If you have webhooks enabled, we'll call your webhook URL with the payment details when the transaction is completed or fails. Below is a sample webhook payload:

```json Approved
{
   "webhook_id":"wbk_ZlH8y4R45J6IeqHmmIbD",
   "timestamp":1738250214856,
   "type":"charge.completed",
   "data":{
      "id":"chg_xdSlPfGXSp",
      "amount":200,
      "currency":"GHS",
      "customer":{
         "id":"cus_X0yJv3ZMpL",
         "address":{
            "city":"Gotham",
            "country":"US",
            "line1":"221B Baker Street",
            "line2":"",
            "postal_code":"94105",
            "state":"Colorado"
         },
         "email":"james@example.com",
         "name":{
            "first":"King",
            "middle":"Leo",
            "last":"James"
         },
         "phone":{
            "country_code":"233",
            "number":"9012345678"
         },
         "meta":{},
         "created_datetime":"2025-01-29T12:44:53.049Z"
      },
      "description":null,
      "meta":{},
      "payment_method":{
         "type":"mobile_money",
         "mobile_money":{
            "network":"MTN",
            "country_code":"233",
            "phone_number":"9012345678"
         },
         "id":"pmd_kwU1jeHpBC",
         "customer_id":null,
         "meta":{},
         "device_fingerprint":null,
         "client_ip":null,
         "created_datetime":"2025-01-30T12:25:52.596Z"
      },
      "redirect_url":null,
      "reference":"69a26371-53d1-4b34-8dfa-ae7a33092b9b",
      "status":"succeeded",
      "processor_response":{
         "type":"approved",
         "code":"00"
      },
      "created_datetime":"2025-01-30T12:32:40.207Z"
   }
}
```

* ***Retrieve the Charge***: You can manually check the status of a charge by calling the retrieve a charge endpoint using the charge ID, which is returned in the `data.id` field of the response after successfully initiating a charge.

```json cURL
curl --request GET \
--url 'https://developersandbox-api.flutterwave.com/charges/{{ID}}' \
--header 'Authorization: Bearer {{YOUR_ACCESS_TOKEN}}' \
--header 'Content-Type: application/json' \
--header 'X-Trace-Id: {{YOUR_UNIQUE_TRACE_ID}}' \
```

You'll get a response similar to this:

```json 200 OK
{
    "status": "success",
    "message": "Charge fetched",
    "data": {
        "id": "chg_xdSlPfGXSp",
        "amount": 200,
        "fees": [
            {
                "type": "vat",
                "amount": 0
            },
            {
                "type": "app",
                "amount": 0
            },
            {
                "type": "merchant",
                "amount": 0
            },
            {
                "type": "stamp_duty",
                "amount": 0
            }
        ],
        "currency": "GHS",
        "customer_id": "cus_X0yJv3ZMpL",
        "settled": false,
        "settlement_id": [],
        "meta": {},
        "payment_method_details": {
            "type": "mobile_money",
            "mobile_money": {
                "network": "MTN",
                "country_code": "233",
                "phone_number": "9012345678"
            },
            "id": "pmd_kwU1jeHpBC",
            "meta": {},
            "created_datetime": "2025-01-30T12:25:52.596Z"
        },
        "reference": "69a26371-53d1-4b34-8dfa-ae7a33092b9b",
        "status": "succeeded",
        "processor_response": {
            "type": "approved",
            "code": "00"
        },
        "created_datetime": "2025-01-30T12:32:40.207870937Z"
    }
}
```

<br />

# Testing your Integration

Depending on whether you want to test the redirect or push notification `next_action` in your integration, follow these steps to simulate the payment experience in test mode:

To test the redirect-based `next_action`, add the `X-Scenario-Key` header to your charge request with the value:

```curl cURL
curl --request POST \
--url 'https://developersandbox-api.flutterwave.com/charges' \
--header 'Content-Type: application/json' \
--header 'Accept: application/json' \
--header 'Authorization: Bearer{{YOUR_ACCESS_TOKEN}}' \
--header 'X-Trace-Id: {{YOUR_UNIQUE_TRACE_ID}}' \
--header 'X-Idempotency-Key: {{YOUR_UNIQUE_INDEMPOTENCY_KEY}}' \
--header 'X-Scenario-Key: scenario:auth_redirect' \
--data '{
  "reference": "13c7cffa-0ec0-4da2-a224-e166a71d7a61",
  "currency": "GHS",
  "customer_id": "cus_FLCIsFZR3C",
  "payment_method_id": "pmd_2B0BYBxn1G",
  "amount": 100
}'

```

You'll get a response similar to this:

```json 200 OK
{
    "status": "success",
    "message": "Charge created",
    "data": {
        "id": "chg_UlED8fc18O",
        "amount": 100,
        "fees": [
            {
                "type": "vat",
                "amount": 0
            },
            {
                "type": "app",
                "amount": 0
            },
            {
                "type": "merchant",
                "amount": 0
            },
            {
                "type": "stamp_duty",
                "amount": 0
            }
        ],
        "currency": "GHS",
        "customer_id": "cus_FLCIsFZR3C",
        "settled": false,
        "settlement_id": [],
        "meta": {},
        "next_action": {
            "type": "redirect_url",
            "redirect_url": {
                "url": "https://developer-sandbox-ui-sit.flutterwave.cloud/redirects?mobile_money&token=eyJhbGciOiJIUzI1NiJ9.eyJjbGllbnRJZCI6Ijc3YTZkOWViLTA2ODItNGZlZS05ODlmLWYxZTk1YzcwNGNhMiIsImNoYXJnZUlkIjoiY2hnX1VsRUQ4ZmMxOE8iLCJzdWIiOiI3N2E2ZDllYi0wNjgyLTRmZWUtOTg5Zi1mMWU5NWM3MDRjYTIiLCJpYXQiOjE3NDA0ODkwNjUsImV4cCI6MTc0MDQ4OTM2NX0.rMALQTjyAKQpIPsdqlldy3sCDsVLssymFssrtIBBjZI"
            }
        },
        "payment_method_details": {
            "type": "mobile_money",
            "mobile_money": {
                "network": "MTN",
                "country_code": "233",
                "phone_number": "9012345678"
            },
            "id": "pmd_2B0BYBxn1G",
            "meta": {},
            "created_datetime": "2025-02-25T12:45:44.718Z"
        },
        "reference": "6ca03b4e-9f34-4529-a741-a25352370a42",
        "status": "pending",
        "processor_response": {
            "type": "pending",
            "code": "02"
        },
        "created_datetime": "2025-02-25T13:11:05.095614706Z"
    }
}

```

The response contains a redirect link to our mock page, where you can simulate successful and failed customer attempts.

[block:image]
{
  "images": [
    {
      "image": [
        "https://files.readme.io/1aa348ac9853cf8f0ffe29ed5bdf21153cb84a8ec67e2db2604d7a9d8d69ff9e-Screenshot_2025-02-25_at_14.30.45.png",
        "",
        ""
      ],
      "align": "center"
    }
  ]
}
[/block]

[block:image]
{
  "images": [
    {
      "image": [
        "https://files.readme.io/bf49683316d837a726d03fd8dc95ac2bdb367af9546330517d24754f9c929b87-Screenshot_2025-02-25_at_14.28.41.png",
        "",
        ""
      ],
      "align": "center"
    }
  ]
}
[/block]

[block:image]
{
  "images": [
    {
      "image": [
        "https://files.readme.io/2b6ee9338b7aec7811cd5f2b1b9c2572f8987b2ec59ce239016b98ed146aea6e-Screenshot_2025-02-25_at_14.31.02.png",
        "",
        ""
      ],
      "align": "center"
    }
  ]
}
[/block]

Refer to the [testing helpers](/v4.0/docs/testing#mobile-money) for a complete list of scenario keys available for mobile money.

To simulate the push notification flow, simply omit the `X-Scenario-Key` header. Flutterwave will respond with a `next_action` of type `payment_instruction`, containing a message to the customer with authorization instructions.

# Next Steps

That’s it! You’ve now completed the full flow for accepting Mobile Money payments with Flutterwave. It doesn't end there, there is more:

* Learn about [settlements](/v4.0/docs/settlements) of successful payments into your Flutterwave balance.
* For cases where [refunds](/v4.0/docs/refunds) are necessary, see the refunds guide for more information on how to process transaction refunds.
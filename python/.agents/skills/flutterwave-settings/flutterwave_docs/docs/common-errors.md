> ## Documentation Index
> Fetch the complete documentation index at: https://developer.flutterwave.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Errors

Learn about our error codes and how to resolve them.

When you make an API request, errors can occur due to authentication failures, invalid input, or processing issues. It's important to handle these errors properly by understanding their structure, status codes, and related messages. You can explore the details below.

# Error Structure

If there’s an issue with your request, the API returns a `4XX` or `5XX` HTTP status code along with a structured error response. This response includes information about what went wrong.

```json 400 Bad Request
{
    "status": "failed",
    "error": {
        "type": "REQUEST_NOT_VALID",
        "code": "10400",
        "message": "Request is not valid",
        "validation_errors": [
            {
                "field_name": "payment_method_id",
                "message": "must not be null"
            },
            {
                "field_name": "currency",
                "message": "must not be null"
            }
        ]
    }
}
```

The general structure of the error contains:

| Parameter                 | Definition                                                                                        | Example                                                                           |
| :------------------------ | :------------------------------------------------------------------------------------------------ | :-------------------------------------------------------------------------------- |
| `status`                  | Indicates the outcome of the request.                                                             | `failed`                                                                          |
| `error.type`              | Describes the category of the error, such as validation, authentication, or processing issues.    | `REQUEST_NOT_VALID`                                                               |
| `error.code`              | A unique identifier for the error. Useful for debugging and custom error handling.                | `10400`                                                                           |
| `error.message`           | A short message that explains the error.                                                          | `Invalid card number`                                                             |
| `error.validation_errors` | A list of specific validation errors, usually provided when there are issues with the input data. | `[{ "field_name": "card.encrypted_card_number", "message": "must not be null" }]` |

<br />

# General Error Codes

When a request fails, it returns an error code to help identify the issue and guide troubleshooting. Below is a list of common error codes, their meanings, and potential causes:

| Code    | Error Type              | Definition                                                          | Possible cause                                                  |
| :------ | :---------------------- | :------------------------------------------------------------------ | :-------------------------------------------------------------- |
| `10400` | `REQUEST_NOT_VALID`     | The request was rejected due to invalid parameters or missing data. | Malformed request, missing parameters, or invalid JSON payload. |
| `10401` | `UNAUTHORIZATION`       | The request requires authentication or has invalid credentials.     | Missing API key, expired token, or incorrect credentials.       |
| `10403` | `FORBIDDEN`             | The client does not have permission to access the resource.         | Insufficient privileges or access restrictions.                 |
| `10404` | `RESOURCE_NOT_FOUND`    | The requested resource could not be found on the server.            | Nonexistent endpoint, incorrect URL, or deleted resource.       |
| `10409` | `RESOURCE_CONFLICT`     | A conflict occurred due to duplicate or conflicting data.           | Attempt to create an existing resource or version conflict.     |
| `10422` | `UNPROCESSABLE`         | The request was well-formed but contained invalid data.             | Failed validation due to incorrect or incomplete fields.        |
| `10500` | `INTERNAL_SERVER_ERROR` | An unexpected server error occurred while processing the request.   | System failure or unhandled exceptions.                         |

<br />

# Collections or Inflow Payments Error Codes

Below is a list of error codes you may encounter when collecting payments. If you keep getting persistent errors, please contact our support team for assistance.

| Code      | Error Type                                   | Definition                                                          | Possible Cause                                                                 |
| :-------- | :------------------------------------------- | :------------------------------------------------------------------ | :----------------------------------------------------------------------------- |
| `10400`   | `REQUEST_NOT_VALID`                          | The request was rejected due to invalid parameters or missing data. | The JSON body is malformed, or required parameters are missing.                |
| `10401`   | `UNAUTHORIZED`                               | The request requires authentication or has invalid credentials.     | Missing API credentials, expired token, or incorrect credentials.              |
| `10403`   | `FORBIDDEN`                                  | The client does not have permission to access the resource.         | Insufficient privileges or access restrictions.                                |
| `10404`   | `RESOURCE_NOT_FOUND`                         | The requested resource could not be found on the server.            | Nonexistent endpoint, incorrect URL, or deleted resource.                      |
| `10405`   | `METHOD_NOT_ALLOWED`                         | Method not allowed                                                  | You used GET instead of POST (or vice versa).                                  |
| `10409`   | `RESOURCE_CONFLICT`                          | A conflict occurred due to duplicate or conflicting data.           | Attempt to create an existing resource or version conflict.                    |
| `10422`   | `UNPROCESSABLE`                              | The request was well-formed but contained invalid data.             | Failed validation due to incorrect or incomplete fields.                       |
| `10500`   | `INTERNAL_SERVER_ERROR`                      | An unexpected server error occurred while processing the request.   | System failure or unhandled exceptions.                                        |
| `701500`  | `INVALID_PAGINATION_TYPE`                    | Invalid pagination type                                             | The pagination parameters (page, limit) are formatted incorrectly.             |
| `1100409` | `CHARGE_ALREADY_EXISTS`                      | Charge with reference already exists                                | You are reusing a transaction reference that has already been used.            |
| `1101422` | `CUSTOMER_NOT_FOUND_FOR_CHARGE`              | The Customer was not found for the charge.                          | The customer\_id provided does not exist.                                      |
| `1102422` | `PAYMENT_METHOD_NOT_FOUND_FOR_CHARGE`        | The Payment method was not found for the charge.                    | The payment\_method\_id is invalid or does not belong to this customer.        |
| `1104400` | `CARD_NOT_TOKENIZED`                         | The card is not tokenized.                                          | You sent raw card data to an endpoint expecting a token/nonce.                 |
| `1105500` | `CHARGE_FAILED`                              | Could not complete charge.                                          | General processing failure from the upstream provider.                         |
| `1106400` | `PAYMENT_METHOD_TYPE_MISSING`                | Missing payment method type                                         | The request body is missing the type field (e.g., card, bank\_transfer).       |
| `1107500` | `CHARGE_CREATION_FAILED`                     | Unable to create a charge                                           | System error during the initialization of the charge. Kindly retry.            |
| `1108400` | `CARD_RETOKENIZATION_REQUIRED`               | Please retokenize the card.                                         | The encryption or token used is invalid or expired.                            |
| `1110404` | `CHARGE_NOT_FOUND`                           | Charge not found                                                    | The charge ID provided does not exist.                                         |
| 1111400   | CHARGE\_FINALIZED                            | The Charge already has a final status                               | You cannot update or retry a transaction that is already successful or failed. |
| 1112400   | CHARGE\_UPDATE\_NOT\_ALLOWED                 | The charge cannot be updated                                        | The current state of the charge does not allow modification.                   |
| 1113500   | CHARGE\_UPDATE\_FAILED                       | Unable to update charge                                             | System error during the update process.                                        |
| 1114400   | ACCOUNT\_ID\_NOT\_FOUND                      | No accountId found                                                  | Internal configuration error regarding the merchant account.                   |
| 1118400   | INVALID\_CARD\_NUMBER                        | Invalid card number                                                 | The card number length is incorrect or failed the Luhn check.                  |
| 1119500   | FAILED\_TO\_INITIATE\_CHARGE                 | Failed to initiate charge                                           | The payment provider rejected the initialization request.                      |
| 1121400   | INVALID\_AUTHORIZATION                       | Failed to validate pre-existing charge                              | The PIN or OTP provided is incorrect.                                          |
| 1122400   | FAILED\_TO\_VALIDATE\_EXISTING\_CHARGE       | Failed to validate pre-existing charge                              | An error occurred while checking the status of a previous transaction.         |
| 1125400   | CURRENCY\_NOT\_SUPPORTED                     | Currency not supported for payment type                             | Example: Trying to use UGX with a payment method that only supports NGN.       |
| 1126400   | MOBILE\_MONEY\_COUNTRY\_CODE\_NOT\_SUPPORTED | Country code not supported for Mobile Money                         | The country code provided is not valid for mobile money.                       |
| 1127400   | MOBILE\_MONEY\_NETWORK\_NOT\_SUPPORTED       | Network not supported for Mobile Money.                             | The network (e.g., MTN, Airtel) is not supported in the selected region.       |
| 1128500   | PAYMENT\_CARD\_TOKENIZATION\_FAILED          | Payment card details tokenization failed                            | Encryption failed. Check your encryption keys and logic.                       |
| 1130400   | AMOUNT\_BELOW\_MINIMUM                       | Amount below the minimum for the payment type                       | The transaction amount is too small to be processed.                           |
| 1134422   | CARD\_EXPIRED                                | The Card has  expired                                               | The expiry date on the card is due.                                            |
| 1135422   | CARD\_EXPIRY\_YEAR\_OUT\_OF\_RANGE           | Card expiry year out of range                                       | The card expiry year provided is invalid.                                      |
| 1136422   | CARD\_EXPIRY\_MONTH\_OUT\_OF\_RANGE          | Card expiry month out of range                                      | The card expiry month provided is not between 01 and 12.                       |
| 1137400   | CLIENT\_ENCRYPTION\_ERROR                    | Unable to decrypt encrypted fields                                  | The encryption logic is incorrect, or the wrong encryption key was used.       |
| 1138422   | UNPROCESSABLE\_F4B\_RESPONSE                 | Unprocessable F4B response                                          | An error was received from the banking partner system.                         |
| 1139422   | UNPROCESSABLE\_CC\_RESPONSE                  | Unprocessable CC response                                           | An error was received from the card network/scheme.                            |
| 1140400   | CHARGE\_NOT\_SUCCESSFUL                      | The charge is not successful.                                       | The transaction was declined by the bank or failed fraud checks.               |
| 1141400   | REDIRECT\_URL\_INVALID                       | Redirect URL is invalid.                                            | The redirect URL format is incorrect.                                          |
| 1142400   | USSD\_BANK\_CODE\_INVALID                    | Invalid bank code                                                   | The USSD bank code provided is incorrect                                       |
| 1150400   | INVALID\_CHARGE                              | Please use the /virtual-accounts resource                           | You are attempting to create a bank transfer using the wrong endpoint.         |
| 1100409   | ORDER\_ALREADY\_EXISTS                       | Order with reference already exists                                 | Duplicate order reference.                                                     |
| 1101422   | CUSTOMER\_NOT\_FOUND\_FOR\_ORDER             | Customer not found for the order                                    | The customer\_id attached to the order is invalid.                             |
| 1102422   | PAYMENT\_METHOD\_NOT\_FOUND\_FOR\_ORDER      | Payment method not found for order                                  | The payment\_method\_id attached to the order is invalid.                      |
| 1110404   | ORDER\_NOT\_FOUND                            | Order not found                                                     | The Order ID provided does not exist.                                          |
| 1111400   | ORDER\_FINALIZED                             | Order already has final status                                      | You cannot modify an order that is already completed.                          |
| 1112400   | ORDER\_UPDATE\_NOT\_ALLOWED                  | Order update is not allowed                                         | The order state does not allow updates.                                        |
| 1143400   | CAPTURE\_AMOUNT\_INVALID                     | Capture amount is greater than the order amount                     | You cannot capture more funds than were authorized.                            |
| 1144400   | PAYMENT\_METHOD\_MISMATCH                    | The payment method does not match the order                         | The payment method in the charge request differs from the Order.               |
| 1144400   | CUSTOMER\_MISMATCH                           | Customer does not match the order customer                          | The customer in the charge request differs from the Order.                     |
| 1144400   | CURRENCY\_MISMATCH                           | Currency does not match the order currency                          | The currency in the charge request differs from the Order.                     |
| 1145400   | CAPTURE\_VOID\_NOT\_ALLOWED                  | The order cannot be captured or voided                              | The order is not in a state (e.g., authorized) that allows capture/void.       |
| 1145400   | PAYMENT\_METHOD\_INVALID                     | The payment method is invalid                                       | The payment method provided is not valid for this order type.                  |
| 1401404   | REFUND\_NOT\_FOUND                           | Refund not found                                                    | The Refund ID provided does not exist.                                         |
| 1402400   | REFUND\_AMOUNT\_INVALID                      | The refund amount cannot be more than the charge amount             | You are attempting to refund more than the original transaction value.         |
| 1403400   | REFUND\_CREATION\_FAILED                     | Refunds can't be initiated for pending transactions                 | You must wait for the transaction to be successful before refunding.           |
| 1404400   | REFUND\_ALREADY\_COMPLETED                   | Charge already refunded                                             | The transaction has already been fully refunded.                               |
| 1500404   | SETTLEMENT\_NOT\_FOUND                       | Settlement not found                                                | The Settlement ID provided does not exist.                                     |
| 1600400   | WEBHOOK\_URL\_INVALID                        | Webhook endpoint URL is invalid                                     | The URL provided is not a valid HTTP/HTTPS URL.                                |
| 1601404   | WEBHOOK\_ENDPOINT\_NOT\_FOUND                | Webhook endpoint not found                                          | No webhook configuration exists for this account.                              |
| 1602422   | UNPROCESSABLE\_SVIX\_RESPONSE                | Unprocessable Svix response                                         | Error communicating with the webhook provider (Svix).                          |
| 1603500   | INTERNAL\_SERVER\_ERROR\_SVIX                | Internal server error Svix response                                 | System failure with the webhook provider.                                      |
| 1700404   | CHARGEBACK\_NOT\_FOUND                       | Chargeback not found                                                | The Chargeback ID provided does not exist.                                     |
| 1703400   | CHARGEBACK\_DECLINE\_INVALID                 | Declined chargebacks must have a comment and proof                  | You rejected a chargeback without providing evidence.                          |
| 1704400   | CHARGEBACK\_PROOF\_INVALID                   | Invalid proof data                                                  | The file uploaded is corrupted or in an unsupported format.                    |
| 1705500   | CHARGEBACK\_PROOF\_UPLOAD\_FAILED            | Error uploading proof data                                          | System error during file upload.                                               |
| 1706400   | CHARGEBACK\_DUE\_DATE\_INVALID               | The chargeback due date is invalid                                  | The deadline for responding to this chargeback has passed.                     |
| 1707400   | CHARGEBACK\_AMOUNT\_INVALID                  | The chargeback amount is invalid                                    | The amount specified does not match the dispute amount.                        |
| 1708400   | CHARGEBACK\_HAS\_EXISTING\_CHARGE            | The charge already has an existing chargeback                       | A dispute is already in progress for this transaction.                         |
| 1800404   | CHECKOUT\_SESSION\_NOT\_FOUND                | Checkout section not found                                          | The session ID provided does not exist or has expired.                         |
| 1801409   | CHECKOUT\_SESSION\_ALREADY\_EXISTS           | Checkout session with reference already exists                      | Duplicate session reference.                                                   |
| 1900404   | VIRTUAL\_ACCOUNT\_NOT\_FOUND                 | Virtual account not found                                           | The Virtual Account reference provided does not exist.                         |
| 1900409   | VIRTUAL\_ACCOUNT\_REFERENCE\_ALREADY\_EXISTS | Virtual account with that reference already exists                  | You are reusing a reference for a new virtual account.                         |
| 1900500   | VIRTUAL\_ACCOUNT\_UPDATE\_FAILED             | Virtual account update failed                                       | System error during account update.                                            |
| 1900500   | FAILED\_TO\_CREATE\_VIRTUAL\_ACCOUNT         | Failed to create a virtual account                                  | System error during account creation.                                          |
| 10503     | VIRTUAL\_ACCOUNT\_CREATE\_TIMEOUT            | Request timeout                                                     | The provider took too long to generate the account. Retry.                     |
| 19400     | VIRTUAL\_ACCOUNT\_IS\_ALREADY\_INACTIVE      | The virtual account is already inactive                             | You are trying to deactivate an account that is already closed.                |

<br />

# Payout Error Codes

Transfers could fail due to different reasons. Read all possible error codes for payouts in the table below:

[block:parameters]
{
  "data": {
    "h-0": "Code",
    "h-1": "Error Type",
    "h-2": "Definitions",
    "h-3": "Possible Cause",
    "0-0": "`0301`",
    "0-1": "`TRANSFER_AMOUNT_EXCEEDS_LIMIT`",
    "0-2": "The transfer amount exceeds the allowed limit.",
    "0-3": "The amount you are trying to transfer exceeds the maximum allowed limit for a single transfer.",
    "1-0": "`0302`",
    "1-1": "`TRANSFER_AMOUNT_BELOW_LIMIT`",
    "1-2": "The transfer amount is below the minimum amount required.",
    "1-3": "You are trying to transfer an amount that is below the minimum allowed amount.",
    "2-0": "`0303`",
    "2-1": "`MONTHLY_TRANSFER_LIMIT_EXCEEDED`",
    "2-2": "You have exceeded your monthly transfer limit.",
    "2-3": "You have reached the cumulative value of transfers allowed for your account in a single month.",
    "3-0": "`0304`",
    "3-1": "`DAILY_TRANSFER_LIMIT_EXCEEDED`",
    "3-2": "The daily transfer limit has been reached.",
    "3-3": "You have reached the cumulative value of transfers allowed on your account in a day.",
    "4-0": "`0305`",
    "4-1": "`TRANSFER_LIMIT_NOT_SET_FOR_CURRENCY`",
    "4-2": "The transfer limit has not been set for this currency.",
    "4-3": "There is no configured transfer limit for the specified currency. Kindly contact support.",
    "5-0": "`0306`",
    "5-1": "`PAYOUT_CREATION_FAILED`",
    "5-2": "An error occurred while creating the payout.",
    "5-3": "Temporary service timeout. Kindly retry again.",
    "6-0": "`0307`",
    "6-1": "`INSUFFICIENT_BALANCE`",
    "6-2": "You do not have sufficient funds.",
    "6-3": "Your wallet does not have sufficient funds to cover the transfer amount and the applicable fee.",
    "7-0": "`0308`",
    "7-1": "`SERVICE_UNAVAILABLE`",
    "7-2": "The service is temporarily unavailable.",
    "7-3": "Bank maintenance or network downtime",
    "8-0": "`0309`",
    "8-1": "`TRANSFER_FAILED`",
    "8-2": "We encountered an issue processing your transfer.",
    "8-3": "The destination account is closed or dormant,  \nNetwork failure during processing.",
    "9-0": "`0310`",
    "9-1": "`PRICING_NOT_SET`",
    "9-2": "Pricing has not been set.",
    "9-3": "The transfer fee could not be determined. Kindly contact support.",
    "10-0": "`0311`",
    "10-1": "`CURRENCY_CONVERSION_NOT_SET`",
    "10-2": "Currency conversion has not been configured.",
    "10-3": "You are attempting a cross-currency transfer (e.g., USD Wallet to NGN Bank), but the exchange rate is not configured. Kindly contact support.",
    "11-0": "`0312`",
    "11-1": "`REJECTED_RECIPIENT_MERCHANT`",
    "11-2": "The recipient merchant is not eligible to receive transfers.",
    "11-3": "There are compliance or risk restrictions on the destination account.",
    "12-0": "`0313`",
    "12-1": "`INVALID_BANK_CODE`",
    "12-2": "The provided bank destination code is invalid.",
    "12-3": "You are passing an incorrect or outdated bank code.",
    "13-0": "`0314`",
    "13-1": "`UNABLE_TO_DETERMINE_COUNTRY`",
    "13-2": "The country for the provided bank code could not be determined.",
    "13-3": "The bank code format is incorrect.  \nThere is a mismatch between the bank code and the expected currency"
  },
  "cols": 4,
  "rows": 14,
  "align": [
    "left",
    "left",
    "left",
    "left"
  ]
}
[/block]

# Handling Timeout Errors

In some cases, requests may timeout if there is no feedback from our servers within a period of time (usually between 25 and 28 seconds). This typically applies to charge and order requests. If you encounter a timeout with another service API, please [contact our support team](https://flutterwave.com/ng/support/submit-request) for assistance.

When this happens, we return a `requires_requery` with an `HTTP 201 Created` status. This indicates that the charge is being processed and should not be retried.

```json requires_requery (201 Created Response)
{
    "status": "success",
    "message": "Charge created",
    "data": {
        "id": "chg_ZWf4Kiifxx",
        "amount": 250,
        ....
        "next_action": {
            "type": "requires_requery",
            "requires_requery": {}
        },
        "payment_method_details": {
            ...
        },
       ..
        "status": "pending",
        ...
        "created_datetime": "2026-05-14T13:33:15.625Z"
    }
}

```

When you receive this response, wait 20 seconds before calling the retrieve [charge](/v4/reference/charges_get)/[order](/v4/reference/orders_get) endpoints to fetch the updated `next_action` object.

```json Sample Retrieve Response
{
    "status": "success",
    "message": "Charge fetched",
    "data": {
        "id": "chg_tSn4fdwdwR",
        "amount": 250,
         ...    
        "next_action": {
            "type": "redirect_url",
            "redirect_url": {
                "url": "https://developersandbox.flutterwave.com/redirects?bank_account&token=eyJhbGciOiJIUzI1NiJ9.eyJjbGllbnRJZCI6IjQ0OTllNjBiLThkYzgtNDdlMy05ZDYyLWQwOTUyNjA1ZTYyOSIsImNoYXJnZUlkIjoiY2hnX3RTbjRmZHdkd1IiLCJzdWIiOiI0NDk5ZTYwYi04ZGM4LTQ3ZTMtOWQ2Mi1kMDk1MjYwNWU2MjkiLCJpYXQiOjE3NzkyMjY5MzAsImV4cCI6MTc3OTIyNzIzMH0.lnGvyF4_kWIPW_G0-qWWV1jwGeD0anmsqkXdKN58tSc"
            }
        },
        "payment_method_details": {
            "type": "bank_account",
            "bank_account": {},
            "id": "pmd_f5hpfzTraH",
            "meta": {},
            "created_datetime": "2026-05-19T21:41:57.493Z"
        },
        "redirect_url": "https://flutterwave.com/",
        "reference": "TRN-vL11q2TcVqhc",
        "status": "pending",
        "processor_response": {
            "type": "pending",
            "code": "02"
        },
        "created_datetime": "2026-05-19T21:42:10.654Z"
    }
}

```

If the retrieve request still returns a `requires_requery` response, retry the request in 40 seconds. Transactions that remain unresolved after a minute will transition to a failed status.

To safely retry a request, add the `X-Idempotency-Key` header to your request to prevent duplicate transactions.

```Text Sample Request
curl --request POST \
--url 'https://developersandbox-api.flutterwave.com/charges' \
--header 'Authorization: Bearer {{ACCESS TOKEN}}' \
--header 'Content-Type: application/json' \
--header 'X-Idempotency-Key: {{X_IDEMPOTENCY_KEY}}' \
--data '{
   "reference": "TRN-64OVUUz9Tul7",
   "currency": "USD",
   "customer_id": "cus_9zKqBW94OP",
   "payment_method_id": "pmd_gZvoGry0vq",
   "redirect_url":"https://flutterwave.com/",
   "amount": 250,
   "meta":{
     "person_name": "Derek Jones",
     "role": "Developer"
   }
 }'

```

<br />

# Rate Limiting

We rate-limit every API endpoint to keep the platform stable and fast for everyone building on it. When these limits are exceeded, the API returns an `HTTP 429 Too Many Requests response`. In some cases, intermediary infrastructure such as CDNs, WAFs, or traffic protection services may return non-JSON responses (for example, HTML error pages such as `Cloudflare 1015 responses`) before requests reach the API origin.

Rate limits may be enforced using a combination of signals: API credentials, account identifiers, IP addresses, request volume, and concurrent request behaviour. Your integration should ensure that both request throughput and concurrent in-flight requests remain within supported limits.

The current limit is 500 API requests per minute.

### Managing Rate Limits

Rate limiting should be considered as part of your service architecture and traffic management strategy. These practices reduce the likelihood of rate limiting in systems:

1. Design workflows to minimise unnecessary API calls.
2. Use caching and batching where appropriate to reduce the frequency of requests.
3. Implement idempotency to prevent duplicates during retries.
4. Always use webhooks and event-driven integrations instead of aggressive polling (this should only be considered as a last resort).
5. Limit request concurrency and avoid unbounded parallel processing patterns.
6. Ensure your application gracefully handles non-JSON error responses returned by intermediary systems.

<br />

### Retry Strategy

If you receive an `HTTP 429 Too Many Requests` response or intermediary throttling responses such as `Cloudflare 1015`, implement a controlled retry strategy:

1. Stop sending immediate follow-up requests after throttling occurs.
2. Retry requests using exponential backoff with randomized jitter. For example, wait 1s, then 2s, then 4s, adding a small random offset each time so retries from multiple clients don't sync up.
3. Increase the delay gradually with each attempt.
4. Set retry limits to avoid infinite retry loops.
5. Avoid high-frequency polling or uncontrolled concurrent retries that may continue triggering restrictions.

Retries may help recover from temporary traffic bursts. Repeated rate-limit responses usually indicate that request patterns, concurrency levels, or polling strategies should be redesigned.
# Order state machine

The code is [`machine.py`](../services/api/src/safebuy_api/orders/machine.py). It has no database or web code, so the rules can be tested completely: the tests try every combination of status, action and role.

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> offered: offer
    offered --> accepted: accept
    accepted --> paid_held: hold_payment
    paid_held --> dispatched: dispatch
    dispatched --> delivered: confirm_delivery
    delivered --> released: approve or auto_release
    paid_held --> disputed: dispute_not_received
    dispatched --> disputed: dispute_not_received
    delivered --> disputed: dispute_wrong_item
    disputed --> released: resolve_release
    disputed --> refunded: resolve_refund
    draft --> cancelled: cancel
    offered --> cancelled: cancel
    accepted --> cancelled: cancel
    offered --> expired: expire
    accepted --> expired: expire
    released --> [*]
    refunded --> [*]
    cancelled --> [*]
    expired --> [*]
```

| Action | Who | Condition |
|---|---|---|
| `offer` | Whoever created the order | |
| `accept` | The other party | Offer has not expired |
| `cancel` | Buyer or vendor | Before payment |
| `expire` | System | Offer expiry has passed, and nothing was paid |
| `hold_payment` | System, when the provider confirms | |
| `dispatch` | Vendor | |
| `confirm_delivery` | Buyer, or an admin with a reason | |
| `approve` | Buyer | |
| `auto_release` | System | Inspection window has ended |
| `dispute_not_received` | Buyer | Delivery deadline has passed |
| `dispute_wrong_item` | Buyer, with a reason | Inspection window is still open |
| `resolve_release`, `resolve_refund` | Admin, with a reason | |

## Why it works this way

- **The vendor cannot confirm delivery.** Confirming starts the countdown to automatic release, so a dishonest vendor could otherwise be paid for something that never arrived.
- **The two disputes are separate** because the evidence differs. A wrong item needs photos of what arrived. A missing item needs proof of payment and no confirmed delivery.
- **Automatic release protects honest vendors** from a buyer who receives the item and goes quiet.
- **At the exact deadline the buyer still has the benefit.** Accepting and disputing are allowed at that moment; expiry and automatic release are not.

The machine says what may happen. Setting the deadlines, moving money and sending messages belong to the code that calls it, which arrives in sprints 4 to 6.

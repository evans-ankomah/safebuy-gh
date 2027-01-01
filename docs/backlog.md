# Backlog

The source text for the Jira tickets. Once Jira is loaded, Jira is where work is tracked and this file is only the starting point.

Points are first estimates on a 1, 2, 3, 5, 8 scale. The plan assumes about 15 to 22 points a sprint. Adjust it after sprint 1 shows the real pace.

## Sprints

| Sprint | Dates | Goal | Points |
|---|---|---|---|
| 1 | 4–15 Jan 2027 | The foundation is reviewed, merged and running on your machine | 17 |
| 2 | 18–29 Jan 2027 | Someone can sign in and look up a vendor | 21 |
| 3 | 1–12 Feb 2027 | Buyers can report vendors and save what they were promised | 21 |
| 4 | 15–26 Feb 2027 | A buyer and vendor can agree an order through a SafeBuy link | 21 |
| 5 | 1–12 Mar 2027 | Test payments are held, released and refunded | 21 |
| 6 | 15–26 Mar 2027 | Deliveries are checked and disputes are decided | 22 |

Stories in sprints 1 and 2 are ready to start. Later ones are outlines to refine in the sprint before.

---

## Epic F: Foundation

A base that is safe to build on.

### F-1 Review and merge the foundation
Sprint 1 · 3 points · Highest

As the developer, I want to review the foundation before building on it, so that I agree with the decisions it makes.

- The five decision records are accepted or changed.
- The order rules match how I expect a purchase to work.
- **Check everything** passes in VS Code and the pull request is merged into `main`. GitHub checks are optional.

### F-2 Run everything locally
Sprint 1 · 2 points · Highest

As the developer, I want the whole app running on my machine, so that I can work without a cloud account.

- Docker is installed and `docker compose up --detach --wait` succeeds.
- Migrations run against the local database.
- The status page shows the API, database and job queue as working.
- Anything wrong or missing in the README steps is corrected.

### F-3 Protect the main branch
Sprint 1 · 1 point · High

As the developer, I want `main` protected, so that broken code cannot reach it.

- Changes reach `main` only through a pull request.
- GitHub checks are optional for now. **Check everything** is run in VS Code before merging.
- Force pushes and deletion are blocked.
- Secret scanning and dependency alerts are on.

### F-4 Package each service as a container
Sprint 1 · 5 points · Medium

As the developer, I want container images for the web app, API and worker, so that they run the same way everywhere.

- Each service has a small image that does not run as root.
- One command starts the full app locally.
- CI builds all three images.
- No secret is stored in an image.

### F-5 Decide how people sign in
Sprint 1 · 3 points · Highest

As the product owner, I want the sign-in method decided, so that sprint 2 can start.

- SMS code, WhatsApp code and password are compared on cost, reach in Ghana and security.
- The decision covers session length, sign-out and a lost or recycled phone number.
- It is written as ADR 0006.

### F-6 Set privacy and retention rules
Sprint 1 · 3 points · High

As the product owner, I want to know what personal data we keep and for how long, so that privacy is designed in.

- Each kind of personal data has a purpose and a retention period.
- The rules cover deletion requests when an order has history that cannot be deleted.
- Duties under the Data Protection Act, 2012 (Act 843) are listed, with open legal questions marked.

---

## Epic I: Identity and roles

People can sign in, and the app knows what they may do.

### I-1 Sign up and sign in
Sprint 2 · 8 points · Highest

As a buyer or vendor, I want to sign in with my phone, so that my orders and reports belong to me.

- Sign-in works as decided in F-5.
- Ghana numbers typed as `024…`, `+233…` or `233…` reach the same account.
- Codes expire, work once and lock after repeated wrong attempts.
- Requests are limited per number and per network address.
- The response is the same whether or not an account exists.
- Tests use a fake message sender, so no SMS is sent.

### I-2 Sessions and sign-out
Sprint 2 · 3 points · Highest

As a user, I want to stay signed in safely, so that I need not sign in every visit.

- The session is in a secure cookie that page scripts cannot read.
- Signing out ends the session on the server.
- Forms are protected against cross-site requests.

### I-3 Admin access
Sprint 2 · 2 points · High

As an admin, I want admin pages limited to admins, so that moderation is controlled.

- Non-admins are refused by the API, not only by hidden buttons.
- The first admin is created with a documented command.
- Nobody can make themselves an admin through the API.

---

## Epic V: Vendor lookup and scam reports

Buyers can check a vendor before paying.

### V-1 Look up a vendor
Sprint 2 · 5 points · Highest

As a buyer, I want to search an Instagram, Facebook or WhatsApp handle, so that I can judge a vendor before I pay.

- `@Shop`, `shop` and a profile link find the same vendor.
- The result shows what is known: profile status, age and number of published reports.
- An unknown vendor says "We have no information", never "Safe".
- It works without signing in, with a request limit.

### V-2 Claim a vendor profile
Sprint 2 · 3 points · High

As a vendor, I want to claim my profile, so that buyers know it is really mine.

- The vendor proves control of the handle, for example with a code in their bio.
- An uploaded certificate is not accepted as proof.
- A claimed profile looks different from an unclaimed one, and neither says "verified".

### V-3 Report a vendor
Sprint 3 · 5 points · Highest

As a buyer, I want to report a bad experience, so that others are warned.

- The buyer chooses not received, wrong item or other, and describes what happened.
- The report stays private until it is reviewed.
- Reporting a vendor we have not seen creates an unclaimed profile.

### V-4 Moderate reports
Sprint 3 · 5 points · Highest

As an admin, I want to review reports before they are public, so that false claims do not harm honest vendors.

- An admin can publish or reject a report with a reason.
- Phone numbers and other private details are removed before publishing.
- The decision records who made it and when.

### V-5 Reply to a report
Sprint 3 · 3 points · Medium

As a vendor, I want to answer a published report, so that buyers see both sides.

- A vendor with a claimed profile can post one reply and ask for a review.
- Replies are moderated too.

---

## Epic S: Listing snapshots

What was promised is saved and cannot be changed.

### S-1 Upload photos safely
Sprint 3 · 5 points · Highest

As a user, I want to upload photos from my phone, so that I can save evidence.

- Uploads go to private storage through a short-lived link.
- Real file type and size are checked, metadata is removed and the image is re-encoded.
- An interrupted upload can be retried.

### S-2 Save a listing snapshot
Sprint 3 · 3 points · Highest

As a buyer, I want to save a listing's photos, price and description, so that the vendor cannot change the story later.

- A saved snapshot cannot be edited.
- It shows when it was saved and a fingerprint of its contents.
- A pasted link is stored but never opened by the server.

---

## Epic O: SafeBuy links and orders

A buyer and vendor agree a purchase through a link shared in chat.

### O-1 Create a SafeBuy link
Sprint 4 · 5 points · Highest

As a buyer or vendor, I want to turn a snapshot into a link, so that I can share the deal in WhatsApp.

- The link shows photos, price, delivery terms and expiry.
- It cannot be guessed and shows no phone number.
- It has a useful preview when pasted into WhatsApp.

### O-2 Accept or decline an offer
Sprint 4 · 5 points · Highest

As the other party, I want to accept or decline, so that we both agree on the same terms.

- The person who made the offer cannot accept it.
- Expired offers cannot be accepted.
- If two people open one link, only the first to accept becomes the buyer.

### O-3 Follow an order
Sprint 4 · 5 points · High

As a buyer or vendor, I want to see an order's status and history, so that I know what happens next.

- Each status explains whose turn it is and any deadline.
- Only the buyer, the vendor and admins can open it.

### O-4 Apply order rules in the API
Sprint 4 · 3 points · Highest

As the developer, I want every change to go through the state machine, so that no endpoint can skip a rule.

- Status and history are saved together, with the order locked.
- Two actions at the same moment cannot both succeed.

### O-5 Expire old offers
Sprint 4 · 3 points · Medium

As a user, I want unanswered offers to close, so that old links stop working.

- A scheduled job expires overdue orders and is safe to run twice.

---

## Epic P: Held payments (test mode)

The full payment journey, with no real money.

### P-1 Establish what Paystack test mode can do
Sprint 5 · 3 points · Highest

As the product owner, I want to know how holding, releasing and refunding can be represented, so that we build something realistic.

- The findings are written as a decision record, including what only a licensed partner could do.

### P-2 Pay for an order in test mode
Sprint 5 · 8 points · Highest

As a buyer, I want to pay for an accepted order, so that the vendor knows the money is there.

- The app accepts test keys only and refuses to start with a live key.
- The payment counts only after the provider confirms it to our server.
- Repeated or forged confirmations change nothing.
- The page says clearly that no real money moves.

### P-3 Release or refund
Sprint 5 · 5 points · Highest

As a buyer or vendor, I want the held payment to follow the order's outcome, so that it ends in the right place.

- Approval and automatic release pay the vendor; a refund decision returns the money.
- A failed attempt is retried without paying twice.

### P-4 Reconcile payments
Sprint 5 · 5 points · High

As an admin, I want differences between our records and the provider found, so that no payment is lost.

- A daily check lists mismatches, including payments that arrived after an order expired.

---

## Epic D: Delivery check and disputes

Disagreements are settled with evidence.

### D-1 Record a delivery
Sprint 6 · 3 points · Highest

As a buyer, I want to confirm delivery and add photos, so that there is a record of what arrived.

- Confirming starts the inspection window and shows when it ends.
- Photos can be added on a slow connection.

### D-2 Compare photos
Sprint 6 · 8 points · High

As an admin, I want delivery photos compared with the listing, so that I can see likely differences quickly.

- The model is measured on a labelled set of photos before anyone sees its scores.
- The score is shown as a hint, with its limits explained.
- An order moves forward normally if the comparison fails.

### D-3 Open a dispute
Sprint 6 · 3 points · Highest

As a buyer, I want to dispute a missing or wrong item, so that payment is not released.

- A missing item can be disputed after the delivery deadline, and a wrong item during inspection.
- Both sides can add photos and notes.

### D-4 Decide a dispute
Sprint 6 · 5 points · Highest

As an admin, I want all the evidence on one page, so that I can decide fairly.

- The page shows the snapshot, delivery photos, history and notes together.
- The decision needs a reason, which both sides can read.

### D-5 Release automatically
Sprint 6 · 3 points · High

As a vendor, I want payment released when a buyer goes quiet, so that I am not left waiting.

- Release happens only after the inspection window ends with no dispute.
- The buyer is reminded before it does.

---

## Epic W: WhatsApp and vendor verification

Later ideas with no sprint. Estimate them when they get close.

### W-1 WhatsApp status updates
No sprint · Not estimated · Low

As a user, I want order updates in WhatsApp, so that I need not check the website.

- Messages are sent only to people who agreed to receive them.

### W-2 Verify a vendor's identity
No sprint · Not estimated · Low

As a buyer, I want to know a vendor's identity was checked, so that I can trust them more.

- A lawful and affordable way to check official ID is found before anything is built.

### W-3 Rider hand-over
No sprint · Not estimated · Low

As a rider, I want to record a hand-over with a photo, so that delivery does not depend on the buyer alone.

- The rider sees only what they need for the delivery.

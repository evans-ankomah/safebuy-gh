# Backlog

Every ticket, copied from Jira on 2 January 2027. Jira tracks progress; this copy lets anyone with the code read a ticket. If a ticket changes in Jira, change it here too.

Older documents use the short code in brackets, such as F-6.

## Sprints

| Sprint | Dates | Goal | Points |
|---|---|---|---|
| 1 | 4–15 Jan 2027 | The foundation is reviewed, merged and running on your machine | 17 |
| 2 | 18–29 Jan 2027 | Someone can sign in and look up a vendor | 21 |
| 3 | 1–12 Feb 2027 | Buyers can report vendors and save what they were promised | 21 |
| 4 | 15–26 Feb 2027 | A buyer and vendor can agree an order through a SafeBuy link | 21 |
| 5 | 1–12 Mar 2027 | Test payments are held, released and refunded | 21 |
| 6 | 15–26 Mar 2027 | Deliveries are checked and disputes are decided | 22 |

## Sprint 1: Foundation

### SAF-9 Review and merge the foundation (F-1)

Priority: Highest

As the developer, I want to review the foundation before building on it, so that I agree with the decisions it makes.

- The five decision records are accepted or changed.
- The order rules match how I expect a purchase to work.
- **Check everything** passes in VS Code and the pull request is merged into `main`. GitHub checks are optional.

### SAF-10 Run everything locally (F-2)

Priority: Highest

As the developer, I want the whole app running on my machine, so that I can work without a cloud account.

- Docker is installed and `docker compose up --detach --wait` succeeds.
- Migrations run against the local database.
- The status page shows the API, database and job queue as working.
- Anything wrong or missing in the README steps is corrected.

### SAF-11 Protect the main branch (F-3)

Priority: High

As the developer, I want `main` protected, so that broken code cannot reach it.

- Changes reach `main` only through a pull request.
- GitHub checks are optional for now. **Check everything** is run in VS Code before merging.
- Force pushes and deletion are blocked.
- Secret scanning and dependency alerts are on.

### SAF-12 Package each service as a container (F-4)

Priority: Medium

As the developer, I want container images for the web app, API and worker, so that they run the same way everywhere.

- Each service has a small image that does not run as root.
- CI builds all three images.
- No secret is stored in an image.

### SAF-43 Start the full app with one command (F-7)

Priority: Medium

As the developer, I want one command to start every service together, so that I can test the whole app the way it will run.

- One command starts the web app, API, worker, database, queue and storage.
- The status page shows every part as working.
- The README explains how to start, stop and reset it.

### SAF-13 Decide how people sign in (F-5)

Priority: Highest

As the product owner, I want the sign-in method decided, so that sprint 2 can start.

- SMS code, WhatsApp code and password are compared on cost, reach in Ghana and security.
- The decision covers session length, sign-out and a lost or recycled phone number.
- It is written as ADR 0006.

### SAF-14 Set privacy and retention rules (F-6)

Priority: High

As the product owner, I want to know what personal data we keep and for how long, so that privacy is designed in.

- Each kind of personal data has a purpose and a retention period.
- The rules cover deletion requests when an order has history that cannot be deleted.
- Duties under the Data Protection Act, 2012 (Act 843) are listed, with open legal questions marked.

## Sprint 2: Sign-in and vendor lookup

### SAF-15 Sign up and sign in (I-1)

Priority: Highest

As a buyer or vendor, I want to sign in with my phone, so that my orders and reports belong to me.

- Sign-in works as decided in SAF-13.
- Ghana numbers typed as `024…`, `+233…` or `233…` reach the same account.
- Codes expire and work once.
- Tests use a fake message sender, so no SMS is sent.

### SAF-44 Protect sign-in from abuse (I-4)

Priority: Highest

As a user, I want sign-in protected from guessing and spam, so that nobody can take over my account.

- Codes lock after repeated wrong attempts.
- Requests are limited per number and per network address.
- The response is the same whether or not an account exists.

### SAF-16 Sessions and sign-out (I-2)

Priority: Highest

As a user, I want to stay signed in safely, so that I need not sign in every visit.

- The session is in a secure cookie that page scripts cannot read.
- Signing out ends the session on the server.
- Forms are protected against cross-site requests.

### SAF-17 Admin access (I-3)

Priority: High

As an admin, I want admin pages limited to admins, so that moderation is controlled.

- Non-admins are refused by the API, not only by hidden buttons.
- The first admin is created with a documented command.
- Nobody can make themselves an admin through the API.

### SAF-18 Look up a vendor (V-1)

Priority: Highest

As a buyer, I want to search an Instagram, Facebook or WhatsApp handle, so that I can judge a vendor before I pay.

- `@Shop`, `shop` and a profile link find the same vendor.
- It works without signing in, with a request limit.

### SAF-45 Show what is known about a vendor (V-6)

Priority: Highest

As a buyer, I want a clear vendor page, so that I can judge the risk without guessing.

- The page shows profile status, age and number of published reports.
- An unknown vendor says "We have no information", never "Safe".

### SAF-19 Claim a vendor profile (V-2)

Priority: High

As a vendor, I want to claim my profile, so that buyers know it is really mine.

- The vendor proves control of the handle, for example with a code in their bio.
- An uploaded certificate is not accepted as proof.
- A claimed profile looks different from an unclaimed one, and neither says "verified".

## Sprint 3: Reports and listing snapshots

### SAF-20 Report a vendor (V-3)

Priority: Highest

As a buyer, I want to report a bad experience, so that others are warned.

- The buyer chooses not received, wrong item or other, and describes what happened.
- The report stays private until it is reviewed.

### SAF-46 Report a vendor we have not seen before (V-7)

Priority: Highest

As a buyer, I want to report a vendor who is not listed yet, so that new scammers are recorded too.

- Reporting an unknown handle creates an unclaimed profile.
- Different spellings of one handle do not create duplicate profiles.
- The new profile shows nothing from the report until it is published.

### SAF-21 Moderate reports (V-4)

Priority: Highest

As an admin, I want to review reports before they are public, so that false claims do not harm honest vendors.

- An admin can publish or reject a report with a reason.
- The decision records who made it and when.

### SAF-47 Remove private details from reports (V-8)

Priority: Highest

As an admin, I want private details removed before a report is published, so that nobody's personal data is exposed.

- Phone numbers are highlighted for the admin to remove.
- The admin can edit the public version, and the original stays private and unchanged.
- The admin sees the public version before publishing it.

### SAF-22 Reply to a report (V-5)

Priority: Medium

As a vendor, I want to answer a published report, so that buyers see both sides.

- A vendor with a claimed profile can post one reply and ask for a review.
- Replies are moderated too.

### SAF-23 Upload photos safely (S-1)

Priority: Highest

As a user, I want to upload photos from my phone, so that I can save evidence.

- Uploads go to private storage through a short-lived link.
- An interrupted upload can be retried.

### SAF-48 Check and clean uploaded photos (S-3)

Priority: Highest

As a user, I want uploaded photos checked and cleaned, so that they are safe to open and do not reveal my location.

- Real file type and size are checked, not just the file name.
- Metadata, including location, is removed and the image is re-encoded.
- A photo cannot be viewed until these checks pass.

### SAF-24 Save a listing snapshot (S-2)

Priority: Highest

As a buyer, I want to save a listing's photos, price and description, so that the vendor cannot change the story later.

- A saved snapshot cannot be edited.
- It shows when it was saved and a fingerprint of its contents.
- A pasted link is stored but never opened by the server.

## Sprint 4: SafeBuy links and orders

### SAF-28 Apply order rules in the API (O-4)

Priority: Highest

As the developer, I want every change to go through the state machine, so that no endpoint can skip a rule.

- Status and history are saved together, with the order locked.
- Two actions at the same moment cannot both succeed.

### SAF-25 Create a SafeBuy link (O-1)

Priority: Highest

As a buyer or vendor, I want to turn a snapshot into a link, so that I can share the deal in WhatsApp.

- The link shows photos, price, delivery terms and expiry.
- It cannot be guessed and shows no phone number.

### SAF-49 Preview a SafeBuy link in WhatsApp (O-6)

Priority: High

As a buyer or vendor, I want the link to show a useful preview in chat, so that the other person trusts it enough to open it.

- Pasting the link into WhatsApp shows the item name, price and photo.
- The preview shows no phone number or personal name.
- An expired link shows that it has expired.

### SAF-26 Accept or decline an offer (O-2)

Priority: Highest

As the other party, I want to accept or decline, so that we both agree on the same terms.

- The person who made the offer cannot accept it.
- Expired offers cannot be accepted.

### SAF-50 Handle two people opening one link (O-7)

Priority: Highest

As a vendor, I want one link to lead to one buyer, so that I never sell the same item twice.

- If two people open one link, only the first to accept becomes the buyer.
- The second person sees that the offer has been taken, with no details about the buyer.
- A test covers both people accepting at the same moment.

### SAF-27 Follow an order (O-3)

Priority: High

As a buyer or vendor, I want to see an order's current status, so that I know what happens next.

- Each status explains whose turn it is and any deadline.
- Only the buyer, the vendor and admins can open it.

### SAF-51 See an order's full history (O-8)

Priority: High

As a buyer or vendor, I want to see everything that happened on an order, so that there is no argument about it later.

- Each entry shows what changed, when, and whether the buyer, vendor, an admin or the system did it.
- Entries cannot be edited or removed.

### SAF-29 Expire old offers (O-5)

Priority: Medium

As a user, I want unanswered offers to close, so that old links stop working.

- A scheduled job expires overdue orders and is safe to run twice.

## Sprint 5: Test payments

### SAF-30 Establish what Paystack test mode can do (P-1)

Priority: Highest

As the product owner, I want to know how holding, releasing and refunding can be represented, so that we build something realistic.

- The findings are written as a decision record, including what only a licensed partner could do.

### SAF-31 Pay for an order in test mode (P-2)

Priority: Highest

As a buyer, I want to pay for an accepted order, so that the vendor knows the money is there.

- The app accepts test keys only and refuses to start with a live key.
- The page says clearly that no real money moves.
- A cancelled or failed payment can be tried again.

### SAF-52 Confirm payments securely (P-5)

Priority: Highest

As a vendor, I want an order marked as paid only when the payment is real, so that I never send an item for a fake payment.

- The payment counts only after the provider confirms it to our server.
- Forged confirmations are rejected and recorded.
- A repeated confirmation changes nothing.
- The amount and currency must match the order.

### SAF-32 Release payment to the vendor (P-3)

Priority: Highest

As a vendor, I want the held payment released when an order is completed, so that I am paid for what I delivered.

- Buyer approval, automatic release and a decision for the vendor all release the payment.
- A failed release is retried without paying twice.

### SAF-53 Refund the buyer (P-6)

Priority: Highest

As a buyer, I want my test payment returned when a dispute goes my way, so that the order ends fairly.

- A refund decision returns the full amount.
- A failed refund is retried without refunding twice.
- The buyer can see whether the refund is pending or done.

### SAF-33 Reconcile payments (P-4)

Priority: High

As an admin, I want differences between our records and the provider found, so that no payment is lost.

- A daily check lists mismatches, including payments that arrived after an order expired.

## Sprint 6: Delivery and disputes

### SAF-34 Record a delivery (D-1)

Priority: Highest

As a buyer, I want to confirm delivery and add photos, so that there is a record of what arrived.

- Confirming starts the inspection window and shows when it ends.
- Photos can be added on a slow connection.

### SAF-36 Open a dispute (D-3)

Priority: Highest

As a buyer, I want to dispute a missing or wrong item, so that payment is not released.

- A missing item can be disputed after the delivery deadline, and a wrong item during inspection.
- Both sides can add photos and notes.

### SAF-55 See all dispute evidence on one page (D-7)

Priority: Highest

As an admin, I want all the evidence on one page, so that I do not miss anything before deciding.

- The page shows the snapshot, delivery photos, order history and notes together.
- Missing evidence is clearly marked as missing.
- Only admins can open it.

### SAF-37 Decide a dispute (D-4)

Priority: Highest

As an admin, I want to settle a dispute with a clear decision, so that the payment goes to the right person.

- The admin chooses to release or refund.
- The decision needs a reason, which both sides can read.
- The decision records who made it and when.

### SAF-35 Compare photos (D-2)

Priority: High

As an admin, I want delivery photos compared with the listing, so that I can see likely differences quickly.

- The score is shown as a hint, with its limits explained.
- Scores stay hidden until SAF-54 shows they are good enough.
- An order moves forward normally if the comparison fails.

### SAF-54 Measure how well photo comparison works (D-6)

Priority: High

As the product owner, I want the photo comparison measured first, so that nobody relies on a score that is often wrong.

- It is tested on a labelled set of matching and non-matching photos that we are allowed to use.
- The results show how often it is wrong in each direction.
- A written decision says whether it is good enough to show to admins.

### SAF-38 Release automatically (D-5)

Priority: High

As a vendor, I want payment released when a buyer goes quiet, so that I am not left waiting.

- Release happens only after the inspection window ends with no dispute.
- The buyer is reminded before it does.

## Not in a sprint yet

### SAF-62 Get notified about an order (O-9)

Priority: High

As a buyer or vendor, I want to be told when I need to act, so that I do not miss a deadline.

- The right person is notified when it is their turn and before a deadline passes.
- The same event never sends two notifications.
- Messages contain no private details, only a link that needs sign-in.
- Tests use a fake sender.

### SAF-63 Download or delete my data (I-5)

Priority: High

As a user, I want to download my data or close my account, so that I stay in control of my information.

- I can download the personal data held about me.
- Closing my account deletes or anonymises data as set out in SAF-14.
- An account with an open order or dispute cannot be closed until it ends, and the page says why.

### SAF-56 Test the main journeys from start to finish (Q-1)

Priority: High

As the developer, I want the main journeys tested in a real browser, so that a change cannot quietly break them.

- Tests cover a successful order, a missing item and a wrong item.
- They run in CI with fake payments and messages.
- A failure saves a screenshot.

### SAF-57 Make the app accessible (Q-2)

Priority: High

As a person with a disability, I want to use every main page, so that I am protected like any other buyer.

- The main pages are checked against WCAG 2.2 level AA.
- Every main journey works with only a keyboard, and with a screen reader.
- Automatic accessibility checks run in CI.

### SAF-58 Work well on slow phones and connections (Q-3)

Priority: Medium

As a buyer on mobile data, I want pages to load quickly and use little data, so that I can check a vendor while chatting.

- Limits for page size and load time are agreed and written down.
- Vendor lookup and the SafeBuy link page meet them on a simulated slow connection.
- CI fails when a page goes over its size limit.

### SAF-59 Review security before launch (Q-4)

Priority: High

As the product owner, I want the app's security reviewed, so that people's data and orders are safe before launch.

- Every risk in the threat model is marked as handled, accepted or open.
- Tests confirm that one user cannot open another user's orders, photos or reports.
- No serious problem is left open at launch.

### SAF-60 Back up and restore data (Q-5)

Priority: High

As the product owner, I want backups that are known to work, so that a failure does not lose orders or evidence.

- The database and photos are backed up on a schedule.
- A restore is tested, and the steps and time taken are written down.
- Backups follow the retention rules from SAF-14.

### SAF-61 Get alerted when something breaks (Q-6)

Priority: High

As the developer, I want to hear about problems before users report them, so that I can fix them quickly.

- I am alerted when the app is down, errors rise or jobs stop being processed.
- Each alert says what to check first.
- Logs and alerts contain no phone numbers, codes or keys.

### SAF-64 Ask for a dispute decision to be reviewed (D-8)

Priority: Medium

As a buyer or vendor, I want to ask for a second look at a decision, so that a mistake can be corrected.

- Each side can ask once, within a set time, and must give a reason.
- The payment stays held until the review ends or the time to ask runs out.
- The order rules are updated and tested to allow this.

### SAF-65 Show a vendor's track record (V-9)

Priority: Medium

As a buyer, I want to see how a vendor's past orders went, so that I can trust vendors who deliver.

- The vendor page shows completed orders and how many ended in a dispute.
- Vendors with few orders are shown as "Not enough orders yet", not given a rate.
- Orders between the same buyer and vendor cannot inflate the record.

### SAF-66 Spot reused product photos (S-4)

Priority: Low

As a buyer, I want to know if a product photo was used by another vendor, so that I can be careful with copied listings.

- New snapshots are compared only with photos already saved in SafeBuy.
- A match is shown as something to check, never as proof of a scam.
- The other listing's owner and details stay private.

### SAF-39 WhatsApp status updates (W-1)

Priority: Low

As a user, I want order updates in WhatsApp, so that I need not check the website.

- Messages are sent only to people who agreed to receive them.

### SAF-40 Verify a vendor's identity (W-2)

Priority: Low

As a buyer, I want to know a vendor's identity was checked, so that I can trust them more.

- A lawful and affordable way to check official ID is found before anything is built.

### SAF-41 Rider hand-over (W-3)

Priority: Low

As a rider, I want to record a hand-over with a photo, so that delivery does not depend on the buyer alone.

- The rider sees only what they need for the delivery.

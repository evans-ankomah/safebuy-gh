# 0004: People supply listings; we do not scrape

**Status:** Accepted, December 2026

## Context
A snapshot needs the vendor's photos, price and description. Social platforms restrict automated collection, block it in practice, and WhatsApp chats are private.

## Decision
The buyer or vendor uploads screenshots or photos and types the details. A pasted link is stored as a reference and never fetched by the server.

## Consequences
- It works the same for Instagram, Facebook and WhatsApp.
- It takes the buyer more effort, so the form must be quick on a phone.
- A buyer could upload a false screenshot. When the vendor accepts the order they accept the snapshot, which is what makes it evidence.
- Because the server never fetches pasted links, they cannot be used to reach internal systems.
